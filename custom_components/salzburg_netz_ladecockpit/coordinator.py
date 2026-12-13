"""DataUpdateCoordinator for Salzburg Netz Lade-Cockpit."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    CAR_BRANDS,
    CONF_BUFFER_KW,
    CONF_CAR_BRAND,
    CONF_CONTROL_MODE,
    CONF_EVCC_MQTT_TOPIC,
    CONF_GRID_ENERGY_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_PEAK_LIMIT_KW,
    CONF_PHASES,
    CONF_WALLBOX_POWER_ENTITY,
    DEFAULT_BUFFER_KW,
    DEFAULT_EVCC_TOPIC,
    DEFAULT_PEAK_LIMIT_KW,
    DEFAULT_PHASES,
    DOMAIN,
    LP_RATE_GT_10KW_NET,
    LP_RATE_LE_10KW_NET,
    VAT_FACTOR,
)

_LOGGER = logging.getLogger(__name__)


def calc_monthly_lp_brutto(peak_kw: float) -> float:
    """Calculate Salzburg Netz monthly capacity price (brutto EUR)."""
    eff_kw = max(2.0, peak_kw)
    if eff_kw <= 10.0:
        net = eff_kw * LP_RATE_LE_10KW_NET
    else:
        net = 10.0 * LP_RATE_LE_10KW_NET + (eff_kw - 10.0) * LP_RATE_GT_10KW_NET
    return round(net * VAT_FACTOR, 2)


class SalzburgLadeCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator calculating 15-min budget, monthly peak and target current."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=30),
        )
        self.entry = entry
        self.peak_limit_kw: float = float(
            entry.data.get(CONF_PEAK_LIMIT_KW, DEFAULT_PEAK_LIMIT_KW)
        )
        self.buffer_kw: float = float(entry.data.get(CONF_BUFFER_KW, DEFAULT_BUFFER_KW))
        self.phases: int = int(entry.data.get(CONF_PHASES, DEFAULT_PHASES))
        brand_key = entry.data.get(CONF_CAR_BRAND, "vw_meb")
        self.min_amp: int = CAR_BRANDS.get(brand_key, ("Generic", 6))[1]

        self._quarter_id: tuple[int, int, int, int, int] | None = None
        self._quarter_start_kwh: float | None = None
        self._month_id: tuple[int, int] | None = None
        self._monthly_peak_kw: float = 0.0

    def _get_float_state(self, entity_id: str | None) -> float:
        if not entity_id:
            return 0.0
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable", ""):
            return 0.0
        try:
            return float(state.state)
        except ValueError:
            return 0.0

    async def _async_update_data(self) -> dict[str, Any]:
        now = dt_util.now()
        q_id = (now.year, now.month, now.day, now.hour, now.minute // 15)
        m_id = (now.year, now.month)

        energy_kwh = self._get_float_state(self.entry.data.get(CONF_GRID_ENERGY_ENTITY))
        grid_power_w = self._get_float_state(self.entry.data.get(CONF_GRID_POWER_ENTITY))
        wb_power_w = self._get_float_state(self.entry.data.get(CONF_WALLBOX_POWER_ENTITY))

        # Reset monthly peak on new month
        if self._month_id != m_id:
            self._month_id = m_id
            self._monthly_peak_kw = 0.0

        # Reset 15-min baseline on new quarter hour
        if self._quarter_id != q_id or self._quarter_start_kwh is None:
            self._quarter_id = q_id
            self._quarter_start_kwh = energy_kwh

        used_15min_kwh = max(0.0, energy_kwh - self._quarter_start_kwh)
        current_15min_kw = used_15min_kwh * 4.0
        if current_15min_kw > self._monthly_peak_kw:
            self._monthly_peak_kw = current_15min_kw

        budget_kwh = max(0.1, (self.peak_limit_kw - self.buffer_kw) * 0.25)
        rem_kwh = max(0.0, budget_kwh - used_15min_kwh)
        rem_min = 15.0 - (now.minute % 15) - (now.second / 60.0)
        rem_h = max(rem_min, 1.0) / 60.0

        allowed_total_kw = rem_kwh / rem_h
        house_kw = max(0.0, (grid_power_w - wb_power_w) / 1000.0)
        free_wb_kw = allowed_total_kw - house_kw

        raw_amp = int((free_wb_kw * 1000.0) / (self.phases * 230.0))
        target_amp = 0 if raw_amp < self.min_amp else min(raw_amp, 16)

        # SNAP (Apr-Sep 10-16) & WiNAP (Oct-Mar 23-05)
        is_snap = (4 <= now.month <= 9) and (10 <= now.hour < 16)
        is_winap = (now.month <= 3 or now.month >= 10) and (
            now.hour >= 23 or now.hour < 5
        )
        bonus_active = is_snap or is_winap

        # Optional: publish to evcc via MQTT
        if self.entry.data.get(CONF_CONTROL_MODE) == "evcc_mqtt":
            await self._publish_evcc_mqtt(target_amp, rem_min)

        return {
            "used_15min_kwh": round(used_15min_kwh, 3),
            "budget_usage_pct": round(min(100.0, (used_15min_kwh / budget_kwh) * 100.0), 1),
            "target_amp": target_amp,
            "monthly_peak_kw": round(self._monthly_peak_kw, 2),
            "monthly_lp_eur": calc_monthly_lp_brutto(self._monthly_peak_kw),
            "bonus_active": bonus_active,
        }

    async def _publish_evcc_mqtt(self, target_amp: int, rem_min: float) -> None:
        """Send dynamic current limit / pause to evcc over MQTT."""
        if not self.hass.services.has_service("mqtt", "publish"):
            return
        topic = self.entry.data.get(CONF_EVCC_MQTT_TOPIC, DEFAULT_EVCC_TOPIC).rstrip("/")
        if target_amp == 0:
            await self.hass.services.async_call(
                "mqtt", "publish", {"topic": f"{topic}/mode/set", "payload": "off"}
            )
        elif rem_min >= 14.0:
            await self.hass.services.async_call(
                "mqtt", "publish", {"topic": f"{topic}/mode/set", "payload": "pv"}
            )
            await self.hass.services.async_call(
                "mqtt",
                "publish",
                {"topic": f"{topic}/maxCurrent/set", "payload": str(target_amp)},
            )
        elif rem_min > 2.0:
            await self.hass.services.async_call(
                "mqtt",
                "publish",
                {"topic": f"{topic}/maxCurrent/set", "payload": str(target_amp)},
            )

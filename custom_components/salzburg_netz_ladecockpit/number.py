"""Number entity for adjusting the 15-min peak limit."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SalzburgLadeCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: SalzburgLadeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SalzburgPeakLimitNumber(coordinator, entry.entry_id)])


class SalzburgPeakLimitNumber(CoordinatorEntity[SalzburgLadeCoordinator], NumberEntity):
    """Adjustable 15-minute peak limit in kW."""

    _attr_native_min_value = 3.0
    _attr_native_max_value = 15.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:speedometer"

    def __init__(self, coordinator: SalzburgLadeCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_peak_limit_kw"
        self._attr_name = "Salzburg Netz Spitzenlimit (15 Min)"

    @property
    def native_value(self) -> float:
        return self.coordinator.peak_limit_kw

    async def async_set_native_value(self, value: float) -> None:
        self.coordinator.peak_limit_kw = float(value)
        await self.coordinator.async_request_refresh()

"""Config flow for Salzburg Netz Lade-Cockpit."""
from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector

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
    CONTROL_MODES,
    DEFAULT_BUFFER_KW,
    DEFAULT_EVCC_TOPIC,
    DEFAULT_PEAK_LIMIT_KW,
    DEFAULT_PHASES,
    DOMAIN,
)


class SalzburgLadeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Salzburg Netz Lade-Cockpit."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial setup step."""
        if user_input is not None:
            return self.async_create_entry(
                title="Salzburg Netz Lade-Cockpit",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_GRID_POWER_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="power")
                ),
                vol.Required(CONF_GRID_ENERGY_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="energy")
                ),
                vol.Optional(CONF_WALLBOX_POWER_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", device_class="power")
                ),
                vol.Required(CONF_CAR_BRAND, default="vw_meb"): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=k, label=v[0])
                            for k, v in CAR_BRANDS.items()
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(CONF_PHASES, default=DEFAULT_PHASES): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=1, max=3, step=2, mode="box")
                ),
                vol.Required(
                    CONF_PEAK_LIMIT_KW, default=DEFAULT_PEAK_LIMIT_KW
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=3.0, max=15.0, step=0.1, unit_of_measurement="kW", mode="box"
                    )
                ),
                vol.Required(
                    CONF_BUFFER_KW, default=DEFAULT_BUFFER_KW
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0.0, max=1.0, step=0.05, unit_of_measurement="kW", mode="box"
                    )
                ),
                vol.Required(
                    CONF_CONTROL_MODE, default="monitor_only"
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=k, label=v)
                            for k, v in CONTROL_MODES.items()
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(CONF_EVCC_MQTT_TOPIC, default=DEFAULT_EVCC_TOPIC): str,
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

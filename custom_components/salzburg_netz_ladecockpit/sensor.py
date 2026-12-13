"""Sensors for Salzburg Netz Lade-Cockpit."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfElectricCurrent, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SalzburgLadeCoordinator

SENSORS = [
    ("used_15min_kwh", "15-Min-Budget genutzt", UnitOfEnergy.KILO_WATT_HOUR, SensorDeviceClass.ENERGY, SensorStateClass.MEASUREMENT),
    ("budget_usage_pct", "15-Min-Budget Auslastung", PERCENTAGE, None, SensorStateClass.MEASUREMENT),
    ("target_amp", "Ziel-Ladestrom", UnitOfElectricCurrent.AMPERE, SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT),
    ("monthly_peak_kw", "Monatsspitze (15 Min)", UnitOfPower.KILO_WATT, SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
    ("monthly_lp_eur", "Leistungspreis Monat (brutto)", "EUR", SensorDeviceClass.MONETARY, None),
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: SalzburgLadeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        SalzburgLadeSensor(coordinator, entry.entry_id, key, name, unit, dev_cls, state_cls)
        for key, name, unit, dev_cls, state_cls in SENSORS
    )


class SalzburgLadeSensor(CoordinatorEntity[SalzburgLadeCoordinator], SensorEntity):
    """Representation of a Salzburg Netz Lade-Cockpit sensor."""

    def __init__(self, coordinator, entry_id, key, name, unit, dev_cls, state_cls) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Salzburg Netz {name}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dev_cls
        self._attr_state_class = state_cls

    @property
    def native_value(self):
        return self.coordinator.data.get(self._key)

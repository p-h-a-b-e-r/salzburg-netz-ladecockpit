"""Binary sensors for Salzburg Netz Lade-Cockpit."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SalzburgLadeCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: SalzburgLadeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SalzburgBonusWindowBinarySensor(coordinator, entry.entry_id)])


class SalzburgBonusWindowBinarySensor(
    CoordinatorEntity[SalzburgLadeCoordinator], BinarySensorEntity
):
    """Indicates whether Salzburg Netz SNAP or WiNAP bonus window is active."""

    def __init__(self, coordinator: SalzburgLadeCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_bonus_active"
        self._attr_name = "Salzburg Netz Bonusfenster (SNAP/WiNAP)"
        self._attr_icon = "mdi:clock-check-outline"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("bonus_active", False))

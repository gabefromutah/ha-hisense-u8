"""Switch entities for the Hisense U8 TV integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, KEY_DARK_DETAIL
from .coordinator import HisenseU8Coordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up picture setting switch entities."""
    coordinator: HisenseU8Coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HisenseU8DarkDetailSwitch(coordinator, entry)])


class HisenseU8DarkDetailSwitch(CoordinatorEntity[HisenseU8Coordinator], SwitchEntity):
    """Switch for the TV's Dark Detail (shadow boost) setting."""

    _attr_has_entity_name = True
    _attr_name = "Dark Detail"
    _attr_icon = "mdi:weather-night"

    def __init__(self, coordinator: HisenseU8Coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{KEY_DARK_DETAIL}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    @property
    def available(self) -> bool:
        """Return False if the TV does not report this setting."""
        return super().available and self.is_on is not None

    @property
    def is_on(self) -> bool | None:
        """Return whether Dark Detail is on."""
        value = self.coordinator.picture_setting(KEY_DARK_DETAIL)
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn Dark Detail on."""
        await self.coordinator.async_set_picture_setting(KEY_DARK_DETAIL, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn Dark Detail off."""
        await self.coordinator.async_set_picture_setting(KEY_DARK_DETAIL, 0)

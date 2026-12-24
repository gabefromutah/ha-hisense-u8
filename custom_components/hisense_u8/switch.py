"""Switch entities for the Hisense U8 TV integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, KEY_DARK_DETAIL, KEY_FREESYNC, KEY_TONE_MAPPING
from .coordinator import HisenseU8Coordinator

SWITCHES: tuple[SwitchEntityDescription, ...] = (
    SwitchEntityDescription(
        key=KEY_DARK_DETAIL, name="Dark Detail", icon="mdi:weather-night"
    ),
    SwitchEntityDescription(
        key=KEY_TONE_MAPPING, name="Dynamic Tone Mapping", icon="mdi:tune-variant"
    ),
    # Limits Brightness while on; see the README.
    SwitchEntityDescription(key=KEY_FREESYNC, name="FreeSync", icon="mdi:sync"),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up picture setting switch entities."""
    coordinator: HisenseU8Coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        HisenseU8Switch(coordinator, entry, description) for description in SWITCHES
    )


class HisenseU8Switch(CoordinatorEntity[HisenseU8Coordinator], SwitchEntity):
    """An on/off picture setting."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HisenseU8Coordinator,
        entry: ConfigEntry,
        description: SwitchEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    @property
    def available(self) -> bool:
        """Return False if the TV does not report this setting."""
        return super().available and self.is_on is not None

    @property
    def is_on(self) -> bool | None:
        """Return whether the setting is on."""
        value = self.coordinator.picture_setting(self.entity_description.key)
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the setting on."""
        await self.coordinator.async_set_picture_setting(self.entity_description.key, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the setting off."""
        await self.coordinator.async_set_picture_setting(self.entity_description.key, 0)

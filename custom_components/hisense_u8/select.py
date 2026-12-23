"""Select entities for the Hisense U8 TV integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    COLOR_SPACES,
    COLOR_TEMPERATURES,
    CONTENT_TYPE_AUTO,
    CONTENT_TYPE_DV,
    CONTENT_TYPE_OPTIONS,
    CONTENT_TYPE_SDR,
    DOMAIN,
    KEY_COLOR_SPACE,
    KEY_COLOR_TEMPERATURE,
    KEY_LOCAL_DIMMING,
    KEY_LOW_BLUE_LIGHT,
    KEY_PEAK_BRIGHTNESS,
    LEVELS,
    LOW_BLUE_LIGHT_MODES,
    PICTURE_MODES_DV,
    PICTURE_MODES_SDR,
)
from .coordinator import HisenseU8Coordinator

_LOGGER = logging.getLogger(__name__)

# (TV key, name, icon, option values)
SETTING_SELECTS: tuple[tuple[str, str, str, dict[str, int]], ...] = (
    (KEY_LOCAL_DIMMING, "Local Dimming", "mdi:grid", LEVELS),
    (KEY_PEAK_BRIGHTNESS, "Peak Brightness", "mdi:brightness-7", LEVELS),
    (
        KEY_COLOR_TEMPERATURE,
        "Color Temperature",
        "mdi:thermometer",
        COLOR_TEMPERATURES,
    ),
    (KEY_COLOR_SPACE, "Color Space", "mdi:palette-outline", COLOR_SPACES),
    (KEY_LOW_BLUE_LIGHT, "Low Blue Light", "mdi:eye", LOW_BLUE_LIGHT_MODES),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up picture mode, content type and picture setting selects."""
    coordinator: HisenseU8Coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        HisenseU8PictureModeSelect(coordinator, entry),
        HisenseU8ContentTypeSelect(coordinator, entry),
        *(
            HisenseU8SettingSelect(coordinator, entry, *setting)
            for setting in SETTING_SELECTS
        ),
    ])


def _device_info(entry: ConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Hisense",
        model="U8 Series",
        sw_version="Android 12",
    )


class HisenseU8PictureModeSelect(CoordinatorEntity[HisenseU8Coordinator], SelectEntity):
    """Select entity for the TV picture mode.

    The available options change dynamically depending on the content type
    override set by :class:`HisenseU8ContentTypeSelect`.
    """

    _attr_has_entity_name = True
    _attr_name = "Picture Mode"
    _attr_icon = "mdi:television-play"

    def __init__(self, coordinator: HisenseU8Coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_picture_mode"
        self._attr_device_info = _device_info(entry)

    # ------------------------------------------------------------------
    # Dynamic options based on content type
    # ------------------------------------------------------------------

    @property
    def options(self) -> list[str]:
        """Return available picture modes for the current content type."""
        effective = (
            self.coordinator.data.get("effective_content_type", CONTENT_TYPE_SDR)
            if self.coordinator.data
            else CONTENT_TYPE_SDR
        )
        if effective == CONTENT_TYPE_DV:
            return list(PICTURE_MODES_DV.keys())
        return list(PICTURE_MODES_SDR.keys())

    @property
    def current_option(self) -> str | None:
        """Return the currently active picture mode name."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get("pic_mode_name")

    # ------------------------------------------------------------------
    # State change
    # ------------------------------------------------------------------

    async def async_select_option(self, option: str) -> None:
        """Change the TV picture mode."""
        effective = (
            self.coordinator.data.get("effective_content_type", CONTENT_TYPE_SDR)
            if self.coordinator.data
            else CONTENT_TYPE_SDR
        )
        mode_map = PICTURE_MODES_DV if effective == CONTENT_TYPE_DV else PICTURE_MODES_SDR
        mode_int = mode_map[option]

        await self.coordinator.async_set_pic_mode(mode_int)

        # Optimistic update so the UI reflects the change immediately.
        if self.coordinator.data is not None:
            self.coordinator.data["pic_mode_name"] = option
            self.coordinator.data["pic_mode_int"] = mode_int
        self.async_write_ha_state()

        _LOGGER.debug("Picture mode set to %s (int=%d)", option, mode_int)

        # Show a visual confirmation on the TV screen.
        # 2026-10-20: on-screen toast disabled to cut notification noise.
        # await self.coordinator.async_notify("Picture Mode", option)


class HisenseU8SettingSelect(CoordinatorEntity[HisenseU8Coordinator], SelectEntity):
    """A picture setting with a fixed list of options."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HisenseU8Coordinator,
        entry: ConfigEntry,
        key: str,
        name: str,
        icon: str,
        values: dict[str, int],
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._values = values
        self._attr_name = name
        self._attr_icon = icon
        self._attr_options = list(values)
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = _device_info(entry)

    @property
    def available(self) -> bool:
        """Return False if the TV does not report this setting."""
        return (
            super().available
            and self.coordinator.picture_setting(self._key) is not None
        )

    @property
    def current_option(self) -> str | None:
        """Return the current option, or None for a value we have no name for."""
        value = self.coordinator.picture_setting(self._key)
        return next((name for name, v in self._values.items() if v == value), None)

    async def async_select_option(self, option: str) -> None:
        """Change the setting on the TV."""
        await self.coordinator.async_set_picture_setting(
            self._key, self._values[option]
        )


class HisenseU8ContentTypeSelect(CoordinatorEntity[HisenseU8Coordinator], SelectEntity):
    """Select entity to set the content type hint.

    When set to *Auto*, the integration uses ``mIsHdrLayerPresent`` from
    ``dumpsys display`` to detect whether HDR is active.  Because the TV's
    HDR detection API (``isDolby``, ``isHDR``) requires privileged Ocean IPC
    that is blocked from ADB shell, Dolby Vision can only be set manually.

    Changing this entity updates the options shown by
    :class:`HisenseU8PictureModeSelect`.
    """

    _attr_has_entity_name = True
    _attr_name = "Content Type"
    _attr_icon = "mdi:film"
    _attr_options = CONTENT_TYPE_OPTIONS

    def __init__(self, coordinator: HisenseU8Coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_content_type"
        self._attr_device_info = _device_info(entry)

    @property
    def current_option(self) -> str:
        """Return the active content type override."""
        if self.coordinator.data is None:
            return CONTENT_TYPE_AUTO
        override = self.coordinator.data.get("content_type_override", CONTENT_TYPE_AUTO)
        return override

    async def async_select_option(self, option: str) -> None:
        """Update the content type override in the coordinator."""
        self.coordinator.content_type_override = option
        if self.coordinator.data is not None:
            self.coordinator.data["content_type_override"] = option
        self.async_write_ha_state()
        # Trigger a coordinator refresh so the picture mode entity's options
        # and current_option name are re-evaluated against the new type.
        await self.coordinator.async_request_refresh()

# Hisense U8 TV

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)

Picture mode control, content type detection (SDR / HDR / Dolby Vision) and on-screen notifications for Hisense U8-series Google TVs in Home Assistant, over local ADB.

## Features

- **Picture mode select**: read and set the TV's picture mode (Vivid, Standard, Theater Day, Theater Night, Filmmaker, DV IQ, DV Dark, …). The list follows the content type, since Dolby Vision only offers a subset of modes.
- **Picture settings**: read and set Brightness, Black Level, Contrast, Color, Hue, Sharpness, Dark Detail, Dynamic Tone Mapping, Local Dimming, Peak Brightness, Color Temperature, Color Space, Low Blue Light and FreeSync for the current picture mode.
- **Refresh rate sensor**: the refresh rate of the current input signal.
- **Content type sensor**: reports `SDR`, `HDR` or `Dolby Vision`, read from the TV's own signal flags, including for HDMI sources such as an Apple TV. HDR10+ is reported as `HDR`.
- **Content type override select**: force SDR / HDR / Dolby Vision instead of `Auto` if you ever need to.
- **`hisense_u8.notify` action**: on-screen toast notifications through the [Notifications for Android TV](https://play.google.com/store/apps/details?id=de.cyberdream.androidtv.notifications.google) app. If the app's server has been killed by the TV's standby cleanup, it is relaunched over ADB automatically.
- **Fully local**: no cloud, polls every 30 s.

## Requirements

- A Hisense U8-series Google TV (developed against a 2024 U8 75"; other Hisense Google TVs using the same `vendor.vt.hs_av_service` service may work)
- **Developer options → USB debugging** enabled on the TV, with ADB over the network on port 5555
- Android's newer **Wireless debugging** (pairing code, random port) is not supported by the ADB library used here. If your TV only offers that, pair a computer with it and run `adb tcpip 5555`; this usually has to be repeated after the TV restarts
- Optional, for visible notifications: the **Notifications for Android TV** app on the TV and Home Assistant's [Notifications for Android TV](https://www.home-assistant.io/integrations/nfandroidtv/) integration pointed at the same TV IP

## Installation

### HACS (recommended)

1. In HACS, go to **Integrations** → **⋮** → **Custom repositories**
2. Add `https://github.com/jcconnell/ha-hisense-u8` with category **Integration**
3. Install **Hisense U8 TV** and restart Home Assistant
4. Go to **Settings → Devices & Services → Add Integration → Hisense U8 TV** and enter the TV's IP

The first connection makes the TV show an **Allow USB debugging?** prompt. Accept it and tick **Always allow from this computer**. Setup waits up to a minute for that. If no prompt appears, turn USB debugging off and on again on the TV and retry.

### Manual

Copy `custom_components/hisense_u8/` into your Home Assistant `config/custom_components/` directory, then restart.

## Entities

| Entity | Description |
|---|---|
| `select.<name>_picture_mode` | Current picture mode; selecting an option changes it on the TV |
| `number.<name>_brightness` | The menu's Brightness (the TV's `backlight` key), 0 to 100 |
| `number.<name>_black_level` | The menu's Black Level (the TV's `brightness` key) |
| `number.<name>_contrast`, `_color`, `_hue`, `_sharpness` | The matching menu settings |
| `switch.<name>_dark_detail`, `_dynamic_tone_mapping` | On or off |
| `switch.<name>_freesync` | The TV's FreeSync setting. Changing it may blank the screen for a few seconds |
| `select.<name>_local_dimming`, `_peak_brightness` | Off, Low, Medium or High |
| `select.<name>_color_temperature`, `_color_space`, `_low_blue_light` | The matching menu settings |
| `sensor.<name>_refresh_rate` | Refresh rate of the current input, in Hz |
| `select.<name>_content_type` | `Auto` (default), or force `SDR` / `HDR` / `Dolby Vision` |
| `sensor.<name>_content_type` | Detected (or forced) content type |

## Notifications

With the **TV Notify** app on the TV, each TV gets a notify entity, so a message can go to one TV:

```yaml
action: notify.send_message
target:
  entity_id: notify.<name>_notification
data:
  title: Front door
  message: Someone is at the door
```

It shows for 10 seconds at the top right, and fails if the TV didn't show it. TV Notify takes messages from the ADB shell only and needs no network access; allow it to display over other apps. The action below reaches every connected TV, lets you choose the duration and position, and uses TV Notify when it's there:

```yaml
action: hisense_u8.notify
data:
  title: Front door
  message: Someone is at the door
  duration: 8        # seconds, 1–30 (default 5)
  position: 3        # 0 bottom-right, 1 bottom-left, 2 top-right, 3 top-left, 4 center
```

With the nfandroidtv integration set up for the same IP, this shows an overlay toast. If the companion app's server is down, the integration relaunches it over ADB, reloads the nfandroidtv entry and then sends. Without nfandroidtv it falls back to `cmd notification post`, which most TV launchers don't show visibly.

Use `hisense_u8.notify` rather than calling the nfandroidtv notify action directly: only this action restarts the companion app when the TV has killed it.

## Model differences

The TV acknowledges every change, even one it ignores. On one Hisense Google TV running Android 12, changing Dark Detail, Local Dimming, Peak Brightness, Color Temperature, Color Space or Low Blue Light had no effect, while Brightness, Black Level, Contrast, Color, Hue, Sharpness and Dynamic Tone Mapping worked. It was tested in one SDR picture mode only.

Some TVs leave the network a few seconds after they are turned off. Their entities are then unavailable until the TV is on again.

## FreeSync and Brightness

With FreeSync on, a 2024 85" U8 limited Brightness to 75 in an HDR game and ignored anything higher. The TV's log says so: `backlight is adjust to 75 due to FreeSync certification`. With FreeSync off it accepted 100. The refresh rate still followed the game (about 63 to 100 Hz on a 165 Hz signal), so another form of variable refresh rate was still working. If Brightness is refused while FreeSync is on, the error now says why.

The FreeSync value is read from the TV's `freesync` key. Changing it from Home Assistant hasn't been tested yet.

A game console or PC may put the TV back in PC/Game mode when a game starts or HDR changes, so tune that mode for games. HDR and SDR keep separate values.

## How it works

Everything runs over ADB shell against the TV's `vendor.vt.hs_av_service.IHisSystemApiAidl/default` binder service:

- **Picture mode**: `getItem {"get_value":"pic_mode"}` / `setItem {"pic_mode":N}`
- **Picture settings**: `setItem {"<key>":N}` (keys are in `const.py`), then read back with `get_video_all`, because `setItem` reports success even when the TV ignores the value
- **Content type**: the same read-only `get_video_all` request the TV's Settings app uses, returning `is_dolby`, `is_hdr`, `is_hdr10_plus` and `pic_mode` in one call. If a firmware ever stops answering it, the integration logs a warning once and falls back to detecting Dolby Vision by briefly setting a DV-incompatible picture mode and restoring it.

The TV remembers a separate picture mode per signal type (SDR, HDR, Dolby Vision), so a mode you set while watching HDR won't carry over to Dolby Vision content.

## License

MIT

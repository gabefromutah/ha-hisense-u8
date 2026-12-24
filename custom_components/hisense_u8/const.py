"""Constants for the Hisense U8 TV integration."""

DOMAIN = "hisense_u8"

CONF_HOST = "host"
CONF_ADB_PORT = "adb_port"
DEFAULT_ADB_PORT = 5555

ADB_KEY_FILENAME = "hisense_u8_adb_key"

# Binder service accessible from ADB shell (uid=2000)
ADB_SERVICE_NAME = "vendor.vt.hs_av_service.IHisSystemApiAidl/default"
TRANSACTION_GET = 1  # getItem(String json) -> String
TRANSACTION_SET = 2  # setItem(String json) -> int

# Picture setting keys, as named by the TV.  They do not match the menu labels:
# the menu's "Brightness" is "backlight" and its "Black Level" is "brightness".
KEY_BACKLIGHT = "backlight"
KEY_BLACK_LEVEL = "brightness"
KEY_CONTRAST = "contrast"
KEY_COLOR = "saturation"
KEY_HUE = "hue"
KEY_SHARPNESS = "sharpness"
KEY_DARK_DETAIL = "dark_detail"
KEY_TONE_MAPPING = "dynamic_tone_mapping"
KEY_LOCAL_DIMMING = "local_dimming"
KEY_PEAK_BRIGHTNESS = "peaking"
KEY_COLOR_TEMPERATURE = "color_temp"
KEY_COLOR_SPACE = "color_space"
KEY_LOW_BLUE_LIGHT = "low_blue_light"
KEY_FREESYNC = "freesync"

# Off, Medium and High were checked against the TV's menu; the TV also accepts 1,
# which leaves Low.
LEVELS: dict[str, int] = {"Off": 0, "Low": 1, "Medium": 2, "High": 3}

# From the option arrays in the TV's own Settings app.
COLOR_TEMPERATURES: dict[str, int] = {"Warm1": 0, "Warm2": 1, "Standard": 2, "Cool": 3}
COLOR_SPACES: dict[str, int] = {"Native": 0, "Auto": 1}
LOW_BLUE_LIGHT_MODES: dict[str, int] = {"Off": 0, "On": 1, "Auto": 5}

PICTURE_SETTING_KEYS = (
    KEY_BACKLIGHT,
    KEY_BLACK_LEVEL,
    KEY_CONTRAST,
    KEY_COLOR,
    KEY_HUE,
    KEY_SHARPNESS,
    KEY_DARK_DETAIL,
    KEY_TONE_MAPPING,
    KEY_LOCAL_DIMMING,
    KEY_PEAK_BRIGHTNESS,
    KEY_COLOR_TEMPERATURE,
    KEY_COLOR_SPACE,
    KEY_LOW_BLUE_LIGHT,
    KEY_FREESYNC,
)

# Read-only refresh rate of the current input signal.
KEY_REFRESH_RATE = "fps"

# How long the TV needs before a changed setting can be read back.
PICTURE_SETTING_SETTLE_S = 0.7
# Changing FreeSync renegotiates the HDMI signal, so give it longer.
FREESYNC_SETTLE_S = 4.0

SCAN_INTERVAL_SECONDS = 30
ADB_CONNECT_TIMEOUT = 9.0
ADB_AUTH_TIMEOUT_NOKEY = 1.0
ADB_AUTH_TIMEOUT_KEY = 10.0
# Setup only: someone has to walk to the TV and accept the prompt
ADB_AUTH_TIMEOUT_APPROVAL = 60.0

# ---------------------------------------------------------------------------
# Picture mode maps
# ---------------------------------------------------------------------------

# SDR mode names confirmed via live TV testing against Settings UI.
# IMAX (8) and Auto (200) omitted — IMAX causes artifacts on non-IMAX content,
# Auto is rejected (-1) for SDR content.
PICTURE_MODES_SDR: dict[str, int] = {
    "Vivid": 0,
    "Standard": 1,
    "Energy Saving": 2,
    "Theater Day": 3,
    "PC/Game": 4,
    "Sports": 5,
    "Theater Night": 6,
    "Filmmaker": 7,
}

# HDR mode names confirmed via live TV testing against Settings UI.
# Mode 6 (Theater Night) has no "HDR" prefix — confirmed by picture change,
# Settings UI does not reflect externally-set modes reliably.
PICTURE_MODES_HDR: dict[str, int] = {
    "HDR Vivid": 0,
    "HDR Standard": 1,
    "HDR Energy Saving": 2,
    "HDR Theater": 3,
    "HDR Game": 4,
    "HDR Sports": 5,
    "Theater Night": 6,
    "FILMMAKER MODE": 7,
    "IMAX Mode": 8,
}

# Dolby Vision uses the same integers but only a subset, with different labels.
# Confirmed from ModeEntryProvider.java resource IDs:
#   get(0) → title_picture_mode_dolby_vision_bright (or _iq if DV IQ enabled)
#   get(1) → title_picture_mode_dolby_vision_dark
#   get(2) → title_picture_mode_dolby_vision_custom
#   get(4) → title_picture_mode_dolby_vision_game
#   get(6) → Theater Night
# The Hisense U8 supports Dolby Vision IQ so mode 0 is labelled "DV IQ".
PICTURE_MODES_DV: dict[str, int] = {
    "DV IQ": 0,
    "DV Dark": 1,
    "DV Custom": 2,
    "DV Game": 4,
    "Theater Night": 6,
}

# Reverse lookup int -> name
PICTURE_MODE_REVERSE_SDR: dict[int, str] = {v: k for k, v in PICTURE_MODES_SDR.items()}
PICTURE_MODE_REVERSE_HDR: dict[int, str] = {v: k for k, v in PICTURE_MODES_HDR.items()}
PICTURE_MODE_REVERSE_DV: dict[int, str] = {v: k for k, v in PICTURE_MODES_DV.items()}

# ---------------------------------------------------------------------------
# Content type
# ---------------------------------------------------------------------------

CONTENT_TYPE_AUTO = "Auto"
CONTENT_TYPE_SDR = "SDR"
CONTENT_TYPE_HDR = "HDR"
CONTENT_TYPE_DV = "Dolby Vision"

CONTENT_TYPE_OPTIONS = [
    CONTENT_TYPE_AUTO,
    CONTENT_TYPE_SDR,
    CONTENT_TYPE_HDR,
    CONTENT_TYPE_DV,
]

# ---------------------------------------------------------------------------
# "Notifications for Android TV" companion app (used by HA's nfandroidtv)
# ---------------------------------------------------------------------------

NFANDROIDTV_DOMAIN = "nfandroidtv"
NFANDROIDTV_PORT = 7676
# The app's HTTP server lives in a foreground service that is only auto-started
# on BOOT_COMPLETED.  Hisense "fast standby" kills it and never re-boots, so we
# relaunch it the same way the app's own boot receiver does: open the leanback
# activity with Close=yes, which starts the service and finishes immediately.
NFANDROIDTV_START_CMD = (
    "am start -n de.cyberdream.androidtv.notifications.google/"
    "de.cyberdream.smarttv.leanback.MainActivityLeanBack --es Close yes"
)
NFANDROIDTV_START_WAIT_S = 10.0

# ---------------------------------------------------------------------------
# "TV Notify": a small overlay app that takes messages from the ADB shell only
# ---------------------------------------------------------------------------

TV_NOTIFY_COMPONENT = "io.github.gabefromutah.tvnotify/.NotifyReceiver"
# What its receiver answers once the message is on screen
TV_NOTIFY_SHOWN = "result=1"
NOTIFY_ENTITY_SECONDS = 10
NOTIFY_ENTITY_POSITION = 2  # top right

# ---------------------------------------------------------------------------
# HA service names
# ---------------------------------------------------------------------------

SERVICE_NOTIFY = "notify"

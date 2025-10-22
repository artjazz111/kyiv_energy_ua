"""Constants for the Kyiv Power Offline integration."""

from enum import StrEnum

DOMAIN = "kyiv_poweroff"

POWEROFF_GROUP_CONF = "poweroff_group"

UPDATE_INTERVAL = 600

STATE_ON = "Power ON"
STATE_OFF = "Power OFF"


class PowerOffGroup(StrEnum):
    """PowerOff groups in Kyiv."""

    OneOne = "1.1"
    OneTwo = "1.2"
    TwoOne = "2.1"
    TwoTwo = "2.2"
    ThreeOne = "3.1"
    ThreeTwo = "3.2"

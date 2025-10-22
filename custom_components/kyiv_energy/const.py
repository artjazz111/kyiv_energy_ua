"""Constants for the Kyiv Energy Monitor integration."""

DOMAIN = "kyiv_energy"
DEFAULT_NAME = "Kyiv Energy"

# Configuration
CONF_GROUP = "group"

# Update interval
UPDATE_INTERVAL = 300  # 5 minutes

# API URLs
BASE_URL = "https://kyiv.energy-ua.info"
SCHEDULE_URL = f"{BASE_URL}/grafik/%D0%9A%D0%B8%D1%97%D0%B2"

# Sensor types
SENSOR_TYPE_STATUS = "status"
SENSOR_TYPE_CURRENT_GROUP = "current_group"
SENSOR_TYPE_NEXT_OUTAGE = "next_outage"
SENSOR_TYPE_SCHEDULE = "schedule"

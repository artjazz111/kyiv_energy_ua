"""Sensor platform for Kyiv Energy Monitor."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import KyivEnergyCoordinator


@dataclass
class KyivEnergySensorEntityDescription(SensorEntityDescription):
    """Describes Kyiv Energy sensor entity."""

    value_fn: Callable[[dict[str, Any]], Any] | None = None


SENSORS: tuple[KyivEnergySensorEntityDescription, ...] = (
    KyivEnergySensorEntityDescription(
        key="status",
        name="Power Status",
        icon="mdi:power-plug",
        value_fn=lambda data: "on" if not data.get("current_outage") else "off",
    ),
    KyivEnergySensorEntityDescription(
        key="current_group",
        name="Current Outage Group",
        icon="mdi:numeric",
        value_fn=lambda data: data.get("group"),
    ),
    KyivEnergySensorEntityDescription(
        key="next_outage",
        name="Next Outage",
        icon="mdi:clock-alert-outline",
        value_fn=lambda data: data.get("next_outage"),
    ),
    KyivEnergySensorEntityDescription(
        key="last_update",
        name="Last Update",
        icon="mdi:update",
        value_fn=lambda data: data.get("last_update"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Kyiv Energy sensors based on a config entry."""
    coordinator: KyivEnergyCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        KyivEnergySensor(coordinator, description)
        for description in SENSORS
    )


class KyivEnergySensor(CoordinatorEntity[KyivEnergyCoordinator], SensorEntity):
    """Representation of a Kyiv Energy sensor."""

    entity_description: KyivEnergySensorEntityDescription

    def __init__(
        self,
        coordinator: KyivEnergyCoordinator,
        description: KyivEnergySensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.group}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, coordinator.group)},
            "name": f"Kyiv Energy Group {coordinator.group}",
            "manufacturer": "Kyiv Energy Info",
            "model": "Power Monitor",
        }

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        if self.entity_description.value_fn:
            return self.entity_description.value_fn(self.coordinator.data)
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return additional state attributes."""
        if self.entity_description.key == "status":
            return {
                "schedule": self.coordinator.data.get("schedule", {}),
                "group": self.coordinator.data.get("group"),
            }
        return None

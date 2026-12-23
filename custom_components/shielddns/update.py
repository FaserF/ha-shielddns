"""Update platform for ShieldDNS."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from awesomeversion import AwesomeVersion
from homeassistant.components.update import (
    UpdateDeviceClass,
    UpdateEntity,
    UpdateEntityDescription,
    UpdateEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ShieldDNSDataUpdateCoordinator
from .entity import ShieldDNSEntity
from .self_update_base import async_setup_self_update
from .update_base import (
    FaserFUpdateEntityMixin,
    clamp_latest_version,
    format_fallback_release_notes,
)


@dataclass(frozen=True, kw_only=True)
class ShieldDNSUpdateEntityDescription(UpdateEntityDescription):
    """Describes ShieldDNS update entity."""

    installed_version_fn: Callable[[dict[str, Any]], str | None]
    latest_version_fn: Callable[[dict[str, Any]], str | None]


UPDATE_ENTITIES: tuple[ShieldDNSUpdateEntityDescription, ...] = (
    ShieldDNSUpdateEntityDescription(
        key="shielddns_update",
        translation_key="shielddns_update",
        device_class=UpdateDeviceClass.FIRMWARE,
        installed_version_fn=lambda data: (
            ((data or {}).get("stats") or {}).get("version")
            or ((data or {}).get("stats") or {}).get("Version")
            or None
        ),
        latest_version_fn=lambda data: (
            ((data or {}).get("stats") or {}).get("latest_version")
            or ((data or {}).get("stats") or {}).get("LatestVersion")
            or ((data or {}).get("stats") or {}).get("version")
            or ((data or {}).get("stats") or {}).get("Version")
            or None
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ShieldDNS update entity based on a config entry."""
    coordinator: ShieldDNSDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    stats = (coordinator.data or {}).get("stats") or {}
    version = str(stats.get("version") or stats.get("Version") or "0.0.0")
    async_add_entities(
        ShieldDNSUpdateEntity(coordinator, description, entry.entry_id)
        for description in UPDATE_ENTITIES
        if AwesomeVersion(version) >= AwesomeVersion("1.6.0")
    )
    await async_setup_self_update(hass, entry, async_add_entities)


class ShieldDNSUpdateEntity(FaserFUpdateEntityMixin, ShieldDNSEntity, UpdateEntity):
    """Representation of a ShieldDNS update entity."""

    entity_description: ShieldDNSUpdateEntityDescription
    _attr_supported_features = UpdateEntityFeature.RELEASE_NOTES

    def __init__(
        self,
        coordinator: ShieldDNSDataUpdateCoordinator,
        description: ShieldDNSUpdateEntityDescription,
        entry_id: str,
    ) -> None:
        """Initialize the update entity."""
        super().__init__(coordinator, entry_id)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    @property
    def installed_version(self) -> str | None:
        """Return the installed version."""
        if not self.coordinator.data:
            return None
        return self.entity_description.installed_version_fn(self.coordinator.data)

    @property
    def latest_version(self) -> str | None:
        """Return the latest version, clamped to installed_version if installed is newer."""
        if not self.coordinator.data:
            return None
        latest = self.entity_description.latest_version_fn(self.coordinator.data)
        return clamp_latest_version(latest, self.installed_version)

    @property
    def release_url(self) -> str | None:
        """Return the GitHub release URL for the latest version."""
        ver = self.latest_version
        if ver:
            tag = ver if ver.startswith("v") else f"v{ver}"
            return f"https://github.com/FaserF/ShieldDNS/releases/tag/{tag}"
        return "https://github.com/FaserF/ShieldDNS/releases"

    async def async_release_notes(self) -> str | None:
        """Return markdown release notes link for ShieldDNS."""
        return format_fallback_release_notes(
            "ShieldDNS",
            self.installed_version,
            self.latest_version,
            self.release_url,
        )

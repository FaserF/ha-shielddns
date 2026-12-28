"""Update platform for ShieldDNS."""

from __future__ import annotations

import logging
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

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class ShieldDNSUpdateEntityDescription(UpdateEntityDescription):
    """Describes ShieldDNS update entity."""

    installed_version_fn: Callable[[dict[str, Any]], str | None]
    latest_version_fn: Callable[[dict[str, Any]], str | None]


UPDATE_ENTITIES: tuple[ShieldDNSUpdateEntityDescription, ...] = (
    ShieldDNSUpdateEntityDescription(
        key="server_update",
        translation_key="server_update",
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
    try:
        supports_update_entity = AwesomeVersion(version) >= AwesomeVersion("1.6.0")
    except Exception:
        supports_update_entity = False
    async_add_entities(
        ShieldDNSUpdateEntity(coordinator, description, entry.entry_id)
        for description in UPDATE_ENTITIES
        if supports_update_entity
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
    def extra_state_attributes(self) -> dict[str, Any]:
        """Mark ShieldDNS server updates as externally managed."""
        return {
            "updatable_via_ha": False,
            "update_method": "external",
        }

    @property
    def release_url(self) -> str | None:
        """Return the GitHub release URL for the latest version."""
        ver = self.latest_version
        if ver:
            tag = ver if ver.startswith("v") else f"v{ver}"
            return f"https://github.com/FaserF/ShieldDNS/releases/tag/{tag}"
        return "https://github.com/FaserF/ShieldDNS/releases"

    async def async_release_notes(self) -> str | None:
        """Return real ShieldDNS changelog / GitHub release notes (with link fallback)."""
        stats = (self.coordinator.data or {}).get("stats") or {}
        upd_info = (self.coordinator.data or {}).get("update_info") or {}
        changelog = (
            upd_info.get("changelog")
            or stats.get("changelog")
            or stats.get("release_notes")
        )
        if isinstance(changelog, str) and changelog.strip():
            notes = changelog.strip()
            if self.release_url and self.release_url not in notes:
                notes = f"{notes}\n\n[Full Release Notes]({self.release_url})"
            return notes
        try:
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            from .update_base import (
                DEFAULT_TTL_SECONDS,
                GitHubReleaseCache,
                async_fetch_github_release,
            )

            cache_path = self.hass.config.path(
                ".faserf_update", "shielddns-server-cache.json"
            )
            cache = getattr(self, "_gh_notes_cache", None)
            if cache is None:
                cache = GitHubReleaseCache(cache_path, lazy=True)
                self._gh_notes_cache = cache
            session = async_get_clientsession(self.hass)
            await async_fetch_github_release(
                session,
                "FaserF/ShieldDNS",
                cache,
                installed_version=self.installed_version or "",
                ttl_seconds=DEFAULT_TTL_SECONDS,
                hass=self.hass,
            )
            if cache.release_notes:
                return cache.release_notes
        except Exception as exc:  # noqa: BLE001
            _LOGGER.debug("GitHub release notes fetch failed for ShieldDNS: %s", exc)
        return format_fallback_release_notes(
            "ShieldDNS",
            self.installed_version,
            self.latest_version,
            self.release_url,
        )

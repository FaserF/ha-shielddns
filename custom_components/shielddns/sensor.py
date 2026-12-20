"""Sensor platform for ShieldDNS."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from awesomeversion import AwesomeVersion
from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ShieldDNSDataUpdateCoordinator
from .entity import ShieldDNSEntity


@dataclass(frozen=True, kw_only=True)
class ShieldDNSSensorEntityDescription(SensorEntityDescription):
    """Describes ShieldDNS sensor entity."""

    value_fn: Callable[[dict[str, Any]], Any]
    required_version: str | None = None


def _get_stat(data: dict[str, Any], keys: list[str], default: Any = 0) -> Any:
    """Extract a statistic from data using multiple possible keys."""
    stats = data.get("stats", {})
    for key in keys:
        if (value := stats.get(key)) is not None:
            return value
    return default


SENSORS: tuple[ShieldDNSSensorEntityDescription, ...] = (
    ShieldDNSSensorEntityDescription(
        key="total_queries",
        name="Total Queries Today",
        translation_key="total_queries",
        icon="mdi:help-network",
        state_class=SensorStateClass.TOTAL,
        value_fn=lambda data: _get_stat(
            data, ["TotalQueries", "total_queries", "QueriesToday", "queries_today"]
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="blocked_queries",
        name="Blocked Queries Today",
        translation_key="blocked_queries",
        icon="mdi:shield-alert",
        state_class=SensorStateClass.TOTAL,
        value_fn=lambda data: _get_stat(
            data, ["BlockedQueries", "blocked_queries", "BlockedToday", "blocked_today"]
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="block_percentage",
        name="Block Percentage",
        translation_key="block_percentage",
        icon="mdi:percent",
        native_unit_of_measurement="%",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: round(
            (
                _get_stat(
                    data,
                    [
                        "BlockedQueries",
                        "blocked_queries",
                        "BlockedToday",
                        "blocked_today",
                    ],
                )
                / max(
                    _get_stat(
                        data,
                        [
                            "TotalQueries",
                            "total_queries",
                            "QueriesToday",
                            "queries_today",
                        ],
                    ),
                    1,
                )
                * 100
            ),
            0,
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="unique_clients",
        name="Unique Clients",
        translation_key="unique_clients",
        icon="mdi:lan",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: _get_stat(data, ["UniqueClients", "unique_clients"]),
    ),
    ShieldDNSSensorEntityDescription(
        key="avg_response_time",
        name="Avg. Response Time",
        translation_key="avg_response_time",
        icon="mdi:timer-outline",
        native_unit_of_measurement="ms",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: round(_get_stat(data, ["average_latency"], 0.0), 0),
    ),
    ShieldDNSSensorEntityDescription(
        key="cache_hit_ratio",
        name="Cache Hit Ratio",
        translation_key="cache_hit_ratio",
        icon="mdi:database-check",
        native_unit_of_measurement="%",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: round(
            (
                _get_stat(data, ["cache_hits", "CacheHits"])
                / max(
                    _get_stat(
                        data,
                        [
                            "TotalQueries",
                            "total_queries",
                            "QueriesToday",
                            "queries_today",
                        ],
                    ),
                    1,
                )
                * 100
            ),
            0,
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="db_size",
        name="Database Size",
        translation_key="db_size",
        icon="mdi:database",
        native_unit_of_measurement="MB",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: round(_get_stat(data, ["db_size_mb"], 0.0), 2),
    ),
    ShieldDNSSensorEntityDescription(
        key="ram_usage",
        name="Memory Usage",
        translation_key="ram_usage",
        icon="mdi:memory",
        native_unit_of_measurement="MB",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: round(_get_stat(data, ["ram_used_mb"], 0.0), 0),
    ),
    ShieldDNSSensorEntityDescription(
        key="cpu_usage",
        name="CPU Load (1m)",
        translation_key="cpu_usage",
        icon="mdi:cpu-64-bit",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: round(_get_stat(data, ["cpu_usage"], 0.0), 2),
    ),
    ShieldDNSSensorEntityDescription(
        key="auto_blocked_count",
        name="Auto-Blocked Clients",
        translation_key="auto_blocked_count",
        icon="mdi:account-lock",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: _get_stat(data, ["num_auto_blocked"], 0),
    ),
    ShieldDNSSensorEntityDescription(
        key="connected_clients",
        name="Connected Clients",
        translation_key="connected_clients",
        icon="mdi:account-group",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: len(data.get("clients", [])),
    ),
    ShieldDNSSensorEntityDescription(
        key="active_qps",
        name="Current QPS",
        translation_key="active_qps",
        icon="mdi:speedometer",
        native_unit_of_measurement="qps",
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.0",
        value_fn=lambda data: round(_get_stat(data, ["active_qps"], 0.0), 1),
    ),
    ShieldDNSSensorEntityDescription(
        key="uptime",
        name="System Uptime",
        translation_key="uptime",
        icon="mdi:timer-sand",
        native_unit_of_measurement="s",
        entity_registry_enabled_default=False,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        required_version="1.6.0",
        value_fn=lambda data: _get_stat(data, ["uptime_seconds"], 0),
    ),
    ShieldDNSSensorEntityDescription(
        key="blocked_domains",
        name="Blocked Domains (Total)",
        translation_key="blocked_domains",
        icon="mdi:list-status",
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.6.5",
        value_fn=lambda data: _get_stat(data, ["blocked_domains"], 0),
    ),
    ShieldDNSSensorEntityDescription(
        key="top_blocked_domain",
        name="Top Blocked Domain",
        translation_key="top_blocked_domain",
        icon="mdi:shield-bug",
        required_version="1.8.0",
        value_fn=lambda data: (data.get("top_blocked") or [{"domain": None}])[0].get(
            "domain"
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="top_client",
        name="Top Client",
        translation_key="top_client",
        icon="mdi:account-star",
        required_version="1.8.0",
        value_fn=lambda data: (
            (tc := (data.get("top_clients") or [{}])[0])
            and (tc.get("client_alias") or tc.get("client_ip"))
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="cluster_role",
        name="Cluster Role",
        translation_key="cluster_role",
        icon="mdi:server-network",
        entity_category=EntityCategory.DIAGNOSTIC,
        required_version="1.10.0",
        value_fn=lambda data: data.get("cluster", {}).get("role", "standalone"),
    ),
    ShieldDNSSensorEntityDescription(
        key="cluster_node_type",
        name="Cluster Node Type",
        translation_key="cluster_node_type",
        icon="mdi:server-security",
        entity_category=EntityCategory.DIAGNOSTIC,
        required_version="1.10.0",
        value_fn=lambda data: data.get("cluster", {}).get("instance_type", "private"),
    ),
    ShieldDNSSensorEntityDescription(
        key="cluster_replicas",
        name="Connected Replicas",
        translation_key="cluster_replicas",
        icon="mdi:server-plus",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        required_version="1.10.0",
        value_fn=lambda data: len(data.get("cluster", {}).get("replicas", [])),
    ),
    ShieldDNSSensorEntityDescription(
        key="enabled_apps_count",
        name="Enabled Control Center Apps",
        translation_key="enabled_apps_count",
        icon="mdi:apps",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(
            data.get("apps_status", {}).get("enabled_apps", ["shielddns"])
        ),
    ),
    ShieldDNSSensorEntityDescription(
        key="topology_nodes_count",
        name="Unified Topology Nodes",
        translation_key="topology_nodes_count",
        icon="mdi:graph-outline",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.get("topology", {}).get("nodes", [])),
    ),
    ShieldDNSSensorEntityDescription(
        key="topology_links_count",
        name="Unified Topology Links",
        translation_key="topology_links_count",
        icon="mdi:vector-polyline",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.get("topology", {}).get("edges", [])),
    ),
    ShieldDNSSensorEntityDescription(
        key="netui_audit_findings",
        name="NetUI Security Audit Findings",
        translation_key="netui_audit_findings",
        icon="mdi:shield-search",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.get("netui", {}).get("audit_findings_count", 0),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ShieldDNS sensor based on a config entry."""
    coordinator: ShieldDNSDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    added_keys: set[str] = set()

    def _async_add_supported_sensors() -> None:
        data = coordinator.data or {}
        version_str = (
            data.get("stats", {}).get("version", "0.0.0")
            if isinstance(data, dict)
            else "0.0.0"
        )
        current_ver = AwesomeVersion(version_str)
        new_entities: list[ShieldDNSSensor] = []
        for description in SENSORS:
            if description.key in added_keys:
                continue
            if description.required_version is None or (
                coordinator.data is not None
                and current_ver >= AwesomeVersion(description.required_version)
            ):
                added_keys.add(description.key)
                new_entities.append(
                    ShieldDNSSensor(coordinator, description, entry.entry_id)
                )
        if new_entities:
            async_add_entities(new_entities)

    _async_add_supported_sensors()
    entry.async_on_unload(coordinator.async_add_listener(_async_add_supported_sensors))


class ShieldDNSSensor(ShieldDNSEntity, SensorEntity):
    """Representation of a ShieldDNS sensor."""

    entity_description: ShieldDNSSensorEntityDescription

    def __init__(
        self,
        coordinator: ShieldDNSDataUpdateCoordinator,
        description: ShieldDNSSensorEntityDescription,
        entry_id: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry_id)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    @property
    def entity_registry_enabled_default(self) -> bool:
        """Determine if sensor should be enabled by default based on instance role and mode."""
        if self.entity_description.entity_registry_enabled_default is False:
            return False

        cluster = (
            self.coordinator.data.get("cluster", {}) if self.coordinator.data else {}
        )
        role = cluster.get("role", "standalone")

        # Cluster-specific sensors
        if self.entity_description.key in ("cluster_role", "cluster_node_type"):
            return role in ("primary", "replica")
        if self.entity_description.key == "cluster_replicas":
            return role == "primary"

        # In pure private mode, public internet-specific stats or items can default appropriately
        return True

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

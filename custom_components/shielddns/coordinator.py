"""DataUpdateCoordinator for ShieldDNS."""

import asyncio
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .client import (
    ShieldDNSApiClient,
    ShieldDNSApiClientAuthenticationError,
    ShieldDNSApiClientError,
    ShieldDNSApiClientNotFoundError,
)

try:
    from homeassistant.helpers.update_coordinator import UpdateFailedUnreachable
except ImportError:  # HA < 2026.12
    UpdateFailedUnreachable = UpdateFailed  # type: ignore[misc,assignment]

from .const import DOMAIN, LOGGER


class ShieldDNSDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching ShieldDNS data."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: ShieldDNSApiClient,
        host: str,
        port: int,
        update_interval: int,
    ) -> None:
        """Initialize."""
        self.client = client
        self.host = host
        self.port = port
        self._apps_status_supported = True
        self._topology_supported = True
        self._openwrt_overview_supported = True
        # config_entry was added in Home Assistant 2024.12
        import inspect

        init_kwargs: dict[str, Any] = {
            "update_interval": timedelta(minutes=update_interval),
        }
        if (
            "config_entry"
            in inspect.signature(DataUpdateCoordinator.__init__).parameters
        ):
            init_kwargs["config_entry"] = config_entry

        super().__init__(
            hass,
            LOGGER,
            name=f"{DOMAIN} ({host}:{port})",
            **init_kwargs,
        )

    @property
    def admin_url(self) -> str:
        """Return the admin URL."""
        protocol = "https" if self.client.use_ssl else "http"
        return f"{protocol}://{self.host}:{self.port}/admin"

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data via api client."""
        try:
            stats_task = self.client.get_stats()
            filtering_task = self.client.get_filtering_status()
            clients_task = self.client.get_clients()
            top_blocked_task = self.client.get_top_blocked()
            top_clients_task = self.client.get_top_clients()
            cluster_task = self.client.get_cluster_status()
            apps_task = (
                self.client.get_apps_status()
                if self._apps_status_supported
                else asyncio.sleep(0, result={})
            )
            topology_task = (
                self.client.get_unified_topology()
                if self._topology_supported
                else asyncio.sleep(0, result={})
            )

            results = await asyncio.gather(
                stats_task,
                filtering_task,
                clients_task,
                top_blocked_task,
                top_clients_task,
                cluster_task,
                apps_task,
                topology_task,
                return_exceptions=True,
            )

            (
                stats,
                filtering_status,
                clients,
                top_blocked,
                top_clients,
                cluster,
                apps_status,
                topology,
            ) = results

            if isinstance(stats, Exception):
                raise stats
            if isinstance(filtering_status, Exception):
                raise filtering_status

            if isinstance(apps_status, ShieldDNSApiClientNotFoundError):
                LOGGER.debug(
                    "ShieldDNS %s:%s does not expose /api/apps/status; disabling optional poll",
                    self.host,
                    self.port,
                )
                self._apps_status_supported = False
            if isinstance(topology, ShieldDNSApiClientNotFoundError):
                LOGGER.debug(
                    "ShieldDNS %s:%s does not expose /api/topology; disabling optional poll",
                    self.host,
                    self.port,
                )
                self._topology_supported = False

            apps_dict = (
                apps_status
                if not isinstance(apps_status, Exception)
                and isinstance(apps_status, dict)
                else {}
            )
            netui_summary: dict[str, Any] = {}
            ow_cfg = (
                apps_dict.get("openwrt", {})
                if isinstance(apps_dict.get("openwrt"), dict)
                else {}
            )
            if (
                self._openwrt_overview_supported
                and "openwrt" in apps_dict.get("enabled_apps", [])
                and ow_cfg.get("has_credentials")
            ):
                try:
                    ow = await self.client.get_openwrt_netui_status()
                    if isinstance(ow, dict):
                        findings = [
                            f
                            for f in ow.get("audit_findings", [])
                            if not f.get("fixed", False)
                        ]
                        netui_summary = {
                            "audit_findings_count": len(findings),
                            "pending_tx": ow.get("pending_tx"),
                        }
                except (
                    ShieldDNSApiClientAuthenticationError,
                    ShieldDNSApiClientNotFoundError,
                ) as err:
                    LOGGER.debug(
                        "OpenWrt NetUI status disabled for %s:%s: %s",
                        self.host,
                        self.port,
                        err,
                    )
                    self._openwrt_overview_supported = False
                    netui_summary = {}
                except ShieldDNSApiClientError as err:
                    LOGGER.debug("OpenWrt NetUI status fetch skipped: %s", err)
                    netui_summary = {}

            data = {
                "stats": stats,
                "filtering_status": filtering_status,
                "cluster": cluster
                if not isinstance(cluster, Exception) and cluster
                else {},
                "clients": clients
                if not isinstance(clients, Exception) and clients
                else [],
                "top_blocked": top_blocked
                if not isinstance(top_blocked, Exception) and top_blocked
                else [],
                "top_clients": top_clients
                if not isinstance(top_clients, Exception) and top_clients
                else [],
                "apps_status": apps_dict,
                "topology": topology
                if not isinstance(topology, Exception) and isinstance(topology, dict)
                else {},
                "netui": netui_summary,
            }
            LOGGER.debug("ShieldDNS data update: %s", data)
            return data
        except ShieldDNSApiClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(
                f"Authentication failed for {self.host}:{self.port}: {exception}"
            ) from exception
        except ShieldDNSApiClientError as exception:
            raise UpdateFailedUnreachable(
                f"Error communicating with API ({self.host}:{self.port}): {exception}"
            ) from exception

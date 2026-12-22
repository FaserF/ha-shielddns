"""Tests for ShieldDNS Multi-App, Unified Topology, and NetUI entities."""

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.shielddns.const import CONF_HOST, CONF_PORT, CONF_TOKEN, DOMAIN


async def test_multi_app_topology_and_netui_entities(hass: HomeAssistant) -> None:
    """Verify unique ShieldDNS multi-app, topology, and NetUI sensors/binary_sensors/buttons."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "192.168.1.100", CONF_PORT: 443, CONF_TOKEN: "test"},
    )
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.shielddns.client.ShieldDNSApiClient.get_stats",
            return_value={"TotalQueries": 100, "BlockedQueries": 20},
        ),
        patch(
            "custom_components.shielddns.client.ShieldDNSApiClient.get_filtering_status",
            return_value={"enabled": True},
        ),
        patch(
            "custom_components.shielddns.client.ShieldDNSApiClient.get_apps_status",
            return_value={
                "enabled_apps": ["shielddns", "openwrt", "fritzbox"],
                "openwrt": {"has_credentials": True},
            },
        ),
        patch(
            "custom_components.shielddns.client.ShieldDNSApiClient.get_unified_topology",
            return_value={
                "nodes": [{"id": "n1"}, {"id": "n2"}],
                "edges": [{"from": "n1", "to": "n2"}],
            },
        ),
        patch(
            "custom_components.shielddns.client.ShieldDNSApiClient.get_openwrt_netui_status",
            return_value={
                "audit_findings": [{"id": "wps", "fixed": False}],
                "pending_tx": {"tx_id": "tx-1"},
            },
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert hass.states.get("sensor.shielddns_enabled_control_center_apps").state == "3"
    assert hass.states.get("sensor.shielddns_unified_topology_nodes").state == "2"
    assert hass.states.get("sensor.shielddns_unified_topology_links").state == "1"
    assert (
        hass.states.get("sensor.shielddns_netui_security_audit_findings").state == "1"
    )

    assert (
        hass.states.get("binary_sensor.shielddns_openwrt_app_integrated").state == "on"
    )
    assert (
        hass.states.get("binary_sensor.shielddns_fritz_box_app_integrated").state
        == "on"
    )
    assert (
        hass.states.get(
            "binary_sensor.shielddns_netui_30s_safety_rollback_active"
        ).state
        == "on"
    )

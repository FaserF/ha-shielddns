import { describe, expect, it } from "vitest";
import { resolveAsyncViewState, resolveInitialPanelRoute } from "@faserf/ha-ui";
import { extractShieldDnsSnapshot, filterShieldDnsMetrics } from "./views/domain-data";

describe("ha-shielddns flagship panel", () => {
  it("resolves initial panel route", () => {
    expect(resolveInitialPanelRoute({ startTab: "overview" }, "")).toEqual({
      tab: "overview",
      sysTab: "config",
    });
  });

  it("extracts DNS metrics and categorizes rows", () => {
    const overview = {
      entities: [
        { entity_id: "sensor.shielddns_blocked_queries", platform: "sensor" },
        { entity_id: "sensor.shielddns_block_percentage", platform: "sensor" },
        { entity_id: "sensor.shielddns_cache_hit_ratio", platform: "sensor" },
        { entity_id: "sensor.shielddns_active_qps", platform: "sensor" },
        { entity_id: "sensor.shielddns_cpu_usage", platform: "sensor" },
        { entity_id: "sensor.shielddns_cluster_role", platform: "sensor" },
      ],
      devices: {},
      query: "",
      platformFilter: "all",
      expandedEntityIds: {},
    };
    const hass = {
      states: {
        "sensor.shielddns_blocked_queries": { entity_id: "sensor.shielddns_blocked_queries", state: "1450", attributes: {} },
        "sensor.shielddns_block_percentage": { entity_id: "sensor.shielddns_block_percentage", state: "28.5", attributes: { unit_of_measurement: "%" } },
        "sensor.shielddns_cache_hit_ratio": { entity_id: "sensor.shielddns_cache_hit_ratio", state: "72.1", attributes: { unit_of_measurement: "%" } },
        "sensor.shielddns_active_qps": { entity_id: "sensor.shielddns_active_qps", state: "64", attributes: {} },
        "sensor.shielddns_cpu_usage": { entity_id: "sensor.shielddns_cpu_usage", state: "14.2", attributes: { unit_of_measurement: "%" } },
        "sensor.shielddns_cluster_role": { entity_id: "sensor.shielddns_cluster_role", state: "primary", attributes: {} },
      },
    };

    const snap = extractShieldDnsSnapshot(hass, overview);
    expect(snap.blockedQueries).toBe(1450);
    expect(snap.blockPercentage).toBe(28.5);
    expect(snap.cacheHitRatio).toBe(72.1);
    expect(snap.activeQps).toBe(64);
    expect(snap.clusterRole).toBe("primary");
    expect(filterShieldDnsMetrics(snap.metrics, "", "system")).toHaveLength(1);
    expect(filterShieldDnsMetrics(snap.metrics, "", "cluster")).toHaveLength(1);
    expect(filterShieldDnsMetrics(snap.metrics, "", "dns")).toHaveLength(4);
  });

  it("resolves all 4 async view states", () => {
    expect(resolveAsyncViewState({ loading: true, data: [] }).status).toBe("loading");
    expect(resolveAsyncViewState({ loading: false, error: "Boom", data: [] }).status).toBe("error");
    expect(resolveAsyncViewState({ loading: false, data: [] }).status).toBe("empty");
    expect(resolveAsyncViewState({ loading: false, data: [1] }).status).toBe("data");
  });
});

import { html, nothing, type TemplateResult } from "lit";
import {
  type AutoOverviewState,
  fmtNumber,
  fmtPercent,
  type HaRepoMeta,
  type OverviewHassApi,
  renderAsyncView,
  renderBarComparison,
  renderBentoKpiCard,
  renderConnectionPulse,
  renderDataTableOrCards,
  renderDonutChartSvg,
  renderHeroCard,
  renderSearchFilterBar,
  renderStatusPill,
} from "@faserf/ha-ui";
import {
  extractShieldDnsSnapshot,
  filterShieldDnsMetrics,
  type ShieldDnsMetricRow,
} from "./domain-data";

export interface ShieldDnsCustomViewCallbacks {
  query: string;
  activeChip: string;
  ruleDomain: string;
  busyAction: string;
  actionFeedback: { tone: "ok" | "err"; message: string } | null;
  onQueryChange: (q: string) => void;
  onChipChange: (chip: string) => void;
  onRuleDomainChange: (domain: string) => void;
  onReload: () => void;
  onCallService: (key: string, domain: string, service: string, data?: Record<string, unknown>) => void;
}

/**
 * ShieldDNS Flagship Subpage — query blocking analytics, resource telemetry,
 * quick domain allow/block rule controls, and searchable DNS metric explorer.
 */
export function renderCustomView(
  meta: HaRepoMeta,
  hass: OverviewHassApi | undefined,
  overview: AutoOverviewState,
  cb: ShieldDnsCustomViewCallbacks,
): TemplateResult {
  const snap = extractShieldDnsSnapshot(hass, overview);
  const filtered = filterShieldDnsMetrics(snap.metrics, cb.query, cb.activeChip);
  const trimmedDomain = cb.ruleDomain.trim();

  return html`
    <div class="ha-tab-enter fp-root">
      ${renderHeroCard({
        eyebrow: `${meta.domain} dns shield`,
        value: `${fmtPercent(snap.blockPercentage / 100)} Blocked`,
        subtitle: `${fmtNumber(snap.blockedQueries)} blocked queries • ${fmtNumber(snap.activeQps)} QPS • Role: ${snap.clusterRole}`,
        badge: renderStatusPill(`v${meta.version}`, "accent"),
        actions: html`
          <div class="fp-actions-row">
            ${renderConnectionPulse(snap.protectionOnline, snap.protectionOnline ? "Protected" : "Offline")}
            <button
              type="button"
              class="fp-btn fp-btn-primary fp-btn-sm"
              @click=${cb.onReload}
            >
              Refresh Metrics
            </button>
          </div>
        `,
      })}

      ${cb.actionFeedback
        ? html`
            <div class="fp-banner ${cb.actionFeedback.tone === "ok" ? "fp-banner-ok" : "fp-banner-err"}" role="status">
              <span>${cb.actionFeedback.message}</span>
            </div>
          `
        : nothing}

      ${renderAsyncView(
        {
          loading: overview.loading && overview.entities.length === 0,
          error: overview.error,
          data: overview.entities,
          emptyHeading: "No ShieldDNS telemetry available",
          emptyDescription: "Confirm the ShieldDNS integration is connected and refresh metrics.",
          emptyActionLabel: "Retry",
        },
        {
          skeletonCount: 4,
          skeletonHeight: "3.25rem",
          onRetry: cb.onReload,
          onEmptyAction: cb.onReload,
          renderData: () => html`
            <div class="fp-kpi-grid">
              ${renderBentoKpiCard({
                label: "Blocked Queries",
                value: fmtNumber(snap.blockedQueries),
                delta: fmtPercent(snap.blockPercentage / 100),
                deltaTone: "pos",
              })}
              ${renderBentoKpiCard({
                label: "Active QPS",
                value: fmtNumber(snap.activeQps),
                sparkline: snap.sparklineQps,
                sub: snap.avgResponseTimeMs !== null ? `${fmtNumber(snap.avgResponseTimeMs)} ms avg` : "latency pending",
              })}
              ${renderBentoKpiCard({
                label: "Cache Hit Ratio",
                value: fmtPercent(snap.cacheHitRatio / 100),
                sub: `${fmtNumber(snap.connectedClients)} connected`,
              })}
              ${renderBentoKpiCard({
                label: "Blocked Domains",
                value: fmtNumber(snap.blockedDomains),
                sub: `${fmtNumber(snap.autoBlockedCount)} auto-blocked`,
              })}
            </div>

            <div class="fp-analytics-grid">
              <div class="fp-surface-card">
                <h3 class="fp-section-title">Query Filtering Ratio</h3>
                ${renderDonutChartSvg(snap.blockSegments, {
                  centerLabel: "Blocked",
                  centerValue: fmtPercent(snap.blockPercentage / 100),
                  size: 168,
                  formatValue: (v) => fmtPercent(v / 100),
                  emptyHeading: "No query ratio data yet",
                })}
              </div>
              <div class="fp-surface-card">
                <h3 class="fp-section-title">Performance &amp; Resource Health</h3>
                ${renderBarComparison(snap.resourceBreakdown, {
                  emptyHeading: "No performance metrics reported",
                })}
              </div>
            </div>

            <div class="fp-surface-card">
              <div class="fp-card-header">
                <div>
                  <h3 class="fp-section-title">Domain Rules Control</h3>
                  <p class="fp-muted fp-subtitle">
                    Quickly block, allow, or remove a custom DNS rule via ShieldDNS services.
                  </p>
                </div>
              </div>
              <div class="fp-form-row">
                <input
                  type="text"
                  class="fp-input"
                  placeholder="tracker.example.com"
                  aria-label="Domain name for DNS rule"
                  .value=${cb.ruleDomain}
                  @input=${(e: Event) => cb.onRuleDomainChange((e.target as HTMLInputElement).value)}
                />
                <button
                  type="button"
                  class="fp-btn fp-btn-danger fp-btn-sm"
                  ?disabled=${!trimmedDomain || cb.busyAction === "block_domain"}
                  @click=${() =>
                    cb.onCallService("block_domain", "shielddns", "block_domain", {
                      domain: trimmedDomain,
                    })}
                >
                  Block Domain
                </button>
                <button
                  type="button"
                  class="fp-btn fp-btn-primary fp-btn-sm"
                  ?disabled=${!trimmedDomain || cb.busyAction === "allow_domain"}
                  @click=${() =>
                    cb.onCallService("allow_domain", "shielddns", "allow_domain", {
                      domain: trimmedDomain,
                    })}
                >
                  Allow Domain
                </button>
                <button
                  type="button"
                  class="fp-btn fp-btn-sm"
                  ?disabled=${!trimmedDomain || cb.busyAction === "remove_rule"}
                  @click=${() =>
                    cb.onCallService("remove_rule", "shielddns", "remove_rule", {
                      domain: trimmedDomain,
                    })}
                >
                  Remove Rule
                </button>
              </div>
              <div class="fp-kv-grid">
                <div class="fp-kv-item">
                  <span class="fp-kv-label">Top Blocked Domain</span>
                  <span class="fp-kv-value fp-mono">${snap.topBlockedDomain}</span>
                </div>
                <div class="fp-kv-item">
                  <span class="fp-kv-label">Top Client</span>
                  <span class="fp-kv-value fp-mono">${snap.topClient}</span>
                </div>
                <div class="fp-kv-item">
                  <span class="fp-kv-label">Cluster Role</span>
                  <span class="fp-kv-value">${snap.clusterRole} (${snap.clusterNodeType})</span>
                </div>
                <div class="fp-kv-item">
                  <span class="fp-kv-label">Replicas / Apps</span>
                  <span class="fp-kv-value">
                    ${snap.clusterReplicas !== null ? fmtNumber(snap.clusterReplicas) : "—"} /
                    ${snap.enabledAppsCount !== null ? fmtNumber(snap.enabledAppsCount) : "—"}
                  </span>
                </div>
              </div>
            </div>

            <div class="fp-surface-card">
              <div class="fp-card-header">
                <h3 class="fp-section-title">Live Telemetry Entities</h3>
                <span class="fp-muted fp-num">${fmtNumber(filtered.length)} of ${fmtNumber(snap.metrics.length)} shown</span>
              </div>
              ${renderSearchFilterBar({
                query: cb.query,
                placeholder: "Filter DNS, system, or cluster metrics…",
                onQueryChange: cb.onQueryChange,
                activeChip: cb.activeChip,
                onChipChange: cb.onChipChange,
                chips: [
                  { id: "all", label: "All", count: snap.metrics.length },
                  { id: "dns", label: "DNS", count: snap.metrics.filter((m) => m.category === "dns").length },
                  { id: "system", label: "System", count: snap.metrics.filter((m) => m.category === "system").length },
                  { id: "cluster", label: "Cluster", count: snap.metrics.filter((m) => m.category === "cluster").length },
                ],
              })}

              ${filtered.length === 0
                ? html`<faserf-empty-state heading="No matching metrics" description="Adjust your search query or chip filter."></faserf-empty-state>`
                : renderDataTableOrCards<ShieldDnsMetricRow>(
                    filtered,
                    [
                      {
                        key: "label",
                        label: "Metric",
                        render: (row) => html`
                          <div>
                            <strong>${row.label}</strong>
                            <div class="fp-muted fp-mono">${row.entityId}</div>
                          </div>
                        `,
                      },
                      {
                        key: "category",
                        label: "Category",
                        render: (row) => html`<span class="fp-tag">${row.category}</span>`,
                      },
                      {
                        key: "value",
                        label: "Value",
                        render: (row) => html`<strong class="fp-num">${row.value} ${row.rawUnit}</strong>`,
                      },
                      {
                        key: "status",
                        label: "State",
                        render: (row) => renderStatusPill(row.healthy ? "Healthy" : "Unavailable", row.healthy ? "pos" : "warn"),
                      },
                    ],
                    (row) => html`
                      <div class="fp-mobile-card">
                        <div class="fp-mobile-row">
                          <strong>${row.label}</strong>
                          ${renderStatusPill(row.healthy ? "Healthy" : "Unavailable", row.healthy ? "pos" : "warn")}
                        </div>
                        <div class="fp-mobile-row fp-muted">
                          <span class="fp-tag">${row.category}</span>
                          <strong class="fp-num">${row.value} ${row.rawUnit}</strong>
                        </div>
                      </div>
                    `,
                  )}
            </div>
          `,
        },
      )}
    </div>
  `;
}

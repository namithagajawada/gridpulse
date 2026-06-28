import React, { useEffect, useState } from "react";
import { api } from "../api";

function pct(x) {
  if (x === null || x === undefined) return "—";
  return `${Math.round(x * 100)}%`;
}

function healthColor(score) {
  if (score >= 75) return "var(--teal)";
  if (score >= 55) return "var(--amber)";
  return "var(--red)";
}

export default function MetricsPanel() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  async function load() {
    try {
      const m = await api.getMetrics();
      setData(m);
      setError(null);
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => { load(); }, []);

  if (error) return <div className="empty-note">Couldn't load metrics: {error}</div>;
  if (!data) return <div className="loading-flicker">Loading metrics…</div>;

  const { totals, review_breakdown, approval_rate, category_success, accounts, avg_health } = data;

  return (
    <div>
      <div className="account-header" style={{ border: "none", marginBottom: 18 }}>
        <div>
          <h1>Platform metrics</h1>
          <div className="stat-row">
            <div className="stat">Interactions processed<b>{totals.interactions}</b></div>
            <div className="stat">Recommendations generated<b>{totals.recommendations}</b></div>
            <div className="stat">Outcomes recorded<b>{totals.outcomes_recorded}</b></div>
            <div className="stat">Accounts<b>{totals.accounts}</b></div>
          </div>
        </div>
        <button className="btn-ghost" onClick={load}>Refresh</button>
      </div>

      <div className="panel">
        <h2>Human-in-the-loop review breakdown</h2>
        <div className="signal-grid" style={{ gridTemplateColumns: "repeat(5, 1fr)" }}>
          {Object.entries(review_breakdown).map(([status, count]) => (
            <div key={status} style={{ textAlign: "center" }}>
              <div className="confidence-num" style={{ fontSize: 22, display: "block", marginBottom: 4 }}>{count}</div>
              <div className="rec-category" style={{ marginBottom: 0 }}>{status}</div>
            </div>
          ))}
        </div>
        <div style={{ marginTop: 16, fontSize: 13, color: "var(--muted)" }}>
          Approval rate (of reviewed recommendations): <span className="mono" style={{ color: "var(--teal)" }}>{pct(approval_rate)}</span>
        </div>
      </div>

      <div className="panel">
        <h2>Recommendation success rate by category</h2>
        {category_success.length === 0 && <div className="empty-note">No recommendations generated yet.</div>}
        {category_success.map((c) => (
          <div key={c.category} style={{ marginBottom: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6, fontSize: 12.5 }}>
              <span>{c.category}</span>
              <span className="mono" style={{ color: "var(--muted)" }}>
                {pct(c.success_rate)} success · {c.outcomes_recorded} outcome{c.outcomes_recorded === 1 ? "" : "s"} recorded
              </span>
            </div>
            <div className="confidence-track" style={{ width: "100%" }}>
              <div className="confidence-fill" style={{ width: `${c.success_rate * 100}%` }} />
            </div>
          </div>
        ))}
        <div className="empty-note" style={{ marginTop: 10 }}>
          Categories with no outcomes yet show a neutral 50% prior — submit an outcome via the dashboard
          (approve a recommendation, then report whether it worked) to sharpen this number.
        </div>
      </div>

      <div className="panel">
        <h2>Account health overview <span className="mono" style={{ color: "var(--muted)", fontSize: 12 }}>avg {avg_health}</span></h2>
        {accounts.map((a) => (
          <div key={a.id} style={{ marginBottom: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 5, fontSize: 13 }}>
              <span>{a.name}</span>
              <span className="mono" style={{ color: healthColor(a.health_score) }}>{Math.round(a.health_score)}</span>
            </div>
            <div className="health-bar">
              <div className="health-fill" style={{ width: `${a.health_score}%`, background: healthColor(a.health_score) }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
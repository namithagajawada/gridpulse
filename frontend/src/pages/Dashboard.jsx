// import React, { useEffect, useState, useCallback } from "react";
// import { api } from "../api";
// import PipelineTrace from "../components/PipelineTrace";
// import RecommendationCard from "../components/RecommendationCard";
// import ThemeToggle from "../components/ThemeToggle";

// const CHANNELS = [
//   ["meeting_transcript", "Meeting transcript"],
//   ["call_transcript", "Call transcript"],
//   ["email", "Email"],
//   ["crm_note", "CRM note"],
//   ["support_ticket", "Support ticket"],
// ];

// function healthColor(score) {
//   if (score >= 75) return "var(--teal)";
//   if (score >= 55) return "var(--amber)";
//   return "var(--red)";
// }

// export default function Dashboard({ onHome }) {
//   const [accounts, setAccounts] = useState([]);
//   const [selectedId, setSelectedId] = useState(null);
//   const [detail, setDetail] = useState(null);
//   const [channel, setChannel] = useState(CHANNELS[0][0]);
//   const [text, setText] = useState("");
//   const [running, setRunning] = useState(false);
//   const [pipelineResult, setPipelineResult] = useState(null);

//   const loadAccounts = useCallback(async () => {
//     const list = await api.listAccounts();
//     setAccounts(list);
//     if (!selectedId && list.length) setSelectedId(list[0].id);
//   }, [selectedId]);

//   const loadDetail = useCallback(async (id) => {
//     if (!id) return;
//     const d = await api.getAccount(id);
//     setDetail(d);
//   }, []);

//   useEffect(() => { loadAccounts(); }, []);
//   useEffect(() => { loadDetail(selectedId); setPipelineResult(null); }, [selectedId]);

//   async function runPipeline() {
//     if (!text.trim()) return;
//     setRunning(true);
//     try {
//       const result = await api.submitInteraction({ account_id: selectedId, channel, text });
//       setPipelineResult(result);
//       setText("");
//       await loadDetail(selectedId);
//       await loadAccounts();
//     } finally {
//       setRunning(false);
//     }
//   }

//   async function refreshAfterReview() {
//     await loadDetail(selectedId);
//   }

//   const account = detail?.account;
//   const pendingRecs = (detail?.recommendations || []).filter((r) => r.status === "pending");
//   const decidedRecs = (detail?.recommendations || []).filter((r) => r.status !== "pending");

//   return (
//     <div className="app-shell">
//       <ThemeToggle />
//       <aside className="rail">
//         <div className="brand" style={{ cursor: "pointer" }} onClick={onHome}><span className="dot" />GridPulse</div>
//         <div className="brand-sub">Agentic Next Best Action</div>
//         <div className="rail-section-label">Accounts</div>
//         {accounts.map((a) => (
//           <div
//             key={a.id}
//             className={`account-card ${a.id === selectedId ? "active" : ""}`}
//             onClick={() => setSelectedId(a.id)}
//           >
//             <div className="account-name">{a.name}</div>
//             <div className="account-meta">
//               <span>{a.industry}</span>
//               <span className="mono">{Math.round(a.health_score)}</span>
//             </div>
//             <div className="health-bar">
//               <div className="health-fill" style={{ width: `${a.health_score}%`, background: healthColor(a.health_score) }} />
//             </div>
//           </div>
//         ))}
//       </aside>

//       <main className="main">
//         {account && (
//           <>
//             <div className="account-header">
//               <div>
//                 <h1>{account.name}</h1>
//                 <div className="stat-row">
//                   <div className="stat">ARR<b>${Math.round(account.arr).toLocaleString()}</b></div>
//                   <div className="stat">Sites<b>{account.sites}</b></div>
//                   <div className="stat">Renewal<b>{account.renewal_date}</b></div>
//                   <div className="stat">Segment<b>{account.segment}</b></div>
//                 </div>
//               </div>
//               <div className="health-pill" style={{ color: healthColor(account.health_score), borderColor: healthColor(account.health_score) }}>
//                 HEALTH {Math.round(account.health_score)}
//               </div>
//             </div>

//             <div className="panel">
//               <h2>New interaction intake</h2>
//               <select value={channel} onChange={(e) => setChannel(e.target.value)}>
//                 {CHANNELS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
//               </select>
//               <textarea
//                 placeholder="Paste a meeting transcript, email, CRM note, or support ticket..."
//                 value={text}
//                 onChange={(e) => setText(e.target.value)}
//               />
//               <button className="btn-run" disabled={running || !text.trim()} onClick={runPipeline}>
//                 {running ? "Running agent pipeline..." : "Run Next Best Action pipeline"}
//               </button>
//             </div>

//             {pipelineResult && (
//               <div className="panel">
//                 <h2>Pipeline trace — this run</h2>
//                 <PipelineTrace trace={pipelineResult.trace} />

//                 <div className="section-title" style={{ marginTop: 8 }}>Risks &amp; opportunities detected</div>
//                 <div className="signal-grid">
//                   <div>
//                     {pipelineResult.risks.length === 0 && <div className="empty-note">No risks detected.</div>}
//                     {pipelineResult.risks.map((r, i) => (
//                       <div className="signal-card risk" key={i}>
//                         <div className="signal-type">
//                           {r.type}
//                           <span className={`severity-tag severity-${r.severity}`}>{r.severity}</span>
//                         </div>
//                         <div className="signal-evidence">{r.evidence}</div>
//                       </div>
//                     ))}
//                   </div>
//                   <div>
//                     {pipelineResult.opportunities.length === 0 && <div className="empty-note">No opportunities detected.</div>}
//                     {pipelineResult.opportunities.map((o, i) => (
//                       <div className="signal-card opportunity" key={i}>
//                         <div className="signal-type">{o.type}</div>
//                         <div className="signal-evidence">{o.evidence} — impact: {o.estimated_impact}</div>
//                       </div>
//                     ))}
//                   </div>
//                 </div>
//               </div>
//             )}

//             <div className="section-title">Pending recommendations</div>
//             {pendingRecs.length === 0 && <div className="empty-note">No pending recommendations for this account.</div>}
//             {pendingRecs.map((r) => (
//               <RecommendationCard key={r.id} rec={r} onReviewed={refreshAfterReview} />
//             ))}

//             {decidedRecs.length > 0 && (
//               <>
//                 <div className="section-title">Reviewed history</div>
//                 {decidedRecs.map((r) => (
//                   <RecommendationCard key={r.id} rec={r} onReviewed={refreshAfterReview} />
//                 ))}
//               </>
//             )}
//           </>
//         )}
//       </main>
//     </div>
//   );
// }

import React, { useEffect, useState, useCallback } from "react";
import { api } from "../api";
import PipelineTrace from "../components/PipelineTrace";
import RecommendationCard from "../components/RecommendationCard";
import ThemeToggle from "../components/ThemeToggle";
import MetricsPanel from "../components/MetricsPanel";
import AddAccountForm from "../components/AddAccountForm";

const CHANNELS = [
  ["meeting_transcript", "Meeting transcript"],
  ["call_transcript", "Call transcript"],
  ["email", "Email"],
  ["crm_note", "CRM note"],
  ["support_ticket", "Support ticket"],
];

function healthColor(score) {
  if (score >= 75) return "var(--teal)";
  if (score >= 55) return "var(--amber)";
  return "var(--red)";
}

export default function Dashboard({ onHome }) {
  const [tab, setTab] = useState("workspace"); // "workspace" | "metrics"
  const [showAddAccount, setShowAddAccount] = useState(false);
  const [accounts, setAccounts] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [channel, setChannel] = useState(CHANNELS[0][0]);
  const [text, setText] = useState("");
  const [running, setRunning] = useState(false);
  const [pipelineResult, setPipelineResult] = useState(null);

  const loadAccounts = useCallback(async () => {
    const list = await api.listAccounts();
    setAccounts(list);
    if (!selectedId && list.length) setSelectedId(list[0].id);
  }, [selectedId]);

  const loadDetail = useCallback(async (id) => {
    if (!id) return;
    const d = await api.getAccount(id);
    setDetail(d);
  }, []);

  useEffect(() => { loadAccounts(); }, []);
  useEffect(() => { loadDetail(selectedId); setPipelineResult(null); }, [selectedId]);

  async function runPipeline() {
    if (!text.trim()) return;
    setRunning(true);
    try {
      const result = await api.submitInteraction({ account_id: selectedId, channel, text });
      setPipelineResult(result);
      setText("");
      await loadDetail(selectedId);
      await loadAccounts();
    } finally {
      setRunning(false);
    }
  }

  async function refreshAfterReview() {
    await loadDetail(selectedId);
  }

  async function handleAccountCreated() {
    setShowAddAccount(false);
    await loadAccounts();
  }

  async function handleDeleteAccount(id, e) {
    e.stopPropagation();
    if (!window.confirm("Delete this account and all its interactions/recommendations?")) return;
    await api.deleteAccount(id);
    if (id === selectedId) setSelectedId(null);
    await loadAccounts();
  }

  const account = detail?.account;
  const pendingRecs = (detail?.recommendations || []).filter((r) => r.status === "pending");
  const decidedRecs = (detail?.recommendations || []).filter((r) => r.status !== "pending");

  return (
    <div className="app-shell">
      <ThemeToggle />
      <aside className="rail">
        <div className="brand" style={{ cursor: "pointer" }} onClick={onHome}><span className="dot" />GridPulse</div>
        <div className="brand-sub">Agentic Next Best Action</div>
        <div style={{ display: "flex", gap: 6, marginBottom: 16 }}>
          <button
            className={tab === "workspace" ? "btn-approve" : "btn-ghost"}
            style={{ flex: 1, fontSize: 11.5, padding: "7px 8px" }}
            onClick={() => setTab("workspace")}
          >
            Workspace
          </button>
          <button
            className={tab === "metrics" ? "btn-approve" : "btn-ghost"}
            style={{ flex: 1, fontSize: 11.5, padding: "7px 8px" }}
            onClick={() => setTab("metrics")}
          >
            Metrics
          </button>
        </div>
        <div className="rail-section-label" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span>Accounts ({accounts.length})</span>
          <button
            className="btn-ghost"
            style={{ padding: "2px 8px", fontSize: 11 }}
            onClick={() => setShowAddAccount((v) => !v)}
          >
            {showAddAccount ? "×" : "+ New"}
          </button>
        </div>

        {showAddAccount && (
          <AddAccountForm onCreated={handleAccountCreated} onCancel={() => setShowAddAccount(false)} />
        )}

        {accounts.map((a) => (
          <div
            key={a.id}
            className={`account-card ${a.id === selectedId ? "active" : ""}`}
            onClick={() => setSelectedId(a.id)}
          >
            <div className="account-name">
              {a.name}
              <span className="delete-account-btn" onClick={(e) => handleDeleteAccount(a.id, e)} title="Delete account">×</span>
            </div>
            <div className="account-meta">
              <span>{a.industry}</span>
              <span className="mono">{Math.round(a.health_score)}</span>
            </div>
            <div className="health-bar">
              <div className="health-fill" style={{ width: `${a.health_score}%`, background: healthColor(a.health_score) }} />
            </div>
          </div>
        ))}
      </aside>

      <main className="main">
        {tab === "metrics" ? (
          <MetricsPanel />
        ) : account && (
          <>
            <div className="account-header">
              <div>
                <h1>{account.name}</h1>
                <div className="stat-row">
                  <div className="stat">ARR<b>${Math.round(account.arr).toLocaleString()}</b></div>
                  <div className="stat">Sites<b>{account.sites}</b></div>
                  <div className="stat">Renewal<b>{account.renewal_date}</b></div>
                  <div className="stat">Segment<b>{account.segment}</b></div>
                </div>
              </div>
              <div className="health-pill" style={{ color: healthColor(account.health_score), borderColor: healthColor(account.health_score) }}>
                HEALTH {Math.round(account.health_score)}
              </div>
            </div>

            <div className="panel">
              <h2>New interaction intake</h2>
              <select value={channel} onChange={(e) => setChannel(e.target.value)}>
                {CHANNELS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
              <textarea
                placeholder="Paste a meeting transcript, email, CRM note, or support ticket..."
                value={text}
                onChange={(e) => setText(e.target.value)}
              />
              <button className="btn-run" disabled={running || !text.trim()} onClick={runPipeline}>
                {running ? "Running agent pipeline..." : "Run Next Best Action pipeline"}
              </button>
            </div>

            {pipelineResult && (
              <div className="panel">
                <h2>Pipeline trace — this run</h2>
                <PipelineTrace trace={pipelineResult.trace} />

                <div className="section-title" style={{ marginTop: 8 }}>Risks &amp; opportunities detected</div>
                <div className="signal-grid">
                  <div>
                    {pipelineResult.risks.length === 0 && <div className="empty-note">No risks detected.</div>}
                    {pipelineResult.risks.map((r, i) => (
                      <div className="signal-card risk" key={i}>
                        <div className="signal-type">
                          {r.type}
                          <span className={`severity-tag severity-${r.severity}`}>{r.severity}</span>
                        </div>
                        <div className="signal-evidence">{r.evidence}</div>
                      </div>
                    ))}
                  </div>
                  <div>
                    {pipelineResult.opportunities.length === 0 && <div className="empty-note">No opportunities detected.</div>}
                    {pipelineResult.opportunities.map((o, i) => (
                      <div className="signal-card opportunity" key={i}>
                        <div className="signal-type">{o.type}</div>
                        <div className="signal-evidence">{o.evidence} — impact: {o.estimated_impact}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            <div className="section-title">Pending recommendations</div>
            {pendingRecs.length === 0 && <div className="empty-note">No pending recommendations for this account.</div>}
            {pendingRecs.map((r) => (
              <RecommendationCard key={r.id} rec={r} onReviewed={refreshAfterReview} />
            ))}

            {decidedRecs.length > 0 && (
              <>
                <div className="section-title">Reviewed history</div>
                {decidedRecs.map((r) => (
                  <RecommendationCard key={r.id} rec={r} onReviewed={refreshAfterReview} />
                ))}
              </>
            )}
          </>
        )}
      </main>
    </div>
  );
}
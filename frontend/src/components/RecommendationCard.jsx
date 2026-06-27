import React, { useState } from "react";
import { api } from "../api";

export default function RecommendationCard({ rec, onReviewed }) {
  const [busy, setBusy] = useState(false);
  const [modifying, setModifying] = useState(false);
  const [modifiedText, setModifiedText] = useState(rec.action);

  const explanation = rec.explanation || {};
  const citations = explanation.citations || [];
  const evidence = explanation.evidence || [];

  async function review(action) {
    setBusy(true);
    try {
      await api.reviewRecommendation({
        recommendation_id: rec.id,
        action,
        modified_action: action === "modify" ? modifiedText : undefined,
      });
      onReviewed && onReviewed();
    } finally {
      setBusy(false);
      setModifying(false);
    }
  }

  const statusClass = {
    approved: "status-approved",
    rejected: "status-rejected",
    escalated: "status-escalated",
    modified: "status-modified",
  }[rec.status];

  return (
    <div className="rec-card">
      <div className="rec-top">
        <div>
          <div className="rec-priority">PRIORITY {rec.priority}</div>
          <div className="rec-action">{rec.action}</div>
          <div className="rec-category">{rec.category}</div>
        </div>
        <div className="confidence-gauge">
          <div className="confidence-track">
            <div className="confidence-fill" style={{ width: `${rec.confidence}%` }} />
          </div>
          <span className="confidence-num">{rec.confidence}%</span>
        </div>
      </div>

      <div className="rec-expected">Expected outcome: {rec.expected_outcome}</div>

      <div className="evidence-box">
        {explanation.reasoning && <div style={{ marginBottom: 6 }}>{explanation.reasoning}</div>}
        {evidence.filter(Boolean).map((e, i) => <div key={i}>• {e}</div>)}
        {citations.map((c, i) => (
          <span className="cite" key={i}>{c.title}</span>
        ))}
      </div>

      {rec.status === "pending" ? (
        modifying ? (
          <div>
            <textarea
              value={modifiedText}
              onChange={(e) => setModifiedText(e.target.value)}
              style={{ minHeight: 50 }}
            />
            <div className="rec-actions">
              <button className="btn-approve" disabled={busy} onClick={() => review("modify")}>Save modified action</button>
              <button className="btn-ghost" onClick={() => setModifying(false)}>Cancel</button>
            </div>
          </div>
        ) : (
          <div className="rec-actions">
            <button className="btn-approve" disabled={busy} onClick={() => review("approve")}>Approve</button>
            <button className="btn-reject" disabled={busy} onClick={() => review("reject")}>Reject</button>
            <button className="btn-escalate" disabled={busy} onClick={() => review("escalate")}>Escalate</button>
            <button className="btn-ghost" disabled={busy} onClick={() => setModifying(true)}>Modify</button>
          </div>
        )
      ) : (
        <span className={`status-tag ${statusClass}`}>{rec.status.toUpperCase()}</span>
      )}
    </div>
  );
}
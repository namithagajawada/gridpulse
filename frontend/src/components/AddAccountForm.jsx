import React, { useState } from "react";
import { api } from "../api";

const SEGMENTS = ["Enterprise", "Mid-Market", "SMB"];

export default function AddAccountForm({ onCreated, onCancel }) {
  const [name, setName] = useState("");
  const [industry, setIndustry] = useState("");
  const [segment, setSegment] = useState(SEGMENTS[1]);
  const [arr, setArr] = useState("");
  const [sites, setSites] = useState(1);
  const [renewalDate, setRenewalDate] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function submit(e) {
    e.preventDefault();
    if (!name.trim() || !industry.trim()) {
      setErr("Name and industry are required.");
      return;
    }
    setBusy(true);
    setErr(null);
    try {
      await api.createAccount({
        name: name.trim(),
        industry: industry.trim(),
        segment,
        arr: arr ? parseFloat(arr) : 0,
        sites: sites ? parseInt(sites, 10) : 1,
        renewal_date: renewalDate || null,
      });
      onCreated && onCreated();
    } catch (e2) {
      setErr(e2.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="add-account-form">
      <input
        placeholder="Account name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        autoFocus
      />
      <input
        placeholder="Industry (e.g. Manufacturing)"
        value={industry}
        onChange={(e) => setIndustry(e.target.value)}
      />
      <select value={segment} onChange={(e) => setSegment(e.target.value)}>
        {SEGMENTS.map((s) => <option key={s} value={s}>{s}</option>)}
      </select>
      <div style={{ display: "flex", gap: 6 }}>
        <input
          placeholder="ARR ($)"
          type="number"
          value={arr}
          onChange={(e) => setArr(e.target.value)}
          style={{ flex: 1 }}
        />
        <input
          placeholder="Sites"
          type="number"
          min="1"
          value={sites}
          onChange={(e) => setSites(e.target.value)}
          style={{ width: 64 }}
        />
      </div>
      <input
        placeholder="Renewal date (YYYY-MM-DD)"
        value={renewalDate}
        onChange={(e) => setRenewalDate(e.target.value)}
      />
      {err && <div className="form-error">{err}</div>}
      <div style={{ display: "flex", gap: 6, marginTop: 4 }}>
        <button type="submit" className="btn-approve" disabled={busy} style={{ flex: 1, fontSize: 12 }}>
          {busy ? "Adding..." : "Add account"}
        </button>
        <button type="button" className="btn-ghost" onClick={onCancel} style={{ fontSize: 12 }}>
          Cancel
        </button>
      </div>
    </form>
  );
}
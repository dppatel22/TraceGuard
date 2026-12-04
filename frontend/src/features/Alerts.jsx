import React, { useEffect, useState } from "react";
import { Feedback, Field } from "../components/Workspace";

const outcomes = { explained: "Explained", needs_follow_up: "Needs follow-up", inconclusive: "Inconclusive" };

export function Alerts({ role, call }) {
  const [alerts, setAlerts] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  useEffect(() => {
    let active = true;
    call("/api/anomaly-alerts").then(
      (rows) => { if (active) setAlerts(rows); },
      (failure) => { if (active) setError(failure.message); }
    );
    return () => { active = false; };
  }, [call]);

  async function review(event, id) {
    event.preventDefault();
    setError("");
    setStatus("");
    try {
      const saved = await call(`/api/anomaly-alerts/${id}/reviews`, {
        method: "POST", body: Object.fromEntries(new FormData(event.currentTarget)),
      });
      setAlerts((rows) => rows.map((row) => row.id === id ? { ...row, ...saved } : row));
      setStatus("Investigation outcome saved.");
    } catch (failure) { setError(failure.message); }
  }

  return <div className="stack">
    <p>Unusual behavior flagged for review.</p>
    <Feedback error={error} status={status} />
    {!alerts && !error && <p role="status">Loading alerts…</p>}
    {alerts?.length === 0 && <p>No unusual behavior alerts have been recorded.</p>}
    {alerts?.map((alert) => <details key={alert.id} className="case-record">
      <summary>Unusual movement · {alert.lot} · {outcomes[alert.review_outcome] || "Awaiting review"}</summary>
      <p>{alert.source} → {alert.destination}</p>
      <p>Event {alert.event_id} · {new Date(alert.occurred_at).toLocaleString()}</p>
      <p>Model {alert.model_version} · score {alert.score.toFixed(4)}</p>
      <dl className="finding-fields">{Object.entries(alert.features).map(([key, value]) =>
        <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{Number(value.toFixed(3))}</dd></div>)}</dl>
      {alert.review_reason && <p>Investigation note {alert.review_reason}</p>}
      {role !== "auditor" && <form className="account-form" onSubmit={(event) => review(event, alert.id)}>
        <Field label="Investigation outcome"><select name="outcome" defaultValue={alert.review_outcome || "inconclusive"}>
          {Object.entries(outcomes).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select></Field>
        <Field label="Investigation reason"><input name="reason" required maxLength={1000} defaultValue={alert.review_reason || ""} /></Field>
        <button>Save outcome</button>
      </form>}
    </details>)}
  </div>;
}

import React, { useEffect, useState } from "react";
import { Feedback } from "../components/Workspace";

const names = { satisfied: "Satisfied", not_satisfied: "Not satisfied",
  not_evaluated: "Not evaluated", not_applicable: "Not applicable" };

function Evidence({ rows }) {
  if (!rows.length) return <p>No evidence records linked.</p>;
  return <ul>{rows.map((row) => <li key={row.id}>
    {row.name || row.lot || row.event_type || "Custody movement"} · {row.passes ? "Meets check" : "Needs review"}
    <small className="detail-line">{row.id}</small>
  </li>)}</ul>;
}

export function Readiness({ role, call }) {
  const [matrix, setMatrix] = useState(null);
  const [history, setHistory] = useState({});
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [pending, setPending] = useState("");

  useEffect(() => {
    let active = true;
    call("/api/readiness").then(
      (rows) => { if (active) setMatrix(rows); },
      (failure) => { if (active) setError(failure.message); }
    );
    return () => { active = false; };
  }, [call]);

  async function perform(row, action) {
    setPending(row.id);
    setError("");
    setStatus("");
    try {
      if (action === "assess") {
        const saved = await call(`/api/readiness/${row.id}/assessments`, { method: "POST" });
        setMatrix((rows) => rows.map((entry) => entry.id === row.id ? {
          ...entry, status: saved.status, evidence: saved.evidence, assessed_at: saved.assessed_at,
        } : entry));
        setHistory((current) => ({ ...current, [row.id]: undefined }));
        setStatus(`${row.title} · ${names[saved.status]}`);
      } else {
        const rows = await call(`/api/readiness/${row.id}/history`);
        setHistory((current) => ({ ...current, [row.id]: rows }));
      }
    } catch (failure) { setError(failure.message); }
    finally { setPending(""); }
  }

  return <div className="stack">
    <p>Illustrative readiness checks · phase mapping unverified</p>
    <Feedback error={error} status={status} />
    {!matrix && !error && <p role="status">Loading readiness checks…</p>}
    {matrix && <div className="table-region" role="region" tabIndex={0} aria-label="Compliance-readiness matrix">
      <table><thead><tr><th scope="col">Requirement</th><th scope="col">Phase</th><th scope="col">Status</th><th scope="col">Evidence and action</th></tr></thead>
      <tbody>{matrix.map((row) => <tr key={row.id}>
        <th scope="row">{row.title}<small className="detail-line">{row.criterion}</small></th>
        <td>{row.phase || "unverified"}</td>
        <td>{names[row.status]}{row.assessed_at && <small className="detail-line">{new Date(row.assessed_at).toLocaleString()}</small>}</td>
        <td className="stack">
          <details><summary>Source and linked evidence</summary>
            <p>{row.source} · Catalogue revision {row.revision}</p>
            {row.source_passage && <blockquote>{row.source_passage}</blockquote>}
            {row.source_version && <p>Source version {row.source_version}</p>}
            {row.effective_date && <p>Effective date {row.effective_date}</p>}
            <Evidence rows={row.evidence} />
            {row.status === "not_satisfied" && <p>{row.remediation}</p>}
          </details>
          <div className="stock-nav">
            {role !== "auditor" && <button disabled={Boolean(pending)} onClick={() => perform(row, "assess")}>Assess {row.title}</button>}
            <button className="secondary" disabled={Boolean(pending)} onClick={() => perform(row, "history")}>History</button>
          </div>
          {history[row.id] && <div aria-label="Assessment history">
            {!history[row.id].length && <p>No prior assessments.</p>}
            {history[row.id].map((entry) => <details key={entry.id}>
              <summary>{names[entry.status]} · Revision {entry.revision} · {new Date(entry.assessed_at).toLocaleString()}</summary>
              <p>{entry.source} · {entry.phase || "unverified"}</p>
              <Evidence rows={entry.evidence} />
            </details>)}
          </div>}
        </td>
      </tr>)}</tbody></table>
    </div>}
  </div>;
}

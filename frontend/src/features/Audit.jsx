import React, { useEffect, useState } from "react";
import { Feedback } from "../components/Workspace";

export function Audit({ call }) {
  const [entries, setEntries] = useState(null);
  const [error, setError] = useState("");
  const [more, setMore] = useState(false);

  useEffect(() => {
    let active = true;
    call("/api/audit").then((rows) => {
      if (active) { setEntries(rows); setMore(rows.length === 100); }
    }).catch((failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [call]);

  async function loadMore() {
    setError("");
    setMore(false);
    try {
      const rows = await call(`/api/audit?before=${entries.at(-1).id}`);
      setEntries((current) => [...current, ...rows]);
      setMore(rows.length === 100);
    } catch (failure) {
      setError(failure.message);
      setMore(true);
    }
  }

  return <div className="stack">
    <Feedback error={error} />
    {!entries && !error && <p role="status">Loading audit history…</p>}
    {entries?.length === 0 && <p>No audit activity recorded.</p>}
    {entries?.length > 0 && <div className="table-region" role="region" aria-label="Security and custody audit history" tabIndex={0}>
      <table>
        <thead><tr><th scope="col">Time</th><th scope="col">Actor</th><th scope="col">Action</th><th scope="col">Record</th></tr></thead>
        <tbody>{entries.map((entry) => <tr key={entry.id}>
          <td><time dateTime={entry.occurred_at}>{new Date(entry.occurred_at).toLocaleString()}</time></td>
          <td>{entry.actor}</td>
          <th scope="row">{entry.action}</th>
          <td><code>{entry.record_ref}</code>
            {!!Object.keys(entry.details).length && <details>
              <summary>Audit evidence</summary>
              <dl className="finding-fields">{Object.entries(entry.details).map(([key, value]) =>
                <div key={key}><dt>{key.replaceAll("_", " ")}</dt>
                  <dd>{value && typeof value === "object" && "after" in value
                    ? `${String(value.before ?? "Unset")} → ${String(value.after ?? "Unset")}`
                    : String(value ?? "Unset")}</dd></div>)}</dl>
            </details>}
          </td>
        </tr>)}</tbody>
      </table>
    </div>}
    {more && <div><button className="secondary" onClick={loadMore}>Older entries</button></div>}
  </div>;
}

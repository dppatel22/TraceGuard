import React, { useEffect, useState } from "react";
import { Feedback } from "../components/Workspace";

export function Findings({ call }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    call("/api/rule-findings")
      .then((rows) => { if (active) setItems(rows); })
      .catch((failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [call]);

  if (error) return <Feedback error={error} />;
  if (!items) return <p role="status">Loading findings…</p>;
  if (!items.length) return <p>No deterministic rule findings have been recorded.</p>;
  return <div className="table-region" tabIndex={0} role="region" aria-label="Rule findings">
    <table>
      <thead><tr><th scope="col">Condition</th><th scope="col">Evidence</th><th scope="col">Reference</th></tr></thead>
      <tbody>{items.map((item) => {
        const { message, ...details } = item.evidence;
        return <tr key={item.id}>
          <th scope="row">{message}<small className="detail-line">{item.rule_code}</small></th>
          <td><dl className="finding-fields">{Object.entries(details).map(([key, value]) =>
            <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{String(value)}</dd></div>)}</dl></td>
          <td>{item.attempt_ref ? "Rejected attempt" : "Committed event"}
            <small className="detail-line">{item.attempt_ref || item.event_id}</small>
            <time dateTime={item.occurred_at}>{new Date(item.occurred_at).toLocaleString()}</time>
          </td>
        </tr>;
      })}</tbody>
    </table>
  </div>;
}

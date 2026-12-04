import React, { useEffect, useState } from "react";
import { Feedback, Field } from "../components/Workspace";
import { CustodyNetwork } from "../components/CustodyNetwork";

function Graph({ trace }) {
  const labels = new Map(trace.nodes.map((node) => [node.id, `${node.party} · ${node.name}`]));
  return <section className="stack" aria-label="Custody graph">
    <h2>Custody graph</h2>
    <p>Recorded source <strong>{labels.get(trace.batch.source_location_id)}</strong></p>
    {!trace.edges.length && <p>No custody legs recorded for this selection.</p>}
    <CustodyNetwork nodes={trace.nodes} edges={trace.edges} origin={trace.batch.source_location_id} direction={trace.direction} />
    <ul className="custody-graph">
      {trace.edges.map((edge) => <li key={edge.movement_id} data-status={edge.status}>
        <span>{labels.get(trace.direction === "forward" ? edge.source : edge.destination)}</span>
        <span aria-label={trace.direction === "forward" ? "to" : "from"}>{trace.direction === "forward" ? "→" : "←"}</span>
        <span>{labels.get(trace.direction === "forward" ? edge.destination : edge.source)}</span>
        <small>{edge.pack_quantity} {edge.pack_quantity === 1 ? "pack" : "packs"} · {edge.status}</small>
      </li>)}
    </ul>
    <h2>Recorded events</h2>
    <div className="table-region" role="region" aria-label="Trace event list" tabIndex={0}><table>
      <thead><tr><th>Event</th><th>Occurred</th><th>Reference</th></tr></thead>
      <tbody>{trace.events.map((row) => <tr key={row.id}>
        <th scope="row">{row.event_type}{row.reversed && " · reversed"}</th>
        <td>{new Date(row.occurred_at).toLocaleString()}</td>
        <td>{row.id}{row.reverses_event_id && <small className="detail-line">Reverses {row.reverses_event_id}</small>}</td>
      </tr>)}</tbody>
    </table></div>
  </section>;
}

export function Trace({ role, call }) {
  const officer = role === "quality" || role === "compliance";
  const [batches, setBatches] = useState([]);
  const [result, setResult] = useState(null);
  const [selected, setSelected] = useState("");
  const [direction, setDirection] = useState("forward");
  const [serials, setSerials] = useState([]);
  const [cases, setCases] = useState([]);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([call("/api/trace/batches"), officer ? call("/api/cases") : []])
      .then(([rows, cases]) => { if (active) { setBatches(rows); setCases(cases); } })
      .catch((failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [call, officer]);

  async function run(operation) {
    setError("");
    setStatus("");
    try { await operation(); } catch (failure) { setError(failure.message); }
  }

  function query(event) {
    event.preventDefault();
    run(async () => {
      const params = new URLSearchParams({ direction });
      serials.forEach((id) => params.append("serial_ids", id));
      setResult(await call(`/api/trace/batches/${selected}?${params}`));
    });
  }

  function openCase(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    run(async () => {
      const saved = await call("/api/cases", { method: "POST", body: {
        ...body, batch_id: result.batch.id, serial_ids: result.selected_serial_ids, direction: result.direction,
      } });
      setCases(await call("/api/cases"));
      setStatus(`Case opened · ${saved.id}`);
    });
  }

  return <div className="stack">
    <Feedback error={error} status={status} />
    <form className="account-form" onSubmit={query}>
      <Field label="Trace batch"><select required value={selected} onChange={(event) => {
        setSelected(event.target.value); setSerials([]); setResult(null);
      }}><option value="" disabled>Select a batch</option>
        {batches.map((batch) => <option key={batch.id} value={batch.id}>{batch.product} · {batch.lot}</option>)}
      </select></Field>
      <Field label="Trace direction"><select value={direction} onChange={(event) => setDirection(event.target.value)}>
        <option value="forward">Forward to recipients</option><option value="backward">Backward to source</option>
      </select></Field>
      {result?.available_serials.length > 0 && <Field label="Filter by pack serial">
        <select multiple value={serials} onChange={(event) => setSerials([...event.target.selectedOptions].map((option) => option.value))}>
          {result.available_serials.map((serial) => <option key={serial.id} value={serial.id}>{serial.serial}</option>)}
        </select>
      </Field>}
      <button>Run trace</button>
    </form>
    {result && <>
      <Graph trace={result} />
      {officer && <form className="account-form" onSubmit={openCase}>
        <Field label="Case type"><select name="case_type"><option value="recall">Internal recall</option><option value="quarantine">Quarantine</option></select></Field>
        <Field label="Case reason"><input name="reason" maxLength={1000} required /></Field>
        <button>Open case for this trace</button>
      </form>}
    </>}
    {officer && <section className="stack" aria-label="Internal cases">
      <h2>Internal cases</h2>
      {!cases.length && <p>No cases recorded.</p>}
      {cases.map((item) => <details key={item.id} className="case-record">
        <summary>{item.case_type} · {item.status} · {item.trace_evidence.batch.lot}</summary>
        <p>{item.reason}</p><small className="detail-line">{item.id}</small>
        <p>{item.serial_ids.length ? `${item.serial_ids.length} selected pack serials` : "Whole batch"}</p>
        <Graph trace={item.trace_evidence} />
        {item.status === "closed" ? <p>Closure note {item.closure_note}</p> :
          <form className="account-form" onSubmit={(event) => {
            event.preventDefault();
            const body = Object.fromEntries(new FormData(event.currentTarget));
            run(async () => {
              await call(`/api/cases/${item.id}/close`, { method: "POST", body });
              setCases(await call("/api/cases"));
              setStatus(`Case closed · ${item.id}`);
            });
          }}>
            <Field label="Closure note"><input name="closure_note" required maxLength={1000} /></Field><button>Close case</button>
          </form>}
      </details>)}
    </section>}
  </div>;
}

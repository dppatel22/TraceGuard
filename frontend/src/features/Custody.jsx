import React, { useEffect, useRef, useState } from "react";
import { Feedback, Field } from "../components/Workspace";

export function Custody({ batch, locations, role, call }) {
  const base = `/api/batches/${batch.id}`;
  const [events, setEvents] = useState([]);
  const [serials, setSerials] = useState([]);
  const [kind, setKind] = useState("dispatch");
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [pending, setPending] = useState(false);
  const retry = useRef(null);
  const canRecord = role === "warehouse";
  const reversed = new Set(events.map((event) => event.reverses_event_id).filter(Boolean));
  const effective = events.filter((event) => event.event_type !== "reversal" && !reversed.has(event.id));
  const received = new Set(effective.filter((event) => event.event_type === "receipt").map((event) => event.dispatch_id));
  const locationName = (id) => locations.find((location) => location.id === id)?.name || id;

  useEffect(() => {
    let active = true;
    Promise.all([call(`${base}/custody`), batch.mode === "serialized" ? call(`${base}/serials`) : []])
      .then(([rows, packs]) => { if (active) { setEvents(rows); setSerials(packs); } })
      .catch((failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [base, batch.mode, call]);

  async function submit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const body = { occurred_at: new Date(fields.get("occurred_at")).toISOString() };
    if (kind === "reversal") {
      body.event_id = fields.get("event_id");
      body.reason = fields.get("reason");
    } else {
      body.pack_quantity = Number(fields.get("pack_quantity"));
      body.serials = fields.getAll("serials");
      if (kind === "receipt") body.dispatch_id = fields.get("dispatch_id");
      else {
        body.from_location_id = fields.get("from_location_id");
        body.to_location_id = fields.get("to_location_id");
      }
    }
    const key = JSON.stringify([kind, body]);
    if (retry.current?.key !== key) retry.current = { key, id: crypto.randomUUID() };
    body.request_id = retry.current.id;
    setPending(true);
    setStatus("");
    setError("");
    try {
      const resource = { dispatch: "dispatches", receipt: "receipts", reversal: "reversals" }[kind];
      const saved = await call(`${base}/${resource}`, { method: "POST", body });
      setStatus(`Recorded ${kind} · ${saved.id}`);
      setEvents(await call(`${base}/custody`));
      retry.current = null;
      form.reset();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setPending(false);
    }
  }

  function locationSelect(name) {
    return <select name={name} required defaultValue="">
      <option value="" disabled>Select a location</option>
      {locations.map((location) => <option value={location.id} key={location.id}>{location.name}</option>)}
    </select>;
  }

  return <section className="stack" aria-label={`Custody for lot ${batch.lot}`}>
    <h2>Custody · {batch.lot}</h2>
    <Feedback error={error} status={status} />
    {canRecord && <form className="account-form" onSubmit={submit}>
      <Field label="Custody action"><select value={kind} onChange={(event) => setKind(event.target.value)}>
        <option value="dispatch">Dispatch</option><option value="receipt">Receipt</option><option value="reversal">Reversal</option>
      </select></Field>
      <Field label="Event time (device local time)"><input type="datetime-local" name="occurred_at" required /></Field>
      {kind === "dispatch" && <>
        <Field label="From location">{locationSelect("from_location_id")}</Field>
        <Field label="To location">{locationSelect("to_location_id")}</Field>
      </>}
      {kind === "receipt" && <Field label="Dispatch reference"><select name="dispatch_id" required defaultValue="">
        <option value="" disabled>Select an open dispatch</option>
        {effective.filter((item) => item.event_type === "dispatch" && !received.has(item.movement_id)).map((item) =>
          <option key={item.id} value={item.movement_id}>{locationName(item.from_location_id)} → {locationName(item.to_location_id)} · {item.pack_quantity} packs · {item.movement_id}</option>)}
      </select></Field>}
      {kind !== "reversal" && <>
        <Field label="Movement packs"><input type="number" name="pack_quantity" min="1" step="1" required /></Field>
        {batch.mode === "serialized" && <Field label="Movement pack serials"><select name="serials" multiple required>
          {serials.map((serial) => <option key={serial.id} value={serial.id}>{serial.serial}</option>)}
        </select></Field>}
      </>}
      {kind === "reversal" && <>
        <Field label="Event to reverse"><select name="event_id" required defaultValue="">
          <option value="" disabled>Select an effective event</option>
          {effective.map((item) => <option key={item.id} value={item.id}>{item.event_type} · {item.id}</option>)}
        </select></Field>
        <Field label="Reversal reason"><input name="reason" maxLength={500} required /></Field>
      </>}
      <button disabled={pending}>Record {kind}</button>
    </form>}
    <div className="table-region" tabIndex={0} role="region" aria-label="Custody history"><table>
      <thead><tr><th>Event</th><th>Route</th><th>Packs</th><th>Occurred</th><th>Recorded</th><th>Reference</th></tr></thead>
      <tbody>{events.map((item) => <tr key={item.id}>
        <th scope="row">{item.event_type}{reversed.has(item.id) && " · reversed"}</th>
        <td>{locationName(item.from_location_id)} → {locationName(item.to_location_id)}</td>
        <td>{item.pack_quantity}</td><td>{new Date(item.occurred_at).toLocaleString()}</td>
        <td>{new Date(item.recorded_at).toLocaleString()}</td>
        <td>{item.id}{item.reason && <small> · Reverses {item.reverses_event_id} · {item.reason}</small>}</td>
      </tr>)}</tbody>
    </table></div>
  </section>;
}

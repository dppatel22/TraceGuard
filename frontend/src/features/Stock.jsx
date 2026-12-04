import React, { useEffect, useRef, useState } from "react";
import { gs1_128, gs1datamatrix } from "@bwip-js/browser";
import { Feedback, Field } from "../components/Workspace";
import { Custody } from "./Custody";
import { Findings } from "./Findings";
import { Trace } from "./Trace";
import { Alerts } from "./Alerts";
import { Readiness } from "./Readiness";
import { Audit } from "./Audit";

const products = { title: "Products", fields: { name: "Product name", gtin: "Test GTIN-14", pack_unit: "Saleable pack unit" } };
const parties = { title: "Trading parties", fields: { name: "Party name", party_type: "Party type" } };
const locations = { title: "Locations", fields: { name: "Location name", gln: "Test GLN", party_id: "Trading party" } };
const master = { products, parties, locations };

function Label({ label }) {
  const canvas = useRef(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const encoder = label.content.startsWith("(00)") ? gs1_128 : gs1datamatrix;
    try {
      encoder(canvas.current, { text: label.content, scale: 3, padding: 8 });
      setError("");
    } catch {
      setError("The barcode could not be rendered.");
    }
  }, [label]);
  return <figure className="stock-label">
    <canvas ref={canvas} aria-label="Test GS1 barcode" hidden={Boolean(error)} />
    <figcaption>Test identifier <code>{label.content}</code></figcaption>
    <Feedback error={error} />
  </figure>;
}

function Choices({ id, name, rows, defaultValue, text }) {
  return <select id={id} name={name} defaultValue={defaultValue || ""} required>
    <option value="" disabled>Select an option</option>
    {rows.map((row) => <option key={row.id} value={row.id}>{text(row)}</option>)}
  </select>;
}

function MasterForm({ section, record, data, save }) {
  return <form className="account-form" onSubmit={(event) => {
    event.preventDefault();
    save(Object.fromEntries(new FormData(event.currentTarget)));
  }}>
    {Object.entries(master[section].fields).map(([field, label]) => (
      <Field key={field} label={label}>
        {field === "party_type" ?
          <Choices name={field} defaultValue={record?.[field]} text={(row) => row.id}
            rows={["manufacturer", "distributor", "pharmacy"].map((id) => ({ id }))} /> :
          field === "party_id" ?
            <Choices name={field} rows={data.parties || []} defaultValue={record?.[field]} text={(row) => row.name} /> :
            <input name={field} defaultValue={record?.[field]} maxLength={120} required />}
      </Field>
    ))}
    <button>{record ? "Update" : "Create"} {section === "parties" ? "party" : section.slice(0, -1)}</button>
  </form>;
}

export function Stock({ role, call }) {
  const pages = role === "warehouse" ? ["batches", "labels", "trace"] : [...Object.keys(master), "batches", "findings", "alerts", "readiness", "trace", "audit"];
  const titles = { batches: "Batches", labels: "Test labels", findings: "Rule findings", trace: "Custody trace", alerts: "Anomaly alerts", readiness: "Compliance readiness", audit: "Audit history" };
  const [section, setSection] = useState(pages[0]);
  const [data, setData] = useState({});
  const [batch, setBatch] = useState(null);
  const [custody, setCustody] = useState(null);
  const [editing, setEditing] = useState(null);
  const [serials, setSerials] = useState([]);
  const [label, setLabel] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  useEffect(() => {
    let active = true;
    const keys = role === "warehouse" ? ["batches", "stock/options"] : [...Object.keys(master), "batches"];
    Promise.all(keys.map(async (key) => [key, await call(`/api/${key}`)]))
      .then((entries) => { if (active) setData(Object.fromEntries(entries)); })
      .catch((failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [role, call]);

  async function run(operation) {
    setError("");
    setStatus("");
    try { await operation(); }
    catch (failure) { setError(failure.message); }
  }

  function showPage(page) {
    setSection(page);
    setEditing(null);
    setBatch(null);
    setCustody(null);
    setSerials([]);
    setLabel(null);
    setError("");
    setStatus("");
  }

  const options = data["stock/options"] || {};
  return <section className="content stack">
    <nav className="stock-nav" aria-label="Stock records">
      {pages.map((page) => <button key={page} className={section === page ? "" : "secondary"}
        aria-current={section === page ? "page" : undefined} onClick={() => showPage(page)}>
        {master[page]?.title || titles[page]}
      </button>)}
    </nav>
    <h1>{master[section]?.title || titles[section]}</h1>
    <Feedback error={error} status={status} />
    {master[section] && <>
      {role === "quality" && <MasterForm key={editing?.id || section} section={section} record={editing} data={data}
        save={(body) => run(async () => {
          const path = `/api/${section}`;
          await call(editing ? `${path}/${editing.id}` : path, { method: editing ? "PUT" : "POST", body });
          const rows = await call(path);
          setData((old) => ({ ...old, [section]: rows }));
          setEditing(null);
          setStatus("Master record saved.");
        })} />}
      <div className="table-region" tabIndex={0} role="region" aria-label={master[section].title}><table>
        <thead><tr>{Object.values(master[section].fields).map((heading) => <th key={heading} scope="col">{heading}</th>)}
          {role === "quality" && <th scope="col">Action</th>}</tr></thead>
        <tbody>{(data[section] || []).map((row) => <tr key={row.id}>
          {Object.keys(master[section].fields).map((field) => <td key={field}>{field === "party_id"
            ? data.parties?.find((party) => party.id === row[field])?.name : row[field]}</td>)}
          {role === "quality" && <td><button className="secondary" onClick={() => setEditing(row)}>Edit {row.name}</button></td>}
        </tr>)}</tbody>
      </table></div>
    </>}
    {section === "batches" && <>
      {role === "warehouse" && <form className="account-form" onSubmit={(event) => {
        event.preventDefault();
        const body = Object.fromEntries(new FormData(event.currentTarget));
        body.recorded_pack_quantity = Number(body.recorded_pack_quantity);
        run(async () => {
          const result = await call("/api/batches", { method: "POST", body });
          setData((old) => ({ ...old, batches: [...(old.batches || []), result] }));
          setStatus("Batch created.");
        });
      }}>
        <Field label="Product"><Choices name="product_id" rows={options.products || []} text={(row) => `${row.name} · ${row.gtin}`} /></Field>
        <Field label="Opening stock location"><Choices name="source_location_id" rows={options.locations || []} text={(row) => `${row.party} · ${row.name}`} /></Field>
        <Field label="Lot"><input name="lot" required maxLength={20} /></Field>
        <Field label="Expiry"><input type="date" name="expiry_date" required /></Field>
        <Field label="Saleable packs"><input type="number" min="1" step="1" name="recorded_pack_quantity" required /></Field>
        <Field label="Movement mode"><select name="mode"><option value="serialized">Serialized</option><option value="batch_only">Batch-only</option></select></Field>
        <button>Create batch</button>
      </form>}
      <div className="table-region" tabIndex={0} role="region" aria-label="Batches"><table>
        <thead><tr><th>Lot</th><th>Expiry</th><th>Packs</th><th>Mode</th><th>Pack serials</th><th>Custody</th></tr></thead>
        <tbody>{(data.batches || []).map((row) => <tr key={row.id}><th scope="row">{row.lot}</th><td>{row.expiry_date}</td>
          <td>{row.recorded_pack_quantity}</td><td>{row.mode === "serialized" ? "Serialized" : "Batch-only"}</td>
          <td>{row.mode === "serialized" && <button className="secondary" onClick={() => run(async () => {
            const records = await call(`/api/batches/${row.id}/serials`);
            setBatch(row); setSerials(records); setLabel(null);
          })}>Open serials</button>}</td><td><button className="secondary" onClick={() => setCustody(row)}>Open custody</button></td></tr>)}</tbody>
      </table></div>
      {custody && <Custody key={custody.id} batch={custody} locations={options.locations || data.locations || []} role={role} call={call} />}
      {batch && <>
        <h2>Pack serials · {batch.lot}</h2>
        <ul>{serials.map((row) => <li key={row.id}>{row.serial}</li>)}</ul>
        {role === "warehouse" && <form className="account-form" onSubmit={(event) => {
          event.preventDefault();
          const form = event.currentTarget;
          const body = Object.fromEntries(new FormData(form));
          run(async () => {
            const result = await call(`/api/batches/${batch.id}/serials`, { method: "POST", body });
            setSerials((old) => [...old, result]); setLabel(result); form.reset();
          });
        }}><Field label="Pack serial"><input name="serial" maxLength={20} required /></Field><button>Create pack label</button></form>}
      </>}
    </>}
    {section === "trace" && <Trace role={role} call={call} />}
    {section === "audit" && <Audit call={call} />}
    {section === "readiness" && <Readiness role={role} call={call} />}
    {section === "alerts" && <Alerts role={role} call={call} />}
    {section === "findings" && <Findings call={call} />}
    {section === "labels" && <>
      <div><button onClick={() => run(async () => setLabel(await call("/api/labels/sscc", { method: "POST" })))}>Generate test SSCC</button></div>
      <form className="account-form" onSubmit={(event) => {
        event.preventDefault();
        const body = Object.fromEntries(new FormData(event.currentTarget));
        run(async () => {
          const result = await call("/api/labels/scan", { method: "POST", body });
          setStatus(result.serial ? `Found test pack ${result.serial}.` : "Found test logistics label.");
        });
      }}><Field label="Scan or paste a test label"><input name="value" autoComplete="off" required maxLength={128} /></Field><button>Validate scan</button></form>
    </>}
    {label && <Label label={label} />}
  </section>;
}

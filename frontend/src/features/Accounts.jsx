import React, { useEffect, useState } from "react";
import { Feedback, Field, roleLabels } from "../components/Workspace";

const options = Object.entries(roleLabels).map(([value, label]) => <option key={value} value={value}>{label}</option>);

export function Accounts({ user, call }) {
  const [accounts, setAccounts] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [pending, setPending] = useState(false);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    let current = true;
    call("/api/users").then(
      (rows) => { if (current) setAccounts(rows); },
      (failure) => { if (current) setError(failure.message); },
    );
    return () => { current = false; };
  }, [call]);

  async function save(path, method, body) {
    setPending(true);
    setError("");
    setStatus("");
    try {
      const saved = await call(path, { method, body });
      setAccounts((previous) => {
        const rows = previous || [];
        return [...rows.filter((account) => account.id !== saved.id), saved]
          .sort((left, right) => left.username.localeCompare(right.username));
      });
      if (method === "POST") setCreating(false);
      setStatus(`Saved ${saved.username}.`);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="content stack" aria-labelledby="accounts-heading">
      <div className="section-header">
        <h1 id="accounts-heading">User accounts</h1>
        <button className={creating ? "secondary" : ""} aria-expanded={creating}
          aria-controls="account-create" onClick={() => setCreating((open) => !open)}>
          {creating ? "Cancel" : "Create account"}
        </button>
      </div>
      <Feedback error={error} status={status} />
      {creating && <form id="account-create" className="account-form" onSubmit={(event) => {
        event.preventDefault();
        save("/api/users", "POST", Object.fromEntries(new FormData(event.currentTarget)));
      }}>
        <Field label="Username"><input name="username" required maxLength={100} /></Field>
        <Field label="Password"><input name="password" type="password" autoComplete="new-password" required minLength={12} maxLength={128} /></Field>
        <Field label="Role"><select name="role" defaultValue="warehouse">{options}</select></Field>
        <button disabled={pending}>Save account</button>
      </form>}
      {accounts ? <div className="table-region" role="region" aria-label="Organization user accounts" tabIndex={0}>
        <table>
          <thead><tr><th scope="col">Username</th><th scope="col">Role</th><th scope="col">Status</th><th scope="col">Action</th></tr></thead>
          <tbody>{accounts.map((account) => {
            const own = account.id === user.id;
            const endpoint = `/api/users/${account.id}`;
            return <tr key={account.id}>
              <th scope="row">{account.username}{own && <small> (you)</small>}</th>
              <td>{own ? roleLabels[account.role] : <select aria-label={`Role for ${account.username}`}
                disabled={pending} value={account.role}
                onChange={(event) => save(endpoint, "PATCH", { role: event.target.value })}>{options}</select>}</td>
              <td><span className="account-status" data-active={account.active}>{account.active ? "Active" : "Inactive"}</span></td>
              <td>{!own && <button className="secondary" disabled={pending}
                aria-label={`${account.active ? "Deactivate" : "Activate"} ${account.username}`}
                onClick={() => save(endpoint, "PATCH", { active: !account.active })}>
                {account.active ? "Deactivate" : "Activate"}</button>}</td>
            </tr>;
          })}</tbody>
        </table>
      </div> : !error && <p role="status">Loading accounts…</p>}
    </section>
  );
}

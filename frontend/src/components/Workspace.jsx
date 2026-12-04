import React, { cloneElement, useId } from "react";

export const roleLabels = {
  admin: "Organization Admin",
  warehouse: "Warehouse Officer",
  quality: "Quality Officer",
  compliance: "Compliance Officer",
  auditor: "Auditor",
};

export function Workspace({ user, onSignOut, children }) {
  return (
    <div className="workspace">
      <header className="masthead">
        <span className="wordmark"><span className="pack-mark" aria-hidden="true" />TraceGuard</span>
        {user && <div className="identity">
          <span>{user.username} <small>{roleLabels[user.role]}</small></span>
          <button className="secondary" onClick={onSignOut}>Sign out</button>
        </div>}
      </header>
      <main>{children}</main>
    </div>
  );
}

export function Feedback({ error, status }) {
  return error ? <p className="feedback error" role="alert">{error}</p> :
    status ? <p className="feedback" role="status">{status}</p> : null;
}

export function Field({ label, children }) {
  const id = useId();
  return <div className="field"><label htmlFor={id}>{label}</label>{cloneElement(children, { id })}</div>;
}

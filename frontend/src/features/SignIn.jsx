import React, { useState } from "react";
import { Feedback, Field } from "../components/Workspace";

export function SignIn({ onSignIn, notice }) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    const credentials = Object.fromEntries(new FormData(event.currentTarget));
    setPending(true);
    setError("");
    try {
      await onSignIn(credentials);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="entry" aria-labelledby="sign-in-heading">
      <div className="entry-context">
        <span>Pharmaceutical traceability</span>
        <p>Keep a record of every handoff.</p>
        <div className="custody-stamp" aria-hidden="true">
          <i /><i /><i /><span /><i />
        </div>
      </div>
      <form className="entry-form stack" onSubmit={submit}>
        <h1 id="sign-in-heading">Sign in</h1>
        <Field label="Username"><input name="username" autoComplete="username" maxLength={100} required /></Field>
        <Field label="Password"><input name="password" type="password" autoComplete="current-password" maxLength={128} required /></Field>
        <Feedback error={error} status={notice} />
        <button disabled={pending}>{pending ? "Signing in…" : "Sign in"}</button>
      </form>
    </section>
  );
}

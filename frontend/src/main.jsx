import React, { useCallback, useState } from "react";
import { createRoot } from "react-dom/client";
import { request } from "./api/client";
import { Workspace } from "./components/Workspace";
import { Accounts } from "./features/Accounts";
import { SignIn } from "./features/SignIn";
import { Stock } from "./features/Stock";
import { Trace } from "./features/Trace";
import "./styles/system.css";

function App() {
  const [session, setSession] = useState(null);
  const [notice, setNotice] = useState("");
  const [adminView, setAdminView] = useState("accounts");
  const token = session?.token;

  const call = useCallback(async (path, options) => {
    try {
      return await request(path, { ...options, token });
    } catch (failure) {
      if (failure.status === 401) {
        setSession(null);
        setNotice("Your session ended. Sign in again.");
      }
      throw failure;
    }
  }, [token]);

  async function signIn(credentials) {
    const { token: nextToken } = await request("/api/auth/login", { method: "POST", body: credentials });
    const user = await request("/api/auth/me", { token: nextToken });
    setAdminView("accounts");
    setSession({ token: nextToken, user });
    setNotice("");
  }

  async function signOut() {
    try {
      await call("/api/auth/logout", { method: "POST" });
      setNotice("Signed out.");
    } catch (failure) {
      setNotice(failure.status === 401 ? "Your session ended." : "The server could not confirm sign-out.");
    } finally {
      setSession(null);
    }
  }

  return <Workspace user={session?.user} onSignOut={signOut}>
    {!session ? <SignIn onSignIn={signIn} notice={notice} /> :
      session.user.role === "admin" ? <><nav className="content stock-nav" aria-label="Organization workspace">
          <button className={adminView === "accounts" ? "" : "secondary"} onClick={() => setAdminView("accounts")}>Accounts</button>
          <button className={adminView === "trace" ? "" : "secondary"} onClick={() => setAdminView("trace")}>Custody trace</button>
        </nav>{adminView === "accounts" ? <Accounts user={session.user} call={call} /> :
          <section className="content stack"><h1>Custody trace</h1><Trace role="admin" call={call} /></section>}</> :
        <Stock role={session.user.role} call={call} />}
  </Workspace>;
}

createRoot(document.getElementById("root")).render(<App />);

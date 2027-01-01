import { useState } from "react";
import type { SubmitEvent } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { isLoggedIn, login, register } from "../api";
import Icon from "../Icon";
import { useApiError } from "../useApiError";

export default function Login() {
  const navigate = useNavigate();
  const { state } = useLocation();
  const { error, setError, handle } = useApiError();
  const [busy, setBusy] = useState(false);

  if (isLoggedIn() && !busy) return <Navigate to="/consent" replace />;

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const button = event.nativeEvent.submitter as HTMLButtonElement | null;
    const action = button?.value === "register" ? register : login;
    setBusy(true);
    setError("");
    try {
      await action(String(form.get("email")), String(form.get("password")));
      navigate("/consent", { replace: true });
    } catch (reason) {
      setBusy(false);
      handle(reason);
    }
  }

  return (
    <main className="login">
      <span className="logo"><Icon name="scan" /></span>
      <span className="wordmark">CariesScan</span>
      {state?.accountDeleted && (
        <p role="status">Your account and all its data were deleted.</p>
      )}
      <form className="card" onSubmit={submit}>
        <h1>Check your teeth from a photo</h1>
        <p>Upload a photo of your teeth and see regions with visual signs of caries.</p>
        <label htmlFor="email">E-mail</label>
        <input id="email" name="email" type="email" autoComplete="email" required />
        <label htmlFor="password">Password</label>
        <input
          id="password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
        />
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" value="login" disabled={busy}>Log in</button>
        <button className="btn secondary" value="register" disabled={busy}>Create account</button>
      </form>
    </main>
  );
}

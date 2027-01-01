import { useState } from "react";
import type { SubmitEvent } from "react";
import { useNavigate } from "react-router-dom";
import { deleteAccount } from "../api";
import { DataTerms } from "../Terms";
import { useApiError } from "../useApiError";

export default function Account() {
  return (
    <>
      <h2 className="title">Account</h2>
      <section className="card narrow">
        <h3>Your personal data</h3>
        <DataTerms />
      </section>
      <DeleteAccount />
    </>
  );
}

function DeleteAccount() {
  const navigate = useNavigate();
  const { error, setError, handle } = useApiError();
  const [asking, setAsking] = useState(false);
  const [busy, setBusy] = useState(false);

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const password = String(new FormData(event.currentTarget).get("password"));
    setBusy(true);
    setError("");
    try {
      await deleteAccount(password);
      navigate("/login", { replace: true, state: { accountDeleted: true } });
    } catch (reason) {
      setBusy(false);
      handle(reason);
    }
  }

  if (!asking)
    return (
      <button className="btn danger" onClick={() => setAsking(true)}>Delete my account</button>
    );
  return (
    <form className="card confirm" aria-label="Confirm deletion of the account" onSubmit={submit}>
      <p>
        Your account, all photos and all results will be deleted. This cannot be undone.
      </p>
      <label htmlFor="password">Enter your password to confirm</label>
      <input
        id="password"
        name="password"
        type="password"
        autoComplete="current-password"
        autoFocus
        required
      />
      {error && <p className="error" role="alert">{error}</p>}
      <button className="btn danger" disabled={busy}>Delete forever</button>
      <button
        type="button"
        className="btn secondary"
        disabled={busy}
        onClick={() => {
          setError("");
          setAsking(false);
        }}
      >
        Cancel
      </button>
    </form>
  );
}

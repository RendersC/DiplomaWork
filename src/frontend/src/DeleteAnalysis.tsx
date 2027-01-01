import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { deleteAnalysis } from "./api";
import { useApiError } from "./useApiError";

export default function DeleteAnalysis({ id }: { id: string }) {
  const navigate = useNavigate();
  const { error, setError, handle } = useApiError();
  const [asking, setAsking] = useState(false);
  const [busy, setBusy] = useState(false);

  async function remove() {
    setBusy(true);
    setError("");
    try {
      await deleteAnalysis(id);
      navigate("/history", {
        replace: true,
        state: { toast: "The analysis and its photo were deleted." },
      });
    } catch (reason) {
      setBusy(false);
      handle(reason);
    }
  }

  if (!asking)
    return (
      <button className="btn danger" onClick={() => setAsking(true)}>Delete this analysis</button>
    );
  return (
    <div className="card confirm" role="group" aria-label="Confirm deletion">
      <p>The photo and the result will be deleted. This cannot be undone.</p>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="btn danger" disabled={busy} onClick={remove}>Delete forever</button>
      <button className="btn secondary" disabled={busy} autoFocus onClick={() => setAsking(false)}>
        Cancel
      </button>
    </div>
  );
}

import { useEffect, useState } from "react";
import type { SubmitEvent } from "react";
import { useNavigate } from "react-router-dom";
import { acceptConsent, getConsent } from "../api";
import { useApiError } from "../useApiError";

export default function Consent() {
  const navigate = useNavigate();
  const { error, handle } = useApiError();
  const [needed, setNeeded] = useState(false);

  useEffect(() => {
    getConsent()
      .then(({ accepted }) => {
        if (accepted) navigate("/upload", { replace: true });
        else setNeeded(true);
      })
      .catch(handle);
  }, [navigate, handle]);

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      await acceptConsent();
      navigate("/upload", { replace: true });
    } catch (reason) {
      handle(reason);
    }
  }

  if (!needed) return error ? <p className="error" role="alert">{error}</p> : null;
  return (
    <form className="card narrow" onSubmit={submit}>
      <h2>Before the first analysis</h2>
      <div className="notice">
        CariesScan is a screening tool, <b>not a diagnosis</b>. Only a dentist can diagnose caries.
      </div>
      <label className="checkbox">
        <input type="checkbox" required />
        <span>I understand that the result is not a medical diagnosis.</span>
      </label>
      <label className="checkbox">
        <input type="checkbox" required />
        <span>
          I agree that my photo is stored privately until the analysis is deleted. It is not used
          for training.
        </span>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="btn">Continue</button>
    </form>
  );
}

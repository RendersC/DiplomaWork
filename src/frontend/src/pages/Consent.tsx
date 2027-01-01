import { useEffect, useState } from "react";
import type { SubmitEvent } from "react";
import { useNavigate } from "react-router-dom";
import { acceptConsent, getConsent } from "../api";
import { AboutAi, DataTerms } from "../Terms";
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
      <h3>How the result is made</h3>
      <AboutAi />
      <h3>Your personal data</h3>
      <DataTerms />
      <label className="checkbox">
        <input type="checkbox" required />
        <span>I understand that the result is made by AI and is not a medical diagnosis.</span>
      </label>
      <label className="checkbox">
        <input type="checkbox" required />
        <span>
          I agree to the processing of my personal data, including photos of my teeth, as described
          above.
        </span>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="btn">Continue</button>
    </form>
  );
}

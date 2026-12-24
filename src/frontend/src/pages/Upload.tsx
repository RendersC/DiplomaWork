import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { uploadPhoto } from "../api";
import { useApiError } from "../useApiError";

export default function Upload() {
  const navigate = useNavigate();
  const { error, setError, handle } = useApiError();
  const [busy, setBusy] = useState(false);

  async function upload(input: HTMLInputElement) {
    const photo = input.files?.[0];
    if (!photo) return;
    setBusy(true);
    setError("");
    try {
      const { id } = await uploadPhoto(photo);
      navigate(`/analyses/${id}`);
    } catch (reason) {
      input.value = "";
      setBusy(false);
      handle(reason);
    }
  }

  return (
    <div className="card">
      <h2>New analysis</h2>
      <label className="drop">
        <input
          type="file"
          accept="image/jpeg,image/png"
          disabled={busy}
          onChange={(event) => upload(event.currentTarget)}
        />
        <b>{busy ? "Uploading…" : "Take or upload a photo"}</b>
        <small>JPEG or PNG, up to 10 MB</small>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="tips">
        <li>Use daylight or a bright lamp, no flash glare</li>
        <li>Open your mouth wide, teeth fill most of the photo</li>
        <li>Hold the phone still: blurry photos are rejected</li>
      </ul>
    </div>
  );
}

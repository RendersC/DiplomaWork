import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { uploadPhoto } from "../api";
import Icon from "../Icon";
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
    <div className="hero">
      <span className="logo"><Icon name="scan" /></span>
      <h2>New analysis</h2>
      <p>Upload a photo of your teeth and see regions with visual signs of caries.</p>
      <label className="drop">
        <input
          type="file"
          accept="image/jpeg,image/png"
          disabled={busy}
          onChange={(event) => upload(event.currentTarget)}
        />
        <Icon name="camera" />
        <b>{busy ? "Uploading…" : "Take or upload a photo"}</b>
        <small>JPEG or PNG, up to 10 MB</small>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <aside className="reminder">
        <b>This is not a diagnosis</b>
        <p>CariesScan shows visual signs on a photo. Only a dentist can confirm caries.</p>
      </aside>
      <p className="notice">
        <b>Photograph the chewing surfaces.</b> On photos of the teeth from the front or from the
        side, caries is often missed: no findings there does not mean that the teeth are healthy.
      </p>
      <ul className="tips">
        <li><Icon name="sun" /><b>Light</b>Use daylight or a bright lamp, no flash glare</li>
        <li><Icon name="smile" /><b>Upper and lower teeth</b>Open your mouth wide. Take one photo of the upper and one of the lower teeth, each filling most of the photo</li>
        <li><Icon name="phone" /><b>Focus</b>Hold the phone still: blurry photos are rejected</li>
      </ul>
    </div>
  );
}

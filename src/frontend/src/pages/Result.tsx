import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ApiError, getAnalysis } from "../api";
import type { Analysis } from "../api";
import DeleteAnalysis from "../DeleteAnalysis";
import { formatDate } from "../formatDate";
import PhotoWithBoxes from "../PhotoWithBoxes";
import { AboutAi } from "../Terms";
import { useApiError } from "../useApiError";

const POLL_MS = 1000;
const MAX_RETRIES = 3;
const SLOW_MS = 20_000;
const REJECTED: Record<string, [title: string, advice: string]> = {
  blurry: [
    "Photo is too blurry",
    "Hold the phone with both hands, tap on the teeth to focus and take the photo again.",
  ],
  low_resolution: [
    "Photo is too small",
    "Take a new photo with the phone camera instead of a screenshot or a cropped picture.",
  ],
  damaged: ["File cannot be opened", "The file is damaged. Take or choose another photo."],
};

export default function Result() {
  const { id } = useParams();
  return <AnalysisView key={id} id={id!} />;
}

function AnalysisView({ id }: { id: string }) {
  const { error, handle } = useApiError();
  const [analysis, setAnalysis] = useState<Analysis>();
  const [slow, setSlow] = useState(false);

  useEffect(() => {
    const timer = window.setTimeout(() => setSlow(true), SLOW_MS);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    let active = true;
    let timer: number | undefined;
    let failures = 0;
    async function poll() {
      try {
        const latest = await getAnalysis(id);
        if (!active) return;
        failures = 0;
        setAnalysis(latest);
        if (latest.status === "queued" || latest.status === "processing")
          timer = window.setTimeout(poll, POLL_MS);
      } catch (reason) {
        if (!active) return;
        const temporary =
          reason instanceof ApiError && (reason.status === 0 || reason.status >= 500);
        if (temporary && ++failures <= MAX_RETRIES) timer = window.setTimeout(poll, POLL_MS);
        else handle(reason);
      }
    }
    poll();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [id, handle]);

  if (error) return <Problem title="We could not load the result" text={error} />;
  if (!analysis || analysis.status === "queued" || analysis.status === "processing")
    return (
      <div className="card narrow centered" role="status">
        <h2>Analysing your photo</h2>
        <div className="spinner" />
        <p>
          {slow
            ? "This takes longer than usual. You can leave this page: the result will be in History."
            : "Looking for signs of caries. This usually takes a few seconds."}
        </p>
      </div>
    );
  return (
    <>
      <Outcome analysis={analysis} />
      <DeleteAnalysis id={id} />
    </>
  );
}

function Outcome({ analysis }: { analysis: Analysis }) {
  if (analysis.status === "failed")
    return <Problem title="The analysis failed" text="This is our error. Please try again." />;
  if (analysis.status === "rejected") {
    const [title, advice] = REJECTED[analysis.quality_reason] ?? [
      "Photo is not usable",
      "Please take another photo.",
    ];
    return <Problem title="We could not analyse this photo" badge={title} text={advice} />;
  }
  return <Findings analysis={analysis} />;
}

function Problem({ title, badge, text }: { title: string; badge?: string; text: string }) {
  return (
    <div className="card narrow">
      <h2>{title}</h2>
      {badge && <span className="badge warn">{badge}</span>}
      <p>{text}</p>
      <Link className="btn" to="/upload">Take another photo</Link>
    </div>
  );
}

function Findings({ analysis }: { analysis: Analysis }) {
  const { findings } = analysis;
  return (
    <>
      <h2 className="title">Result · {formatDate(analysis.created_at)}</h2>
      <div className="columns">
        <div className="card">
          <PhotoWithBoxes url={analysis.photo_url} findings={findings} />
        </div>
        <section className="card">
          {findings.length > 0 ? (
            <>
              <span className="badge warn">
                Signs of caries found: {findings.length}{" "}
                {findings.length === 1 ? "region" : "regions"}
              </span>
              <p>Please see a dentist and show them this result.</p>
            </>
          ) : (
            <>
              <span className="badge ok">No visible signs on this photo</span>
              <p>This does not replace a check-up.</p>
            </>
          )}
          <ol className="findings">
            {findings.map((finding, index) => (
              <li key={index}>
                <span>{index + 1} · Possible caries</span>
                <b>{Math.round(finding.confidence * 100)}%</b>
              </li>
            ))}
          </ol>
          <div className="notice">
            This result is produced by AI and is not a diagnosis. Only a dentist can confirm caries.
          </div>
          <details>
            <summary>How accurate is it?</summary>
            <AboutAi />
          </details>
          <Link className="btn" to="/upload">New analysis</Link>
        </section>
      </div>
    </>
  );
}

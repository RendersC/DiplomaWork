import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHistory } from "../api";
import type { HistoryItem } from "../api";
import { formatDate } from "../formatDate";
import { useApiError } from "../useApiError";

function summary({ status, findings_count: count }: HistoryItem): [text: string, style: string] {
  if (status === "rejected") return ["Photo was not usable", ""];
  if (status === "failed") return ["Analysis failed", ""];
  if (status !== "done") return ["In progress", ""];
  if (count === 0) return ["No visible signs found", "good"];
  return [`${count} ${count === 1 ? "region" : "regions"} found`, "bad"];
}

export default function History() {
  const { error, setError, handle } = useApiError();
  const [items, setItems] = useState<HistoryItem[]>();
  const [nextPage, setNextPage] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(
    async (page: number, isActive: () => boolean = () => true) => {
      setBusy(true);
      setError("");
      try {
        const { results, next } = await getHistory(page);
        if (!isActive()) return;
        setItems((shown = []) => (page === 1 ? results : [...shown, ...results]));
        setNextPage(next ? page + 1 : null);
      } catch (reason) {
        if (isActive()) handle(reason);
      } finally {
        if (isActive()) setBusy(false);
      }
    },
    [setError, handle],
  );

  useEffect(() => {
    let active = true;
    load(1, () => active);
    return () => {
      active = false;
    };
  }, [load]);

  return (
    <div className="card">
      <h2>History</h2>
      {items?.length === 0 && <p>You have no analyses yet.</p>}
      <ul className="history">
        {items?.map((item) => {
          const [text, style] = summary(item);
          return (
            <li key={item.id}>
              <Link to={`/analyses/${item.id}`}>
                <img src={item.photo_url} alt="" loading="lazy" />
                <span>
                  <b>{formatDate(item.created_at)}</b>
                  <small className={style}>{text}</small>
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
      {busy && <p role="status">Loading…</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {error && !items && (
        <button className="btn secondary" onClick={() => load(1)}>Try again</button>
      )}
      {nextPage && (
        <button className="btn secondary" disabled={busy} onClick={() => load(nextPage)}>
          Show more
        </button>
      )}
      <Link className="btn" to="/upload">New analysis</Link>
    </div>
  );
}

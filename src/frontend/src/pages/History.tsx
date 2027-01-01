import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHistory } from "../api";
import type { HistoryItem } from "../api";
import Icon from "../Icon";
import { formatDate } from "../formatDate";
import { useApiError } from "../useApiError";

function summary({ status, findings_count: count }: HistoryItem): [text: string, style: string] {
  if (status === "rejected") return ["Photo was not usable", ""];
  if (status === "failed") return ["Analysis failed", ""];
  if (status !== "done") return ["In progress", ""];
  if (count === 0) return ["No visible signs found", "ok"];
  return [`${count} ${count === 1 ? "region" : "regions"} found`, "warn"];
}

const FILTERS: [name: string, matches: (item: HistoryItem) => boolean][] = [
  ["All", () => true],
  ["Signs found", (item) => item.status === "done" && item.findings_count > 0],
  ["No visible signs", (item) => item.status === "done" && item.findings_count === 0],
  ["Not analysed", (item) => item.status === "rejected" || item.status === "failed"],
];

export default function History() {
  const { error, setError, handle } = useApiError();
  const [items, setItems] = useState<HistoryItem[]>();
  const [total, setTotal] = useState(0);
  const [filter, setFilter] = useState(0);
  const [nextPage, setNextPage] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(
    async (page: number, isActive: () => boolean = () => true) => {
      setBusy(true);
      setError("");
      try {
        const { count, results, next } = await getHistory(page);
        if (!isActive()) return;
        setItems((shown = []) => (page === 1 ? results : [...shown, ...results]));
        setTotal(count);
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

  const visible = items?.filter(FILTERS[filter][1]);
  return (
    <>
      <div className="title">
        <h2>History</h2>
        <Link className="btn" to="/upload"><Icon name="plus" />New analysis</Link>
      </div>
      {items && items.length > 0 && (
        <>
          <dl className="stats">
            {FILTERS.map(([name, matches], index) => (
              <div key={name}>
                <dt>{index === 0 ? "Total analyses" : name}</dt>
                <dd>{index === 0 ? total : items.filter(matches).length}</dd>
              </div>
            ))}
          </dl>
          {nextPage && (
            <p className="hint">
              Results are counted for the {items.length} latest analyses. Show more to include older
              ones.
            </p>
          )}
          <div className="chips" role="group" aria-label="Filter by result">
            {FILTERS.map(([name], index) => (
              <button key={name} aria-pressed={index === filter} onClick={() => setFilter(index)}>
                {name}
              </button>
            ))}
          </div>
        </>
      )}
      <div className="card table">
        {items?.length === 0 && <p>You have no analyses yet.</p>}
        {items && items.length > 0 && visible?.length === 0 && (
          <p>No analyses with this result.</p>
        )}
        <ul className="history">
          {visible?.map((item) => {
            const [text, style] = summary(item);
            return (
              <li key={item.id}>
                <Link to={`/analyses/${item.id}`}>
                  <img src={item.photo_url} alt="" loading="lazy" />
                  <b>{formatDate(item.created_at)}</b>
                  <span className={`badge ${style}`}>{text}</span>
                  <Icon name="chevron" />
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
      </div>
    </>
  );
}

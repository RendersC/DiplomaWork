import { useCallback, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Icon from "./Icon";

const VISIBLE_MS = 6000;

/** Shows the message that the previous page passed in the navigation state. */
export default function Toast() {
  const { pathname, state } = useLocation();
  const navigate = useNavigate();
  const message: string | undefined = state?.toast;
  const close = useCallback(
    () => navigate(pathname, { replace: true, state: null }),
    [navigate, pathname],
  );

  useEffect(() => {
    if (!message) return;
    const timer = window.setTimeout(close, VISIBLE_MS);
    return () => clearTimeout(timer);
  }, [message, close]);

  return (
    <div role="status">
      {message && (
        <div className="toast">
          <span>{message}</span>
          <button aria-label="Close message" onClick={close}><Icon name="close" /></button>
        </div>
      )}
    </div>
  );
}

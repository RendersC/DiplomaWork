import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ApiError, isLoggedIn } from "./api";

/** Error text for the page; an expired session goes to login, missing consent to consent. */
export function useApiError() {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const handle = useCallback(
    (reason: unknown) => {
      if (!(reason instanceof ApiError)) throw reason;
      if (reason.status === 401 && !isLoggedIn()) navigate("/login", { replace: true });
      else if (reason.status === 403) navigate("/consent", { replace: true });
      setError(reason.message);
    },
    [navigate],
  );
  return { error, setError, handle };
}

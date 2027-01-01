export type Finding = {
  x: number;
  y: number;
  width: number;
  height: number;
  label: string;
  confidence: number;
};

export type HistoryItem = {
  id: string;
  status: "queued" | "processing" | "done" | "rejected" | "failed";
  quality_reason: string;
  created_at: string;
  photo_url: string;
  findings_count: number;
};

export type Analysis = HistoryItem & { findings: Finding[] };

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export const isLoggedIn = () => sessionStorage.getItem("refresh") !== null;

export function logout() {
  sessionStorage.removeItem("access");
  sessionStorage.removeItem("refresh");
}

function send(path: string, init: RequestInit) {
  return fetch(`/api${path}`, init).catch(() => {
    throw new ApiError(0, "No connection to the server. Please try again.");
  });
}

function post(path: string, body: object) {
  return send(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

// Django REST Framework answers {"detail": "..."} or {"field": ["...", "..."]}.
async function read<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => null);
  if (response.ok) return data;
  const message =
    data && response.status < 500 ? (data.detail ?? Object.values(data).flat().join(" ")) : "";
  throw new ApiError(response.status, message || "Something went wrong. Please try again.");
}

type Init = { method?: string; headers?: Record<string, string>; body?: BodyInit };

async function authorized<T>(path: string, init: Init = {}): Promise<T> {
  const attempt = () =>
    send(path, {
      ...init,
      headers: { ...init.headers, Authorization: `Bearer ${sessionStorage.getItem("access")}` },
    });
  let response = await attempt();
  if (response.status === 401) {
    const renewed = await post("/auth/refresh", { refresh: sessionStorage.getItem("refresh") });
    // 400: a parallel request has already logged out, so there was no refresh token to send.
    if (renewed.status === 401 || renewed.status === 400) {
      logout();
      throw new ApiError(401, "Please log in again.");
    }
    sessionStorage.setItem("access", (await read<{ access: string }>(renewed)).access);
    response = await attempt();
  }
  return read<T>(response);
}

export async function login(email: string, password: string) {
  const tokens = await read<{ access: string; refresh: string }>(
    await post("/auth/login", { email, password }),
  );
  sessionStorage.setItem("access", tokens.access);
  sessionStorage.setItem("refresh", tokens.refresh);
}

export async function register(email: string, password: string) {
  await read(await post("/auth/register", { email, password }));
  await login(email, password);
}

export const getConsent = () => authorized<{ accepted: boolean }>("/consent");
export const acceptConsent = () => authorized("/consent", { method: "POST" });

export async function deleteAccount(password: string) {
  await authorized("/account", {
    method: "DELETE",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  logout();
}

export const getAnalysis = (id: string) => authorized<Analysis>(`/analyses/${id}`);
export const deleteAnalysis = (id: string) =>
  authorized(`/analyses/${id}`, { method: "DELETE" });
export const getHistory = (page: number) =>
  authorized<{ count: number; results: HistoryItem[]; next: string | null }>(`/analyses?page=${page}`);

export function uploadPhoto(photo: File) {
  const body = new FormData();
  body.append("photo", photo);
  return authorized<{ id: string }>("/analyses", { method: "POST", body });
}

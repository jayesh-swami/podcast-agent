// All calls go to /api/..., which next.config.ts forwards to FastAPI.

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`/api${path}`, {
    ...init,
    headers: init.body ? { "Content-Type": "application/json" } : undefined,
  });
  // Signed out or session expired: back to the sign-in page. Not for the sign-in calls
  // themselves, where 401 just means a wrong password.
  if (res.status === 401 && path !== "/auth/login" && path !== "/auth/signup") {
    window.location.href = "/login";
  }
  if (!res.ok) {
    throw new ApiError(res.status, await errorMessage(res));
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

// FastAPI errors are {"detail": "..."}, or a list of field errors for a 422.
async function errorMessage(res: Response): Promise<string> {
  try {
    const { detail } = await res.json();
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((d) => d.msg).join(", ");
  } catch {}
  return `Request failed (${res.status})`;
}

export const post = <T>(path: string, body: unknown) =>
  api<T>(path, { method: "POST", body: JSON.stringify(body) });

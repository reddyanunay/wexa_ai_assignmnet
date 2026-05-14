const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type RequestOptions = {
  method?: string;
  body?: unknown;
  token?: string | null;
};

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const { method = "GET", body, token } = opts;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${BASE}${path}`, {
    method,
    credentials: "include",
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Request failed");
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}


export const authApi = {
  signup: (body: { full_name: string; email: string; password: string; org_name: string }) =>
    request<{ access_token: string }>("/api/v1/auth/signup", { method: "POST", body }),

  login: (body: { email: string; password: string }) =>
    request<{ access_token: string }>("/api/v1/auth/login", { method: "POST", body }),

  refresh: () =>
    request<{ access_token: string }>("/api/v1/auth/refresh", { method: "POST" }),

  logout: () => request<void>("/api/v1/auth/logout", { method: "POST" }),

  me: (token: string) => request<import("@/types").User>("/api/v1/auth/me", { token }),
};


export const orgApi = {
  get: (orgId: string, token: string) =>
    request<import("@/types").Organization>(`/api/v1/orgs/${orgId}`, { token }),

  mine: (token: string) =>
    request<import("@/types").Organization>(`/api/v1/orgs/mine`, { token }),

  members: (orgId: string, token: string) =>
    request<import("@/types").OrgMember[]>(`/api/v1/orgs/${orgId}/members`, { token }),

  invite: (orgId: string, body: { email: string; role: string }, token: string) =>
    request<{ detail: string; token: string }>(`/api/v1/orgs/${orgId}/invitations`, {
      method: "POST",
      body,
      token,
    }),

  acceptInvite: (inviteToken: string, token: string) =>
    request<import("@/types").OrgMember>("/api/v1/orgs/invitations/accept", {
      method: "POST",
      body: { token: inviteToken },
      token,
    }),
};


export const apiKeyApi = {
  list: (orgId: string, token: string) =>
    request<import("@/types").ApiKey[]>(`/api/v1/orgs/${orgId}/api-keys`, { token }),

  create: (orgId: string, name: string, token: string) =>
    request<import("@/types").ApiKeyCreated>(`/api/v1/orgs/${orgId}/api-keys`, {
      method: "POST",
      body: { name },
      token,
    }),

  revoke: (orgId: string, keyId: string, token: string) =>
    request<void>(`/api/v1/orgs/${orgId}/api-keys/${keyId}`, { method: "DELETE", token }),

  rotate: (orgId: string, keyId: string, token: string) =>
    request<import("@/types").ApiKeyCreated>(`/api/v1/orgs/${orgId}/api-keys/${keyId}/rotate`, {
      method: "POST",
      token,
    }),
};


export const dashboardApi = {
  list: (orgId: string, token: string) =>
    request<import("@/types").Dashboard[]>(`/api/v1/orgs/${orgId}/dashboards`, { token }),

  get: (orgId: string, id: string, token: string) =>
    request<import("@/types").Dashboard>(`/api/v1/orgs/${orgId}/dashboards/${id}`, { token }),

  create: (orgId: string, body: { name: string; description?: string; refresh_interval?: number }, token: string) =>
    request<import("@/types").Dashboard>(`/api/v1/orgs/${orgId}/dashboards`, {
      method: "POST",
      body,
      token,
    }),

  update: (orgId: string, id: string, body: Partial<import("@/types").Dashboard>, token: string) =>
    request<import("@/types").Dashboard>(`/api/v1/orgs/${orgId}/dashboards/${id}`, {
      method: "PATCH",
      body,
      token,
    }),

  delete: (orgId: string, id: string, token: string) =>
    request<void>(`/api/v1/orgs/${orgId}/dashboards/${id}`, { method: "DELETE", token }),

  addWidget: (orgId: string, dashId: string, body: Omit<import("@/types").Widget, "id" | "dashboard_id">, token: string) =>
    request<import("@/types").Widget>(`/api/v1/orgs/${orgId}/dashboards/${dashId}/widgets`, {
      method: "POST",
      body,
      token,
    }),

  deleteWidget: (orgId: string, dashId: string, widgetId: string, token: string) =>
    request<void>(`/api/v1/orgs/${orgId}/dashboards/${dashId}/widgets/${widgetId}`, {
      method: "DELETE",
      token,
    }),

  getPublic: (publicToken: string) =>
    request<import("@/types").Dashboard>(`/api/v1/public/dashboards/${publicToken}`),
};


export const alertApi = {
  list: (orgId: string, token: string) =>
    request<import("@/types").Alert[]>(`/api/v1/orgs/${orgId}/alerts`, { token }),

  create: (orgId: string, body: Omit<import("@/types").Alert, "id" | "org_id" | "status">, token: string) =>
    request<import("@/types").Alert>(`/api/v1/orgs/${orgId}/alerts`, {
      method: "POST",
      body,
      token,
    }),

  update: (orgId: string, id: string, body: Partial<import("@/types").Alert>, token: string) =>
    request<import("@/types").Alert>(`/api/v1/orgs/${orgId}/alerts/${id}`, {
      method: "PATCH",
      body,
      token,
    }),

  delete: (orgId: string, id: string, token: string) =>
    request<void>(`/api/v1/orgs/${orgId}/alerts/${id}`, { method: "DELETE", token }),

  mute: (orgId: string, id: string, token: string) =>
    request<import("@/types").Alert>(`/api/v1/orgs/${orgId}/alerts/${id}/mute`, {
      method: "POST",
      token,
    }),

  history: (orgId: string, id: string, token: string) =>
    request<import("@/types").AlertHistoryEvent[]>(`/api/v1/orgs/${orgId}/alerts/${id}/history`, { token }),
};


export const analyticsApi = {
  query: (
    orgId: string,
    params: { event_name: string; from_ts?: string; to_ts?: string; granularity?: string },
    token: string,
  ) => {
    const qs = new URLSearchParams({ ...params } as Record<string, string>).toString();
    return request<{ bucket: string; count: number }[]>(`/api/v1/orgs/${orgId}/analytics?${qs}`, { token });
  },

  summary: (orgId: string, params: { from_ts?: string; to_ts?: string }, token: string) => {
    const qs = new URLSearchParams({ ...params } as Record<string, string>).toString();
    return request<{ event_name: string; count: number }[]>(
      `/api/v1/orgs/${orgId}/analytics/summary?${qs}`,
      { token },
    );
  },

  eventNames: (orgId: string, token: string) =>
    request<string[]>(`/api/v1/orgs/${orgId}/analytics/event-names`, { token }),

  seed: (orgId: string, token: string) =>
    request<{ detail: string; inserted: number }>(`/api/v1/orgs/${orgId}/seed`, {
      method: "POST",
      token,
    }),
};


export const eventStreamApi = {
  list: (orgId: string, token: string, params: { limit?: number; event_name?: string } = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v !== undefined)) as Record<string, string>,
    ).toString();
    return request<import("@/types").EventRecord[]>(`/api/v1/orgs/${orgId}/events?${qs}`, { token });
  },
};

"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { alertApi, analyticsApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import type { Alert, AlertStatus } from "@/types";
import { cn } from "@/lib/utils";

const STATUS_STYLES: Record<AlertStatus, string> = {
  active: "bg-blue-50 text-blue-700 border-blue-200",
  triggered: "bg-red-50 text-red-700 border-red-200",
  resolved: "bg-green-50 text-green-700 border-green-200",
  muted: "bg-gray-100 text-gray-500 border-gray-200",
};

const BLANK_FORM = {
  name: "",
  event_name: "",
  condition: "gt",
  threshold: "",
  duration_minutes: "1",
};

export default function AlertsPage() {
  const { token, org } = useAuthStore();
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(BLANK_FORM);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const { data: alerts = [], isLoading } = useQuery({
    queryKey: ["alerts", org?.id],
    queryFn: () => alertApi.list(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const { data: eventNames = [] } = useQuery({
    queryKey: ["event-names", org?.id],
    queryFn: () => analyticsApi.eventNames(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const { data: history = [] } = useQuery({
    queryKey: ["alert-history", expandedId],
    queryFn: () => alertApi.history(org!.id, expandedId!, token!),
    enabled: !!expandedId && !!org?.id && !!token,
  });

  const create = useMutation({
    mutationFn: () =>
      alertApi.create(
        org!.id,
        {
          name: form.name,
          query_config: { event_name: form.event_name },
          condition: form.condition,
          threshold: parseFloat(form.threshold),
          duration_minutes: parseInt(form.duration_minutes, 10),
          notification_config: { in_app: true },
        },
        token!
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["alerts", org?.id] });
      setShowForm(false);
      setForm(BLANK_FORM);
    },
  });

  const mute = useMutation({
    mutationFn: (id: string) => alertApi.mute(org!.id, id, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts", org?.id] }),
  });

  const remove = useMutation({
    mutationFn: (id: string) => alertApi.delete(org!.id, id, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts", org?.id] }),
  });

  if (isLoading) return <p className="text-sm text-gray-400">Loading…</p>;

  return (
    <div className="max-w-3xl">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold">Alerts</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded"
        >
          + New alert
        </button>
      </div>

      {showForm && (
        <div className="mb-5 bg-white border border-gray-200 rounded-lg p-4 shadow-sm space-y-3">
          <h2 className="text-sm font-medium">New alert rule</h2>
          <div className="grid grid-cols-2 gap-3">
            <div className="col-span-2">
              <label className="block text-xs text-gray-500 mb-1">Alert name</label>
              <input
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
            <div className="col-span-2">
              <label className="block text-xs text-gray-500 mb-1">Event name to watch</label>
              {eventNames.length > 0 ? (
                <select
                  value={form.event_name}
                  onChange={(e) => setForm({ ...form, event_name: e.target.value })}
                  className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
                >
                  <option value="">— select event —</option>
                  {eventNames.map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
              ) : (
                <input
                  value={form.event_name}
                  onChange={(e) => setForm({ ...form, event_name: e.target.value })}
                  placeholder="e.g. error, page_view"
                  className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
                />
              )}
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Condition</label>
              <select
                value={form.condition}
                onChange={(e) => setForm({ ...form, condition: e.target.value })}
                className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
              >
                <option value="gt">&gt; greater than</option>
                <option value="gte">≥ at least</option>
                <option value="lt">&lt; less than</option>
                <option value="lte">≤ at most</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Threshold</label>
              <input
                type="number"
                value={form.threshold}
                onChange={(e) => setForm({ ...form, threshold: e.target.value })}
                className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Duration (minutes)</label>
              <input
                type="number"
                min={1}
                value={form.duration_minutes}
                onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })}
                className="w-full border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
          </div>
          <div className="flex gap-2 pt-1">
            <button
              onClick={() => form.name && create.mutate()}
              disabled={create.isPending}
              className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded disabled:opacity-50"
            >
              {create.isPending ? "Creating…" : "Create alert"}
            </button>
            <button onClick={() => setShowForm(false)} className="text-sm text-gray-500 hover:text-gray-800 px-2">
              Cancel
            </button>
          </div>
        </div>
      )}

      {alerts.length === 0 ? (
        <p className="text-sm text-gray-400">No alerts configured.</p>
      ) : (
        <div className="space-y-2">
          {alerts.map((alert: Alert) => (
            <div key={alert.id} className="bg-white border border-gray-200 rounded-lg shadow-sm">
              <div className="px-4 py-3 flex items-center justify-between">
                <div className="flex items-center gap-3 min-w-0">
                  <span className={cn("text-xs border px-2 py-0.5 rounded-full shrink-0", STATUS_STYLES[alert.status])}>
                    {alert.status}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-medium truncate">{alert.name}</p>
                    <p className="text-xs text-gray-400">
                      {(alert.query_config as Record<string, string>).event_name ?? "—"} {alert.condition} {alert.threshold} for {alert.duration_minutes}m
                    </p>
                  </div>
                </div>
                <div className="flex gap-2 ml-3 shrink-0">
                  <button
                    onClick={() => setExpandedId(expandedId === alert.id ? null : alert.id)}
                    className="text-xs text-gray-400 hover:text-brand-600"
                  >
                    {expandedId === alert.id ? "Hide history" : "History"}
                  </button>
                  {alert.status !== "muted" && (
                    <button onClick={() => mute.mutate(alert.id)} className="text-xs text-gray-400 hover:text-amber-600">
                      Mute
                    </button>
                  )}
                  {alert.status === "muted" && (
                    <button
                      onClick={() => alertApi.update(org!.id, alert.id, { status: "active" }, token!).then(() => qc.invalidateQueries({ queryKey: ["alerts", org?.id] }))}
                      className="text-xs text-gray-400 hover:text-blue-600"
                    >
                      Unmute
                    </button>
                  )}
                  <button onClick={() => remove.mutate(alert.id)} className="text-xs text-gray-400 hover:text-red-500">
                    Delete
                  </button>
                </div>
              </div>
              {expandedId === alert.id && (
                <div className="border-t border-gray-100 px-4 py-3 bg-gray-50 rounded-b-lg">
                  <p className="text-xs font-medium text-gray-500 mb-2">Alert history</p>
                  {history.length === 0 ? (
                    <p className="text-xs text-gray-400">No events recorded yet.</p>
                  ) : (
                    <div className="space-y-1 max-h-40 overflow-auto">
                      {history.map((h) => (
                        <div key={h.id} className="flex items-center gap-3 text-xs">
                          <span className={cn("px-1.5 py-0.5 rounded font-medium border", STATUS_STYLES[h.status])}>
                            {h.status}
                          </span>
                          {h.triggered_value != null && (
                            <span className="text-gray-500">value: {h.triggered_value}</span>
                          )}
                          {h.message && <span className="text-gray-400 truncate">{h.message}</span>}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

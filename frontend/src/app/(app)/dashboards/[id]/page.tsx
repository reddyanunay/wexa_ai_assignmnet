"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import Link from "next/link";
import { dashboardApi, analyticsApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import { WidgetRenderer } from "@/components/charts/WidgetRenderer";
import { useWebSocket } from "@/lib/hooks/useWebSocket";
import type { WidgetType } from "@/types";

const WIDGET_TYPES: WidgetType[] = ["line", "bar", "pie", "kpi", "table"];
const BLANK_WIDGET = { title: "", widget_type: "line" as WidgetType, event_name: "", granularity: "day", days: "7" };

export default function DashboardDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { token, org } = useAuthStore();
  const qc = useQueryClient();

  const [showAddWidget, setShowAddWidget] = useState(false);
  const [widgetForm, setWidgetForm] = useState(BLANK_WIDGET);
  const [liveIndicator, setLiveIndicator] = useState(false);
  const [seedMsg, setSeedMsg] = useState("");

  const { data: dashboard, isLoading } = useQuery({
    queryKey: ["dashboard", id],
    queryFn: () => dashboardApi.get(org!.id, id, token!),
    enabled: !!org?.id && !!token,
    refetchInterval: (query) => {
      const d = query.state.data;
      return d?.refresh_interval ? d.refresh_interval * 1000 : false;
    },
  });

  const { data: eventNames = [] } = useQuery({
    queryKey: ["event-names", org?.id],
    queryFn: () => analyticsApi.eventNames(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  useWebSocket(`/ws/dashboards/${id}`, token, {
    enabled: !!token,
    onMessage: () => {
      setLiveIndicator(true);
      setTimeout(() => setLiveIndicator(false), 1000);
      qc.invalidateQueries({ queryKey: ["dashboard", id] });
    },
  });

  const addWidget = useMutation({
    mutationFn: () =>
      dashboardApi.addWidget(
        org!.id,
        id,
        {
          title: widgetForm.title,
          widget_type: widgetForm.widget_type,
          query_config: {
            event_name: widgetForm.event_name,
            granularity: widgetForm.granularity,
            days: parseInt(widgetForm.days, 10),
          },
          layout: { x: 0, y: 0, w: 4, h: 4 },
          display_options: {},
        },
        token!
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["dashboard", id] });
      setShowAddWidget(false);
      setWidgetForm(BLANK_WIDGET);
    },
  });

  const removeWidget = useMutation({
    mutationFn: (widgetId: string) => dashboardApi.deleteWidget(org!.id, id, widgetId, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["dashboard", id] }),
  });

  const togglePublic = useMutation({
    mutationFn: () => dashboardApi.update(org!.id, id, { is_public: !dashboard?.is_public }, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["dashboard", id] }),
  });

  const seed = useMutation({
    mutationFn: () => analyticsApi.seed(org!.id, token!),
    onSuccess: (r) => {
      setSeedMsg(r.detail);
      qc.invalidateQueries({ queryKey: ["event-names", org?.id] });
      setTimeout(() => setSeedMsg(""), 4000);
    },
  });

  if (isLoading) return <p className="text-sm text-gray-400">Loading…</p>;
  if (!dashboard) return <p className="text-sm text-red-500">Dashboard not found.</p>;

  return (
    <div className="max-w-6xl">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <Link href="/dashboards" className="text-sm text-gray-400 hover:text-gray-600">
            ← Back
          </Link>
          <h1 className="text-xl font-semibold">{dashboard.name}</h1>
          {liveIndicator && (
            <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full animate-pulse">
              Live
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {eventNames.length === 0 && (
            <button
              onClick={() => seed.mutate()}
              disabled={seed.isPending}
              className="text-xs border border-dashed border-gray-300 rounded px-3 py-1.5 text-gray-500 hover:border-brand-400 hover:text-brand-600 disabled:opacity-50"
            >
              {seed.isPending ? "Loading sample data…" : "Load sample data"}
            </button>
          )}
          {seedMsg && <span className="text-xs text-green-600">{seedMsg}</span>}
          <button
            onClick={() => togglePublic.mutate()}
            className="text-sm border border-gray-300 rounded px-3 py-1.5 hover:bg-gray-50"
          >
            {dashboard.is_public ? "Make private" : "Share publicly"}
          </button>
          {dashboard.is_public && dashboard.public_token && (
            <button
              onClick={() => navigator.clipboard.writeText(`${window.location.origin}/public/${dashboard.public_token}`)}
              className="text-xs text-gray-400 font-mono hover:text-brand-600"
              title="Copy public link"
            >
              📋 Copy link
            </button>
          )}
          <button
            onClick={() => setShowAddWidget(true)}
            className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded"
          >
            + Add widget
          </button>
        </div>
      </div>

      {showAddWidget && (
        <div className="mb-4 bg-white border border-gray-200 rounded-lg p-4 shadow-sm space-y-3">
          <p className="text-sm font-medium text-gray-700">Configure widget</p>
          <div className="flex gap-2 flex-wrap">
            <input
              autoFocus
              placeholder="Widget title"
              value={widgetForm.title}
              onChange={(e) => setWidgetForm({ ...widgetForm, title: e.target.value })}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm w-48 focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
            <select
              value={widgetForm.widget_type}
              onChange={(e) => setWidgetForm({ ...widgetForm, widget_type: e.target.value as WidgetType })}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
            >
              {WIDGET_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
            {widgetForm.widget_type !== "table" && (
              <>
                <select
                  value={widgetForm.event_name}
                  onChange={(e) => setWidgetForm({ ...widgetForm, event_name: e.target.value })}
                  className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
                >
                  <option value="">— select event —</option>
                  {eventNames.map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
                <select
                  value={widgetForm.granularity}
                  onChange={(e) => setWidgetForm({ ...widgetForm, granularity: e.target.value })}
                  className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
                >
                  <option value="hour">Hourly</option>
                  <option value="day">Daily</option>
                  <option value="week">Weekly</option>
                </select>
                <select
                  value={widgetForm.days}
                  onChange={(e) => setWidgetForm({ ...widgetForm, days: e.target.value })}
                  className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
                >
                  <option value="7">Last 7 days</option>
                  <option value="14">Last 14 days</option>
                  <option value="30">Last 30 days</option>
                </select>
              </>
            )}
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => widgetForm.title && addWidget.mutate()}
              disabled={addWidget.isPending}
              className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded disabled:opacity-50"
            >
              Add
            </button>
            <button onClick={() => setShowAddWidget(false)} className="text-sm text-gray-500 hover:text-gray-800 px-2">
              Cancel
            </button>
          </div>
        </div>
      )}

      {dashboard.widgets.length === 0 ? (
        <div className="text-sm text-gray-400 space-y-1">
          <p>No widgets yet.</p>
          {eventNames.length === 0 && (
            <p>Click <strong>"Load sample data"</strong> above to populate demo events, then add widgets.</p>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {dashboard.widgets.map((w) => (
            <div key={w.id} className="relative group">
              <WidgetRenderer widget={w} />
              <button
                onClick={() => removeWidget.mutate(w.id)}
                className="absolute top-2 right-2 text-xs text-gray-300 group-hover:text-red-400 transition-colors"
              >
                ✕
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}


"use client";

import { useQuery } from "@tanstack/react-query";
import {
  LineChart, Line,
  BarChart, Bar,
  PieChart, Pie, Cell,
  ResponsiveContainer,
  XAxis, YAxis, Tooltip, CartesianGrid, Legend,
} from "recharts";
import { analyticsApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import type { Widget } from "@/types";

const COLORS = ["#4f6ef7", "#22c55e", "#f59e0b", "#ef4444", "#8b5cf6"];

function formatBucket(iso: string) {
  const d = new Date(iso);
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

interface Props {
  widget: Widget;
}

export function WidgetRenderer({ widget }: Props) {
  const { token, org } = useAuthStore();
  const { widget_type, title, query_config } = widget;

  const eventName = (query_config?.event_name as string) || "";
  const granularity = (query_config?.granularity as string) || "day";
  const days = Number(query_config?.days ?? 7);

  const toTs = new Date().toISOString();
  const fromTs = new Date(Date.now() - days * 86_400_000).toISOString();

  const { data: series = [], isLoading } = useQuery({
    queryKey: ["widget-data", widget.id, eventName, granularity, days],
    queryFn: () =>
      analyticsApi.query(org!.id, { event_name: eventName, from_ts: fromTs, to_ts: toTs, granularity }, token!),
    enabled: !!org?.id && !!token && !!eventName && widget_type !== "table",
    staleTime: 30_000,
  });

  const { data: summary = [] } = useQuery({
    queryKey: ["widget-summary", widget.id, days],
    queryFn: () => analyticsApi.summary(org!.id, { from_ts: fromTs, to_ts: toTs }, token!),
    enabled: !!org?.id && !!token && widget_type === "table",
    staleTime: 30_000,
  });

  const chartData = series.map((r) => ({ name: formatBucket(r.bucket), value: r.count }));
  const kpiValue = series.reduce((sum, r) => sum + r.count, 0);

  if (!eventName && widget_type !== "table") {
    return (
      <div className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm h-64 flex flex-col">
        <p className="text-sm font-medium mb-2 text-gray-700">{title}</p>
        <div className="flex-1 flex items-center justify-center text-xs text-gray-400">
          No event configured — edit widget query config
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm h-64 flex flex-col">
      <p className="text-sm font-medium mb-3 text-gray-700">{title}</p>
      {isLoading ? (
        <div className="flex-1 flex items-center justify-center text-xs text-gray-400">Loading…</div>
      ) : (
        <div className="flex-1">
          {widget_type === "kpi" && (
            <div className="flex flex-col items-center justify-center h-full gap-1">
              <span className="text-5xl font-bold text-brand-600">{kpiValue.toLocaleString()}</span>
              <span className="text-xs text-gray-400">{eventName} · last {days}d</span>
            </div>
          )}

          {widget_type === "line" && (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Line type="monotone" dataKey="value" stroke="#4f6ef7" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          )}

          {widget_type === "bar" && (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#4f6ef7" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}

          {widget_type === "pie" && (
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={chartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} label>
                  {chartData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
              </PieChart>
            </ResponsiveContainer>
          )}

          {widget_type === "table" && (
            <div className="overflow-auto h-full">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-gray-100">
                    <th className="text-left py-1 px-2 text-gray-500 font-medium">Event</th>
                    <th className="text-right py-1 px-2 text-gray-500 font-medium">Count</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.map((row, i) => (
                    <tr key={i} className="border-b border-gray-50 hover:bg-gray-50">
                      <td className="py-1 px-2">{row.event_name}</td>
                      <td className="py-1 px-2 text-right font-mono">{row.count.toLocaleString()}</td>
                    </tr>
                  ))}
                  {summary.length === 0 && (
                    <tr>
                      <td colSpan={2} className="py-4 text-center text-gray-400">No data</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}


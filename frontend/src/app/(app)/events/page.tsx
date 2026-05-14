"use client";

import { useState, useEffect, useRef } from "react";
import { useQuery } from "@tanstack/react-query";
import { eventStreamApi, analyticsApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import { useWebSocket } from "@/lib/hooks/useWebSocket";
import type { EventRecord } from "@/types";

const SOURCE_COLORS: Record<string, string> = {
  api: "bg-blue-50 text-blue-700",
  csv: "bg-purple-50 text-purple-700",
  webhook: "bg-amber-50 text-amber-700",
};

export default function EventsPage() {
  const { token, org } = useAuthStore();
  const [filter, setFilter] = useState("");
  const [liveEvents, setLiveEvents] = useState<EventRecord[]>([]);
  const [isPaused, setIsPaused] = useState(false);
  const liveRef = useRef(liveEvents);
  liveRef.current = liveEvents;

  const { data: eventNames = [] } = useQuery({
    queryKey: ["event-names", org?.id],
    queryFn: () => analyticsApi.eventNames(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const { data: historical = [], isLoading } = useQuery({
    queryKey: ["events-stream", org?.id, filter],
    queryFn: () => eventStreamApi.list(org!.id, token!, { limit: 100, event_name: filter || undefined }),
    enabled: !!org?.id && !!token,
    refetchInterval: 10_000,
  });

  useWebSocket(`/ws/orgs/${org?.id}`, token, {
    enabled: !!org?.id && !!token,
    onMessage: (msg) => {
      if (isPaused) return;
      if (msg.type === "new_event") {
        const ev: EventRecord = {
          id: msg.event.id,
          name: msg.event.name,
          timestamp: new Date().toISOString(),
          distinct_id: null,
          source: "api",
          properties: {},
        };
        setLiveEvents((prev) => [ev, ...prev].slice(0, 50));
      }
    },
  });

  const allEvents = [...liveEvents, ...historical].slice(0, 150);
  const filtered = filter ? allEvents.filter((e) => e.name === filter) : allEvents;

  return (
    <div className="max-w-5xl">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-semibold">Event Stream</h1>
          <p className="text-sm text-gray-400 mt-0.5">Live tail of incoming events for your organization</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="flex items-center gap-1.5 text-xs text-green-600">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse inline-block" />
            Live
          </span>
          <button
            onClick={() => setIsPaused((p) => !p)}
            className="text-xs border border-gray-300 rounded px-3 py-1.5 hover:bg-gray-50"
          >
            {isPaused ? "▶ Resume" : "⏸ Pause"}
          </button>
        </div>
      </div>

      <div className="flex gap-2 mb-4 flex-wrap">
        <button
          onClick={() => setFilter("")}
          className={`text-xs px-3 py-1 rounded-full border ${
            filter === "" ? "bg-brand-500 text-white border-brand-500" : "border-gray-300 text-gray-600 hover:bg-gray-50"
          }`}
        >
          All events
        </button>
        {eventNames.map((name) => (
          <button
            key={name}
            onClick={() => setFilter(filter === name ? "" : name)}
            className={`text-xs px-3 py-1 rounded-full border ${
              filter === name ? "bg-brand-500 text-white border-brand-500" : "border-gray-300 text-gray-600 hover:bg-gray-50"
            }`}
          >
            {name}
          </button>
        ))}
      </div>

      <div className="bg-white border border-gray-200 rounded-lg divide-y divide-gray-50 shadow-sm">
        {isLoading && (
          <p className="p-4 text-sm text-gray-400">Loading events…</p>
        )}
        {!isLoading && filtered.length === 0 && (
          <div className="p-8 text-center text-sm text-gray-400 space-y-2">
            <p>No events yet.</p>
            <p>
              Ingest events via the REST API using an API key from{" "}
              <a href="/settings/api-keys" className="text-brand-600 hover:underline">Settings → API Keys</a>.
            </p>
            <p className="text-xs font-mono bg-gray-50 rounded p-2 text-left mt-3 whitespace-pre-wrap">
              {`POST /api/v1/ingest/events\nX-Api-Key: <your-key>\n{\n  "name": "page_view",\n  "timestamp": "${new Date().toISOString()}",\n  "distinct_id": "user_123",\n  "properties": { "page": "/home" }\n}`}
            </p>
          </div>
        )}
        {filtered.map((ev) => (
          <div key={ev.id} className="px-4 py-3 flex items-start gap-4 hover:bg-gray-50 transition-colors">
            <div className="w-36 shrink-0">
              <span className="text-xs text-gray-400 font-mono">
                {new Date(ev.timestamp).toLocaleTimeString()}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-0.5">
                <span className="text-sm font-medium text-gray-800">{ev.name}</span>
                <span className={`text-xs px-1.5 py-0.5 rounded font-medium ${SOURCE_COLORS[ev.source] ?? "bg-gray-100 text-gray-600"}`}>
                  {ev.source}
                </span>
              </div>
              {ev.distinct_id && (
                <span className="text-xs text-gray-400">user: {ev.distinct_id}</span>
              )}
              {Object.keys(ev.properties).length > 0 && (
                <details className="mt-1">
                  <summary className="text-xs text-gray-400 cursor-pointer hover:text-gray-600">properties</summary>
                  <pre className="text-xs bg-gray-50 rounded p-2 mt-1 overflow-auto max-h-24">
                    {JSON.stringify(ev.properties, null, 2)}
                  </pre>
                </details>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

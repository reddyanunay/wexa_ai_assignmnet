"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { dashboardApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import type { Dashboard } from "@/types";

export default function DashboardsPage() {
  const { token, org } = useAuthStore();
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [newName, setNewName] = useState("");

  const { data: dashboards = [], isLoading } = useQuery({
    queryKey: ["dashboards", org?.id],
    queryFn: () => dashboardApi.list(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const create = useMutation({
    mutationFn: () => dashboardApi.create(org!.id, { name: newName }, token!),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["dashboards", org?.id] });
      setShowForm(false);
      setNewName("");
    },
  });

  const remove = useMutation({
    mutationFn: (id: string) => dashboardApi.delete(org!.id, id, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["dashboards", org?.id] }),
  });

  if (isLoading) return <p className="text-sm text-gray-400">Loading…</p>;

  return (
    <div className="max-w-4xl">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold">Dashboards</h1>
        <button
          onClick={() => setShowForm(true)}
          className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded"
        >
          + New dashboard
        </button>
      </div>

      {showForm && (
        <div className="mb-4 flex gap-2">
          <input
            autoFocus
            placeholder="Dashboard name"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && newName && create.mutate()}
            className="border border-gray-300 rounded px-3 py-1.5 text-sm flex-1 focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
          <button
            onClick={() => newName && create.mutate()}
            disabled={create.isPending}
            className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded disabled:opacity-50"
          >
            Create
          </button>
          <button onClick={() => setShowForm(false)} className="text-sm text-gray-500 hover:text-gray-800 px-2">
            Cancel
          </button>
        </div>
      )}

      {dashboards.length === 0 ? (
        <p className="text-sm text-gray-400">No dashboards yet. Create one to get started.</p>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {dashboards.map((d: Dashboard) => (
            <div
              key={d.id}
              className="bg-white border border-gray-200 rounded-lg p-4 flex items-start justify-between shadow-sm hover:shadow-md transition-shadow"
            >
              <div>
                <Link href={`/dashboards/${d.id}`} className="font-medium hover:text-brand-600 transition-colors">
                  {d.name}
                </Link>
                {d.description && <p className="text-xs text-gray-400 mt-0.5">{d.description}</p>}
                <div className="flex gap-2 mt-2">
                  {d.is_public && (
                    <span className="text-xs bg-green-50 text-green-700 border border-green-200 px-1.5 py-0.5 rounded">
                      Public
                    </span>
                  )}
                  {d.refresh_interval && (
                    <span className="text-xs text-gray-400">↻ {d.refresh_interval}s</span>
                  )}
                </div>
              </div>
              <button
                onClick={() => remove.mutate(d.id)}
                className="text-xs text-gray-400 hover:text-red-500 ml-2 shrink-0"
              >
                Delete
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

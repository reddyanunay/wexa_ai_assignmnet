"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiKeyApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import type { ApiKey, ApiKeyCreated } from "@/types";

export default function ApiKeysPage() {
  const { token, org } = useAuthStore();
  const qc = useQueryClient();
  const [newKeyName, setNewKeyName] = useState("");
  const [revealedKey, setRevealedKey] = useState<ApiKeyCreated | null>(null);

  const { data: keys = [], isLoading } = useQuery({
    queryKey: ["api-keys", org?.id],
    queryFn: () => apiKeyApi.list(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const create = useMutation({
    mutationFn: () => apiKeyApi.create(org!.id, newKeyName, token!),
    onSuccess: (created) => {
      qc.invalidateQueries({ queryKey: ["api-keys", org?.id] });
      setRevealedKey(created);
      setNewKeyName("");
    },
  });

  const revoke = useMutation({
    mutationFn: (id: string) => apiKeyApi.revoke(org!.id, id, token!),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["api-keys", org?.id] }),
  });

  const rotate = useMutation({
    mutationFn: (id: string) => apiKeyApi.rotate(org!.id, id, token!),
    onSuccess: (rotated) => {
      qc.invalidateQueries({ queryKey: ["api-keys", org?.id] });
      setRevealedKey(rotated);
    },
  });

  if (isLoading) return <p className="text-sm text-gray-400">Loading…</p>;

  return (
    <div className="max-w-2xl">
      <h1 className="text-xl font-semibold mb-6">API Keys</h1>
      <p className="text-sm text-gray-500 mb-5">
        Use API keys to ingest events from your application. Each key belongs to your organization.
        The raw key is only shown once — store it securely.
      </p>

      <div className="flex gap-2 mb-6">
        <input
          placeholder="Key name (e.g. production)"
          value={newKeyName}
          onChange={(e) => setNewKeyName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && newKeyName && create.mutate()}
          className="flex-1 border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
        />
        <button
          onClick={() => newKeyName && create.mutate()}
          disabled={create.isPending}
          className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded disabled:opacity-50"
        >
          Generate
        </button>
      </div>

      {revealedKey && (
        <div className="mb-5 bg-amber-50 border border-amber-200 rounded-lg p-4">
          <p className="text-sm font-medium text-amber-800 mb-1">Save this key — it won't be shown again</p>
          <code className="text-xs font-mono break-all text-amber-900">{revealedKey.raw_key}</code>
          <button
            onClick={() => setRevealedKey(null)}
            className="mt-2 block text-xs text-amber-600 hover:text-amber-800"
          >
            Dismiss
          </button>
        </div>
      )}

      {keys.length === 0 ? (
        <p className="text-sm text-gray-400">No API keys yet.</p>
      ) : (
        <div className="space-y-2">
          {keys.map((k: ApiKey) => (
            <div
              key={k.id}
              className="bg-white border border-gray-200 rounded-lg px-4 py-3 flex items-center justify-between shadow-sm"
            >
              <div>
                <p className="text-sm font-medium">{k.name}</p>
                <p className="text-xs text-gray-400 font-mono">{k.key_prefix}…</p>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => rotate.mutate(k.id)}
                  className="text-xs text-gray-400 hover:text-brand-600"
                >
                  Rotate
                </button>
                <button
                  onClick={() => revoke.mutate(k.id)}
                  className="text-xs text-gray-400 hover:text-red-500"
                >
                  Revoke
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

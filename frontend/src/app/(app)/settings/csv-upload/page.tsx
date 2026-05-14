"use client";

import { useState, useRef } from "react";
import { useMutation } from "@tanstack/react-query";
import { useAuthStore } from "@/store/auth";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function uploadCsv(orgId: string, apiKey: string, file: File) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE}/api/v1/ingest/csv`, {
    method: "POST",
    headers: { "X-Api-Key": apiKey },
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Upload failed");
  }
  return res.json() as Promise<{ accepted: number }>;
}

export default function CsvUploadPage() {
  const { org } = useAuthStore();
  const [apiKey, setApiKey] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<string>("");
  const fileRef = useRef<HTMLInputElement>(null);

  const upload = useMutation({
    mutationFn: () => uploadCsv(org!.id, apiKey, file!),
    onSuccess: (r) => setResult(`✓ Accepted ${r.accepted} events`),
    onError: (e: Error) => setResult(`✗ ${e.message}`),
  });

  return (
    <div className="max-w-2xl">
      <h1 className="text-xl font-semibold mb-2">CSV Upload</h1>
      <p className="text-sm text-gray-500 mb-6">
        Upload a CSV file of events. Requires an active API key from{" "}
        <a href="/settings/api-keys" className="text-brand-600 hover:underline">Settings → API Keys</a>.
      </p>

      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 mb-6">
        <p className="text-xs font-medium text-gray-600 mb-2">Expected CSV format:</p>
        <pre className="text-xs font-mono text-gray-700 whitespace-pre-wrap">{`name,timestamp,distinct_id,properties
page_view,2024-01-15T10:30:00Z,user_123,"{""page"":""/home""}"
purchase,2024-01-15T11:00:00Z,user_456,"{""amount"":49.99}"
sign_up,2024-01-15T11:15:00Z,user_789,{}`}</pre>
        <p className="text-xs text-gray-400 mt-2">
          <code>name</code> and <code>timestamp</code> are required. <code>properties</code> must be valid JSON.
        </p>
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">API Key</label>
          <input
            type="password"
            placeholder="wx_live_…"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">CSV file</label>
          <div
            onClick={() => fileRef.current?.click()}
            className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center cursor-pointer hover:border-brand-400 transition-colors"
          >
            {file ? (
              <div>
                <p className="text-sm font-medium">{file.name}</p>
                <p className="text-xs text-gray-400 mt-1">{(file.size / 1024).toFixed(1)} KB</p>
              </div>
            ) : (
              <p className="text-sm text-gray-400">Click to select a CSV file</p>
            )}
          </div>
          <input
            ref={fileRef}
            type="file"
            accept=".csv,text/csv"
            className="hidden"
            onChange={(e) => {
              setFile(e.target.files?.[0] ?? null);
              setResult("");
            }}
          />
        </div>

        <button
          onClick={() => upload.mutate()}
          disabled={!file || !apiKey || upload.isPending}
          className="w-full bg-brand-500 hover:bg-brand-600 text-white py-2 rounded text-sm font-medium disabled:opacity-50"
        >
          {upload.isPending ? "Uploading…" : "Upload CSV"}
        </button>

        {result && (
          <p className={`text-sm ${result.startsWith("✓") ? "text-green-600" : "text-red-600"}`}>{result}</p>
        )}
      </div>
    </div>
  );
}

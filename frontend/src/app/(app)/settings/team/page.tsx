"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { orgApi } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import type { OrgRole } from "@/types";

const ROLES: OrgRole[] = ["admin", "analyst", "viewer"];

export default function TeamPage() {
  const { token, org } = useAuthStore();
  const qc = useQueryClient();
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState<OrgRole>("analyst");
  const [inviteResult, setInviteResult] = useState("");

  const { data: members = [], isLoading } = useQuery({
    queryKey: ["members", org?.id],
    queryFn: () => orgApi.members(org!.id, token!),
    enabled: !!org?.id && !!token,
  });

  const invite = useMutation({
    mutationFn: () => orgApi.invite(org!.id, { email: inviteEmail, role: inviteRole }, token!),
    onSuccess: (r) => {
      setInviteResult(`✓ Invite sent. Token: ${r.token.slice(0, 8)}…`);
      setInviteEmail("");
      qc.invalidateQueries({ queryKey: ["members", org?.id] });
      setTimeout(() => setInviteResult(""), 5000);
    },
    onError: (e: Error) => setInviteResult(`✗ ${e.message}`),
  });

  if (isLoading) return <p className="text-sm text-gray-400">Loading…</p>;

  return (
    <div className="max-w-2xl">
      <h1 className="text-xl font-semibold mb-2">Team</h1>
      <p className="text-sm text-gray-500 mb-6">Manage members and roles for <strong>{org?.name}</strong>.</p>

      <div className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm mb-6">
        <p className="text-sm font-medium mb-3">Invite a team member</p>
        <div className="flex gap-2 flex-wrap">
          <input
            type="email"
            placeholder="colleague@company.com"
            value={inviteEmail}
            onChange={(e) => setInviteEmail(e.target.value)}
            className="flex-1 border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
          <select
            value={inviteRole}
            onChange={(e) => setInviteRole(e.target.value as OrgRole)}
            className="border border-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none"
          >
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
          <button
            onClick={() => inviteEmail && invite.mutate()}
            disabled={invite.isPending || !inviteEmail}
            className="text-sm bg-brand-500 hover:bg-brand-600 text-white px-3 py-1.5 rounded disabled:opacity-50"
          >
            Invite
          </button>
        </div>
        {inviteResult && (
          <p className={`text-xs mt-2 ${inviteResult.startsWith("✓") ? "text-green-600" : "text-red-600"}`}>
            {inviteResult}
          </p>
        )}
      </div>

      <div className="bg-white border border-gray-200 rounded-lg shadow-sm divide-y divide-gray-100">
        <div className="px-4 py-2 bg-gray-50 rounded-t-lg">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Members ({members.length})</p>
        </div>
        {members.map((m) => (
          <div key={m.id} className="px-4 py-3 flex items-center justify-between">
            <span className="text-sm text-gray-500 font-mono text-xs">{m.user_id}</span>
            <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
              m.role === "owner" ? "bg-brand-50 text-brand-700" :
              m.role === "admin" ? "bg-purple-50 text-purple-700" :
              m.role === "analyst" ? "bg-blue-50 text-blue-700" :
              "bg-gray-100 text-gray-600"
            }`}>
              {m.role}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

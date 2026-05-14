"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/store/auth";
import { orgApi } from "@/lib/api";
import { Sidebar } from "@/components/layout/Sidebar";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { token, org, setOrg } = useAuthStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted) return;
    if (!token) {
      router.replace("/login");
      return;
    }
    if (!org?.id) {
      orgApi.mine(token).then(setOrg).catch(() => router.replace("/login"));
    }
  }, [mounted, token, org?.id, setOrg, router]);

  if (!mounted) return null;
  if (!token) return null;
  if (!org?.id) return (
    <div className="flex h-screen items-center justify-center text-sm text-gray-400">
      Loading…
    </div>
  );

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 overflow-auto p-6">{children}</main>
    </div>
  );
}

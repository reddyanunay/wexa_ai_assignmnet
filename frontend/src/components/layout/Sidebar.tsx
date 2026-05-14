"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuthStore } from "@/store/auth";
import { authApi } from "@/lib/api";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/dashboards", label: "Dashboards", icon: "▦" },
  { href: "/events", label: "Event Stream", icon: "⚡" },
  { href: "/alerts", label: "Alerts", icon: "⚠" },
  { href: "/settings/api-keys", label: "API Keys", icon: "🔑" },
  { href: "/settings/csv-upload", label: "CSV Upload", icon: "📄" },
  { href: "/settings/team", label: "Team", icon: "👥" },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, org, clearAuth } = useAuthStore();

  async function handleLogout() {
    await authApi.logout().catch(() => {});
    clearAuth();
    router.push("/login");
  }

  return (
    <aside className="w-56 shrink-0 bg-white border-r border-gray-200 flex flex-col h-screen sticky top-0">
      <div className="px-5 py-4 border-b border-gray-100">
        <span className="font-bold text-brand-600 text-lg">Wexa</span>
        {org?.name && <p className="text-xs text-gray-400 mt-0.5 truncate">{org.name}</p>}
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {NAV.map(({ href, label, icon }) => (
          <Link
            key={href}
            href={href}
            className={cn(
              "flex items-center gap-2.5 px-3 py-2 rounded text-sm transition-colors",
              pathname.startsWith(href)
                ? "bg-brand-50 text-brand-700 font-medium"
                : "text-gray-600 hover:bg-gray-100"
            )}
          >
            <span className="text-base leading-none">{icon}</span>
            {label}
          </Link>
        ))}
      </nav>

      <div className="px-4 py-3 border-t border-gray-100">
        <p className="text-xs font-medium truncate">{user?.full_name}</p>
        <p className="text-xs text-gray-400 truncate">{user?.email}</p>
        <button
          onClick={handleLogout}
          className="mt-2 text-xs text-gray-500 hover:text-red-500 transition-colors"
        >
          Sign out
        </button>
      </div>
    </aside>
  );
}

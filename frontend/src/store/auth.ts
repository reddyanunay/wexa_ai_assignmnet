import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { User, Organization } from "@/types";

interface AuthState {
  token: string | null;
  user: User | null;
  org: Organization | null;
  setAuth: (token: string, user: User, org: Organization) => void;
  setOrg: (org: Organization) => void;
  clearAuth: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      org: null,
      setAuth: (token, user, org) => set({ token, user, org }),
      setOrg: (org) => set({ org }),
      clearAuth: () => set({ token: null, user: null, org: null }),
    }),
    { name: "wexa-auth" }
  )
);

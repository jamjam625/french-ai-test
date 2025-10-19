import { create } from "zustand";

interface UserProfile {
  id: number;
  email: string;
  full_name?: string | null;
  bio?: string | null;
}

interface AuthState {
  token: string | null;
  user: UserProfile | null;
  setCredentials: (token: string, user: UserProfile) => void;
  updateUser: (user: Partial<UserProfile>) => void;
  clear: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  setCredentials: (token, user) => set({ token, user }),
  updateUser: (user) =>
    set((state) => ({
      user: state.user ? { ...state.user, ...user } : (user as UserProfile)
    })),
  clear: () => set({ token: null, user: null })
}));

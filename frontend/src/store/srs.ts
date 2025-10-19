import { create } from "zustand";

import type { MemoCard } from "@/services/srs";
import { getToday, review } from "@/services/srs";

interface ReviewStats {
  reviewed: number;
  remaining: number;
}

interface SRSState {
  dueCards: MemoCard[];
  index: number;
  loading: boolean;
  stats: ReviewStats;
  fetchToday: () => Promise<void>;
  rate: (cardId: number, quality: number) => Promise<void>;
  nextCard: () => void;
}

const initialStats: ReviewStats = { reviewed: 0, remaining: 0 };

export const useSrsStore = create<SRSState>((set, get) => ({
  dueCards: [],
  index: 0,
  loading: false,
  stats: initialStats,
  fetchToday: async () => {
    set({ loading: true });
    try {
      const cards = await getToday();
      set({
        dueCards: cards,
        index: 0,
        stats: { reviewed: 0, remaining: cards.length },
        loading: false
      });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },
  rate: async (cardId, quality) => {
    set({ loading: true });
    try {
      await review(cardId, quality);
      set((state) => {
        const updatedCards = [...state.dueCards];
        if (state.index < updatedCards.length) {
          updatedCards.splice(state.index, 1);
        }
        const remaining = updatedCards.length;
        const reviewedCount = state.stats.reviewed + 1;
        const nextIndex = remaining === 0 ? 0 : Math.min(state.index, remaining - 1);

        return {
          dueCards: updatedCards,
          index: nextIndex,
          stats: { reviewed: reviewedCount, remaining },
          loading: false
        };
      });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },
  nextCard: () => {
    const state = get();
    if (state.dueCards.length === 0) {
      return;
    }
    const nextIndex = (state.index + 1) % state.dueCards.length;
    set({ index: nextIndex });
  }
}));

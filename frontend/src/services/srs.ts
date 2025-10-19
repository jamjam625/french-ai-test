import api from "@/lib/api";

export interface MemoCard {
  id: number;
  front: string;
  back: string;
  extra?: Record<string, unknown> | null;
  nextReview?: string | null;
}

interface RawMemoCard {
  id: number;
  prompt?: string;
  response?: string;
  front?: string;
  back?: string;
  extra?: Record<string, unknown> | null;
  next_review?: string | null;
  nextReview?: string | null;
  due?: string | null;
}

const normalizeCard = (card: RawMemoCard): MemoCard => ({
  id: card.id,
  front: card.front ?? card.prompt ?? "",
  back: card.back ?? card.response ?? "",
  extra: card.extra,
  nextReview: card.nextReview ?? card.next_review ?? card.due ?? null
});

export const getToday = async (): Promise<MemoCard[]> => {
  const { data } = await api.get<RawMemoCard[]>("/srs/today");
  return data.map(normalizeCard);
};

export interface ReviewResponse {
  card?: RawMemoCard;
  next_review?: string | null;
}

export const review = async (cardId: number, quality: number): Promise<MemoCard | null> => {
  const { data } = await api.post<ReviewResponse>("/srs/review", {
    card_id: cardId,
    quality
  });

  if (data?.card) {
    return normalizeCard(data.card);
  }

  return null;
};

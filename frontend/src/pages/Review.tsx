import { useCallback, useEffect, useMemo, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useSrsStore } from "@/store/srs";

export function ReviewPage() {
  const { dueCards, index, loading, stats, fetchToday, rate } = useSrsStore((state) => ({
    dueCards: state.dueCards,
    index: state.index,
    loading: state.loading,
    stats: state.stats,
    fetchToday: state.fetchToday,
    rate: state.rate
  }));
  const [showAnswer, setShowAnswer] = useState(false);
  const currentCard = dueCards[index];
  const total = useMemo(() => stats.reviewed + stats.remaining, [stats.reviewed, stats.remaining]);

  useEffect(() => {
    fetchToday().catch((error) => {
      console.error("Failed to load reviews", error);
    });
  }, [fetchToday]);

  useEffect(() => {
    setShowAnswer(false);
  }, [index, dueCards.length]);

  const handleQuality = useCallback(
    async (quality: number) => {
      if (!currentCard || loading) {
        return;
      }
      try {
        await rate(currentCard.id, quality);
        setShowAnswer(false);
      } catch (error) {
        console.error("Failed to submit review", error);
      }
    },
    [currentCard, loading, rate]
  );

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (loading) {
        return;
      }
      if (event.code === "Space") {
        event.preventDefault();
        setShowAnswer((prev) => !prev);
        return;
      }

      const qualityMap: Record<string, number> = {
        Digit1: 1,
        Digit2: 2,
        Digit3: 3,
        Digit4: 4,
        Numpad1: 1,
        Numpad2: 2,
        Numpad3: 3,
        Numpad4: 4
      };

      const quality = qualityMap[event.code];
      if (quality && currentCard) {
        event.preventDefault();
        void handleQuality(quality);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [currentCard, handleQuality, loading]);

  const progress = useMemo(() => {
    if (total === 0) {
      return 0;
    }
    return Math.round((stats.reviewed / total) * 100);
  }, [stats.reviewed, total]);

  const explanation = useMemo(() => {
    if (!currentCard?.extra || typeof currentCard.extra !== "object") {
      return null;
    }
    const extra = currentCard.extra as Record<string, unknown>;
    const value = extra["explanation"];
    return typeof value === "string" ? value : null;
  }, [currentCard]);

  return (
    <main className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-muted/10 px-4 py-10">
      <div className="w-full max-w-2xl">
        <Card className="border-border">
          <CardHeader className="space-y-4 text-center">
            <div>
              <p className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">Review Session</p>
              <CardTitle className="text-3xl">MemoLink Cards</CardTitle>
            </div>
            <div className="flex flex-col gap-2">
              <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                <div className="h-full bg-primary transition-all" style={{ width: `${progress}%` }} />
              </div>
              <p className="text-xs text-muted-foreground">
                Reviewed {stats.reviewed} / {total} • Remaining {stats.remaining}
              </p>
            </div>
          </CardHeader>
          <CardContent>
            {loading && total === 0 ? (
              <div className="flex h-40 items-center justify-center text-muted-foreground">Loading reviews…</div>
            ) : null}

            {!loading && !currentCard && total === 0 ? (
              <div className="flex flex-col items-center justify-center gap-4 py-12 text-center">
                <span className="text-4xl">🎉</span>
                <p className="text-lg font-semibold">All reviews done for today!</p>
                <p className="text-sm text-muted-foreground">Come back tomorrow for new practice prompts.</p>
              </div>
            ) : null}

            {!loading && currentCard ? (
              <div className="flex flex-col gap-6">
                <div className="rounded-lg bg-card/60 p-6 text-center shadow-sm">
                  <p className="text-lg font-medium text-muted-foreground">Prompt</p>
                  <p className="mt-2 text-2xl font-semibold leading-snug">{currentCard.front}</p>
                </div>

                <Button variant="outline" onClick={() => setShowAnswer((prev) => !prev)}>
                  {showAnswer ? "Hide Answer" : "Show Answer"}
                </Button>

                {showAnswer ? (
                  <div className="space-y-4 rounded-lg bg-muted p-6 text-left">
                    <div>
                      <p className="text-sm font-medium text-muted-foreground">Suggested phrasing</p>
                      <p className="mt-2 text-lg font-semibold leading-relaxed">{currentCard.back}</p>
                    </div>
                    {explanation ? (
                      <div>
                        <p className="text-sm font-medium text-muted-foreground">Explanation</p>
                        <p className="mt-1 text-sm leading-relaxed text-foreground/80">{explanation}</p>
                      </div>
                    ) : null}
                  </div>
                ) : null}

                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <Button disabled={!currentCard} variant="destructive" onClick={() => void handleQuality(1)}>
                    Again (1)
                  </Button>
                  <Button disabled={!currentCard} variant="secondary" onClick={() => void handleQuality(2)}>
                    Hard (2)
                  </Button>
                  <Button disabled={!currentCard} onClick={() => void handleQuality(3)}>
                    Good (3)
                  </Button>
                  <Button disabled={!currentCard} variant="default" onClick={() => void handleQuality(4)}>
                    Easy (4)
                  </Button>
                </div>
              </div>
            ) : null}
          </CardContent>
        </Card>
      </div>
    </main>
  );
}

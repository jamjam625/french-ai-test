import { FormEvent, useEffect, useState } from "react";

import api from "@/lib/api";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../ui/card";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { Label } from "../ui/label";

interface Session {
  id: number;
  topic: string;
  notes?: string | null;
  started_at: string;
  duration_minutes?: number | null;
}

interface SessionSummary {
  total_sessions: number;
  total_duration_minutes: number;
}

export function SessionsList() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [summary, setSummary] = useState<SessionSummary>({ total_sessions: 0, total_duration_minutes: 0 });
  const [topic, setTopic] = useState("");
  const [notes, setNotes] = useState("");
  const [durationMinutes, setDurationMinutes] = useState<number | "">("");
  const [status, setStatus] = useState<string | null>(null);

  const fetchSessions = async () => {
    const { data } = await api.get<Session[]>("/sessions/me");
    setSessions(data);
    const { data: summaryData } = await api.get<SessionSummary>("/sessions/summary");
    setSummary(summaryData);
  };

  useEffect(() => {
    fetchSessions().catch((err) => console.error(err));
  }, []);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    try {
      await api.post("/sessions", {
        topic,
        notes,
        duration_minutes: durationMinutes === "" ? undefined : Number(durationMinutes)
      });
      setTopic("");
      setNotes("");
      setDurationMinutes("");
      setStatus("Session added.");
      await fetchSessions();
    } catch (err) {
      console.error(err);
      setStatus("Unable to add session.");
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Log a learning session</CardTitle>
          <CardDescription>Keep track of your progress by logging new sessions.</CardDescription>
        </CardHeader>
        <CardContent>
          <form className="space-y-4" onSubmit={handleSubmit}>
            <div className="space-y-2">
              <Label htmlFor="topic">Topic</Label>
              <Input id="topic" value={topic} onChange={(event) => setTopic(event.target.value)} required />
            </div>
            <div className="space-y-2">
              <Label htmlFor="notes">Notes</Label>
              <textarea
                id="notes"
                value={notes}
                onChange={(event) => setNotes(event.target.value)}
                className="min-h-[100px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="duration">Duration (minutes)</Label>
              <Input
                id="duration"
                type="number"
                min={0}
                value={durationMinutes}
                onChange={(event) => setDurationMinutes(event.target.value === "" ? "" : Number(event.target.value))}
              />
            </div>
            {status ? <p className="text-sm text-muted-foreground">{status}</p> : null}
            <Button type="submit">Save session</Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Summary</CardTitle>
          <CardDescription>{summary.total_sessions} sessions logged</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">Total time: {Math.round(summary.total_duration_minutes)} minutes</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Recent sessions</CardTitle>
          <CardDescription>Your latest learning activity.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {sessions.length === 0 ? (
            <p className="text-sm text-muted-foreground">No sessions recorded yet.</p>
          ) : (
            sessions.map((session) => (
              <div key={session.id} className="rounded-md border p-4">
                <h3 className="text-base font-semibold">{session.topic}</h3>
                {session.duration_minutes ? (
                  <p className="text-sm text-muted-foreground">Duration: {session.duration_minutes} minutes</p>
                ) : null}
                {session.notes ? <p className="text-sm text-muted-foreground">{session.notes}</p> : null}
                <p className="text-xs text-muted-foreground">{new Date(session.started_at).toLocaleString()}</p>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}

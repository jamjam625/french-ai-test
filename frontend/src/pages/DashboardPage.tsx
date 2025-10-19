import { ProfileCard } from "@/components/dashboard/ProfileCard";
import { SessionsList } from "@/components/dashboard/SessionsList";

export function DashboardPage() {
  return (
    <div className="mx-auto flex w-full max-w-5xl flex-col gap-6 p-6">
      <div>
        <h1 className="text-3xl font-bold">Learning dashboard</h1>
        <p className="text-muted-foreground">Manage your learning profile and track ongoing sessions.</p>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <ProfileCard />
        </div>
        <div className="lg:col-span-1">
          <SessionsList />
        </div>
      </div>
    </div>
  );
}

import { DashboardViewer } from "./dashboard-viewer";

export default async function DashboardPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Performance Dashboard</h1>
      <p className="mb-8 text-sm" style={{ color: "var(--text-muted)" }}>
        Campaign performance metrics, KPI charts, and optimization insights.
      </p>
      <DashboardViewer projectId={id} />
    </div>
  );
}

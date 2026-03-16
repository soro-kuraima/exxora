import { StrategyViewer } from "./strategy-viewer";

export default async function StrategyPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Marketing Strategy</h1>
      <p className="mb-8 text-sm" style={{ color: "var(--text-muted)" }}>
        Audience segments, platform recommendations, and budget allocation from
        deep market research.
      </p>
      <StrategyViewer projectId={id} />
    </div>
  );
}

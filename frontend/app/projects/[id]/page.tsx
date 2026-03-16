import { PipelineProgress } from "@/components/pipeline-progress";

export default async function ProjectPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Campaign Pipeline</h1>
      <p className="mb-8 text-sm" style={{ color: "var(--text-muted)" }}>
        Tracking your AI-powered campaign generation
      </p>
      <PipelineProgress projectId={id} />
    </div>
  );
}

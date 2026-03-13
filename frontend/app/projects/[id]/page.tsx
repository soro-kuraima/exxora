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
      <p className="mb-8 text-gray-400">Project: {id}</p>
      <PipelineProgress projectId={id} />
    </div>
  );
}

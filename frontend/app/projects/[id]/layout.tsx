import { PipelineProvider } from "@/lib/pipeline-context";
import { ProjectNav } from "./project-nav";

export default async function ProjectLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <PipelineProvider projectId={id}>
      <div className="mx-auto max-w-7xl px-6 py-8">
        <ProjectNav projectId={id} />
        <div className="animate-fade-in-up">{children}</div>
      </div>
    </PipelineProvider>
  );
}

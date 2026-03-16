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
      <ProjectNav projectId={id} />
      <div className="animate-fade-in-up">{children}</div>
    </PipelineProvider>
  );
}

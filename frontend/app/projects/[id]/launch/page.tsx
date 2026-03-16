import { LaunchViewer } from "./launch-viewer";

export default async function LaunchPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Campaign Launch</h1>
      <p className="mb-8 text-sm" style={{ color: "var(--text-muted)" }}>
        Campaign deployment status across Google Ads, Meta, LinkedIn, and X.
      </p>
      <LaunchViewer projectId={id} />
    </div>
  );
}

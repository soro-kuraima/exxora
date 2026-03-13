export default async function BrandDnaPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Brand DNA</h1>
      <p className="mb-8 text-gray-400">Project: {id}</p>
      {/* BrandDnaViewer component will be wired in Phase 4 */}
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Brand DNA analysis will appear here after pipeline completes.
      </div>
    </div>
  );
}

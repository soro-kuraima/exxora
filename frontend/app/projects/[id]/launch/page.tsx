export default async function LaunchPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Campaign Launch</h1>
      <p className="mb-8 text-gray-400">Project: {id}</p>
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Campaign launch status across platforms will appear here.
      </div>
    </div>
  );
}

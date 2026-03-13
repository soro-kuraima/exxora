export default async function StrategyPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Marketing Strategy</h1>
      <p className="mb-8 text-gray-400">Project: {id}</p>
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Market research and strategy will appear here after pipeline completes.
      </div>
    </div>
  );
}

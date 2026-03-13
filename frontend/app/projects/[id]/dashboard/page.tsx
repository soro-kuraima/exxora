export default async function DashboardPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Performance Dashboard</h1>
      <p className="mb-8 text-gray-400">Project: {id}</p>
      {/* CampaignDashboard component wired in Phase 3 */}
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Campaign performance metrics and insights will appear here.
      </div>
    </div>
  );
}

export default async function CampaignKitPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Campaign Kit</h1>
      <p className="mb-8 text-gray-400">Project: {id}</p>
      {/* AssetGallery, InterleavedContent, and VideoPlayer components wired in Phase 2 */}
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        Generated creative assets (posts, ads, videos, brand story) will appear
        here.
      </div>
    </div>
  );
}

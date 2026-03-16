import { CampaignKitViewer } from "./campaign-kit-viewer";

export default async function CampaignKitPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Campaign Kit</h1>
      <p className="mb-8 text-gray-400">
        Generated creative assets — social posts, ad creatives, video ads, and
        brand story.
      </p>
      <CampaignKitViewer projectId={id} />
    </div>
  );
}

import { CampaignKitViewer } from "./campaign-kit-viewer";
import { DownloadKitButton } from "./download-kit-button";

export default async function CampaignKitPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <div className="mb-8 flex items-start justify-between">
        <div>
          <h1 className="mb-2 text-3xl font-bold">Campaign Kit</h1>
          <p className="text-sm" style={{ color: "var(--text-muted)" }}>
            Generated creative assets — social posts, ad creatives, video ads, and
            brand story.
          </p>
        </div>
        <DownloadKitButton projectId={id} />
      </div>
      <CampaignKitViewer projectId={id} />
    </div>
  );
}

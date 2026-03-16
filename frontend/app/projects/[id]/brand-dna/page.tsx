import { BrandDnaViewer } from "./brand-dna-viewer";

export default async function BrandDnaPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div>
      <h1 className="mb-2 text-3xl font-bold">Brand DNA</h1>
      <p className="mb-8 text-sm" style={{ color: "var(--text-muted)" }}>
        Brand identity extracted from your website — values, tone, products, and
        competitive positioning.
      </p>
      <BrandDnaViewer projectId={id} />
    </div>
  );
}

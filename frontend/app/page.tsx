import { UrlInputForm } from "@/components/url-input-form";

export default function HomePage() {
  return (
    <div className="flex min-h-[70vh] flex-col items-center justify-center">
      <div className="mb-12 text-center">
        <h1 className="mb-4 text-5xl font-bold tracking-tight">
          AI-Powered{" "}
          <span style={{ color: "var(--accent-primary)" }}>Performance Marketing</span>
        </h1>
        <p className="mx-auto max-w-2xl text-lg" style={{ color: "var(--text-secondary)" }}>
          Enter your website URL and let our AI agents analyze your brand,
          research your market, and generate a complete campaign kit — with
          creative assets, ad copy, and video content.
        </p>
      </div>
      <UrlInputForm />
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { getBrandDna, ApiError } from "@/lib/api";
import type { BrandDNA } from "@/lib/types";

export function BrandDnaViewer({ projectId }: { projectId: string }) {
  const [data, setData] = useState<BrandDNA | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await getBrandDna(projectId);
        setData(res.brand_dna);
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError("Brand DNA not yet available. Run the pipeline first.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load brand DNA");
        }
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [projectId]);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-64 animate-shimmer rounded" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-32 animate-shimmer rounded-xl" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div
        className="rounded-xl p-6 text-center"
        style={{
          backgroundColor: "color-mix(in srgb, var(--error) 8%, var(--bg-secondary))",
          border: "1px solid color-mix(in srgb, var(--error) 25%, transparent)",
          color: "var(--error)",
        }}
      >
        {error}
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="space-y-8">
      {/* Brand header */}
      <div
        className="rounded-xl p-6"
        style={{
          backgroundColor: "var(--bg-secondary)",
          border: "1px solid var(--border-primary)",
        }}
      >
        <h2 className="text-2xl font-bold">{data.brand_name}</h2>
        {data.tagline && (
          <p className="mt-1 text-lg" style={{ color: "var(--text-secondary)" }}>
            {data.tagline}
          </p>
        )}
        {data.industry && (
          <span
            className="mt-3 inline-block rounded-full px-3 py-1 text-xs font-medium"
            style={{
              backgroundColor: "var(--accent-glow-strong)",
              color: "var(--accent-primary)",
            }}
          >
            {data.industry}
          </span>
        )}
      </div>

      {/* Product / Site Images */}
      {(data.image_urls?.length ?? 0) > 0 && (
        <Section title="From Your Website">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
            {data.image_urls.slice(0, 8).map((url, i) => (
              <SiteImage key={i} src={url} index={i} />
            ))}
          </div>
        </Section>
      )}

      {/* Mission & Tone */}
      <div className="grid gap-4 sm:grid-cols-2">
        {data.mission && (
          <Card label="Mission">
            <p style={{ color: "var(--text-secondary)" }}>{data.mission}</p>
          </Card>
        )}
        <Card label="Tone of Voice">
          <p style={{ color: "var(--text-secondary)" }}>{data.tone_of_voice}</p>
        </Card>
      </div>

      {/* Values */}
      {(data.values?.length ?? 0) > 0 && (
        <Section title="Brand Values">
          <div className="flex flex-wrap gap-2">
            {data.values.map((v, i) => (
              <span
                key={i}
                className="rounded-full px-3 py-1 text-sm"
                style={{
                  backgroundColor: "var(--accent-glow-strong)",
                  color: "var(--accent-primary)",
                }}
              >
                {v}
              </span>
            ))}
          </div>
        </Section>
      )}

      {/* USPs */}
      {(data.unique_selling_propositions?.length ?? 0) > 0 && (
        <Section title="Unique Selling Propositions">
          <ul className="space-y-2">
            {data.unique_selling_propositions.map((usp, i) => (
              <li key={i} className="flex items-start gap-2" style={{ color: "var(--text-secondary)" }}>
                <span
                  className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full"
                  style={{ backgroundColor: "var(--accent-primary)" }}
                />
                {usp}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* Color palette */}
      {(data.color_palette?.length ?? 0) > 0 && (
        <Section title="Color Palette">
          <div className="flex flex-wrap gap-3">
            {data.color_palette.map((color, i) => (
              <div
                key={i}
                className="flex items-center gap-2 rounded-lg px-3 py-2"
                style={{
                  backgroundColor: "var(--bg-tertiary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                <div className="h-6 w-6 rounded" style={{ backgroundColor: color }} />
                <span className="text-sm" style={{ color: "var(--text-secondary)" }}>{color}</span>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Products */}
      {(data.products?.length ?? 0) > 0 && (
        <Section title="Products">
          <div className="grid gap-4 sm:grid-cols-2">
            {data.products.map((product, i) => (
              <div
                key={i}
                className="overflow-hidden rounded-xl"
                style={{
                  backgroundColor: "var(--bg-tertiary)",
                  border: "1px solid var(--border-primary)",
                }}
              >
                {product.image_url && (
                  <ProductImage src={product.image_url} alt={product.name} />
                )}
                <div className="p-4">
                  <div className="flex items-start justify-between">
                    <h4 className="font-medium">{product.name}</h4>
                    {product.price && (
                      <span className="text-sm" style={{ color: "var(--success)" }}>
                        {product.price}
                      </span>
                    )}
                  </div>
                  <p className="mt-1 text-sm" style={{ color: "var(--text-muted)" }}>
                    {product.description}
                  </p>
                  {(product.features?.length ?? 0) > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {product.features.map((f, j) => (
                        <span
                          key={j}
                          className="rounded px-2 py-0.5 text-xs"
                          style={{
                            backgroundColor: "var(--bg-secondary)",
                            color: "var(--text-muted)",
                          }}
                        >
                          {f}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Target audience */}
      {(data.target_audience_signals?.length ?? 0) > 0 && (
        <Section title="Target Audience Signals">
          <div className="flex flex-wrap gap-2">
            {data.target_audience_signals.map((signal, i) => (
              <span
                key={i}
                className="rounded-full px-3 py-1 text-sm"
                style={{
                  backgroundColor: "color-mix(in srgb, var(--warning) 15%, transparent)",
                  color: "var(--warning)",
                }}
              >
                {signal}
              </span>
            ))}
          </div>
        </Section>
      )}

      {/* Competitors */}
      {(data.competitors?.length ?? 0) > 0 && (
        <Section title="Competitors">
          <div className="flex flex-wrap gap-2">
            {data.competitors.map((c, i) => (
              <span
                key={i}
                className="rounded-full px-3 py-1 text-sm"
                style={{
                  border: "1px solid var(--border-secondary)",
                  color: "var(--text-muted)",
                }}
              >
                {c}
              </span>
            ))}
          </div>
        </Section>
      )}
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div
      className="rounded-xl p-5"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
      }}
    >
      <h3 className="mb-3 text-sm font-medium" style={{ color: "var(--text-muted)" }}>
        {title}
      </h3>
      {children}
    </div>
  );
}

function Card({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div
      className="rounded-xl p-5"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
      }}
    >
      <h3 className="mb-2 text-sm font-medium" style={{ color: "var(--text-muted)" }}>
        {label}
      </h3>
      {children}
    </div>
  );
}

function SiteImage({ src, index }: { src: string; index: number }) {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);

  if (error) return null;

  return (
    <div className="relative aspect-square overflow-hidden rounded-xl" style={{ backgroundColor: "var(--bg-tertiary)" }}>
      {!loaded && <div className="absolute inset-0 animate-shimmer" />}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={src}
        alt={`Site image ${index + 1}`}
        className={`h-full w-full object-cover transition-opacity duration-500 ${loaded ? "opacity-100" : "opacity-0"}`}
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
      />
    </div>
  );
}

function ProductImage({ src, alt }: { src: string; alt: string }) {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);

  if (error) return null;

  return (
    <div className="relative aspect-video overflow-hidden" style={{ backgroundColor: "var(--bg-elevated)" }}>
      {!loaded && <div className="absolute inset-0 animate-shimmer" />}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={src}
        alt={alt}
        className={`h-full w-full object-cover transition-opacity duration-500 ${loaded ? "opacity-100" : "opacity-0"}`}
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
      />
    </div>
  );
}

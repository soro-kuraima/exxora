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
        <div className="h-8 w-64 animate-pulse rounded bg-gray-800" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-32 animate-pulse rounded-lg border border-gray-800 bg-gray-900" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-500/30 bg-red-500/5 p-6 text-center text-red-400">
        {error}
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="space-y-8">
      {/* Brand header */}
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-6">
        <h2 className="text-2xl font-bold">{data.brand_name}</h2>
        {data.tagline && <p className="mt-1 text-lg text-gray-400">{data.tagline}</p>}
        {data.industry && (
          <span className="mt-3 inline-block rounded-full bg-blue-500/20 px-3 py-1 text-xs font-medium text-blue-400">
            {data.industry}
          </span>
        )}
      </div>

      {/* Mission & Tone */}
      <div className="grid gap-4 sm:grid-cols-2">
        {data.mission && (
          <div className="rounded-lg border border-gray-800 bg-gray-900 p-5">
            <h3 className="mb-2 text-sm font-medium text-gray-400">Mission</h3>
            <p className="text-gray-200">{data.mission}</p>
          </div>
        )}
        <div className="rounded-lg border border-gray-800 bg-gray-900 p-5">
          <h3 className="mb-2 text-sm font-medium text-gray-400">Tone of Voice</h3>
          <p className="text-gray-200">{data.tone_of_voice}</p>
        </div>
      </div>

      {/* Values */}
      {(data.values?.length ?? 0) > 0 && (
        <Section title="Brand Values">
          <div className="flex flex-wrap gap-2">
            {data.values.map((v, i) => (
              <span key={i} className="rounded-full bg-purple-500/20 px-3 py-1 text-sm text-purple-300">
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
              <li key={i} className="flex items-start gap-2 text-gray-300">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-green-400" />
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
              <div key={i} className="flex items-center gap-2 rounded-lg border border-gray-800 bg-gray-900 px-3 py-2">
                <div className="h-6 w-6 rounded" style={{ backgroundColor: color }} />
                <span className="text-sm text-gray-300">{color}</span>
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
              <div key={i} className="rounded-lg border border-gray-800 bg-gray-900 p-4">
                <div className="flex items-start justify-between">
                  <h4 className="font-medium">{product.name}</h4>
                  {product.price && (
                    <span className="text-sm text-green-400">{product.price}</span>
                  )}
                </div>
                <p className="mt-1 text-sm text-gray-400">{product.description}</p>
                {(product.features?.length ?? 0) > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {product.features.map((f, j) => (
                      <span key={j} className="rounded bg-gray-800 px-2 py-0.5 text-xs text-gray-400">
                        {f}
                      </span>
                    ))}
                  </div>
                )}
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
              <span key={i} className="rounded-full bg-amber-500/20 px-3 py-1 text-sm text-amber-300">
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
              <span key={i} className="rounded-full border border-gray-700 px-3 py-1 text-sm text-gray-400">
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
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-5">
      <h3 className="mb-3 text-sm font-medium text-gray-400">{title}</h3>
      {children}
    </div>
  );
}

"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createProject, ApiError } from "@/lib/api";

function isValidUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
}

export function UrlInputForm() {
  const router = useRouter();
  const [websiteUrl, setWebsiteUrl] = useState("");
  const [productUrls, setProductUrls] = useState<string[]>([]);
  const [newProductUrl, setNewProductUrl] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function addProductUrl() {
    const trimmed = newProductUrl.trim();
    if (!trimmed) return;
    if (productUrls.length >= 5) {
      setError("Maximum 5 product pages allowed");
      return;
    }
    if (!isValidUrl(trimmed)) {
      setError("Please enter a valid URL starting with http:// or https://");
      return;
    }
    setProductUrls([...productUrls, trimmed]);
    setNewProductUrl("");
    setError(null);
  }

  function removeProductUrl(index: number) {
    setProductUrls(productUrls.filter((_, i) => i !== index));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    const trimmedUrl = websiteUrl.trim();
    if (!trimmedUrl) {
      setError("Please enter your website URL");
      return;
    }
    if (!isValidUrl(trimmedUrl)) {
      setError("Please enter a valid URL starting with http:// or https://");
      return;
    }

    setIsSubmitting(true);

    try {
      const data = await createProject({
        website_url: trimmedUrl,
        product_urls: productUrls,
      });
      router.push(`/projects/${data.project_id}`);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(`Failed to start analysis (${err.status}). Please try again.`);
      } else {
        setError("Failed to start analysis. Please try again.");
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-xl space-y-6">
      <div>
        <label
          htmlFor="website-url"
          className="mb-2 block text-sm font-medium"
          style={{ color: "var(--text-secondary)" }}
        >
          Website URL
        </label>
        <input
          id="website-url"
          type="url"
          value={websiteUrl}
          onChange={(e) => setWebsiteUrl(e.target.value)}
          placeholder="https://your-website.com"
          className="w-full rounded-xl px-4 py-3 transition-all duration-200 focus:outline-none focus:ring-2"
          style={{
            backgroundColor: "var(--bg-input)",
            border: "1px solid var(--border-primary)",
            color: "var(--text-primary)",
            // @ts-expect-error CSS custom property
            "--tw-ring-color": "var(--accent-primary)",
          }}
          required
        />
      </div>

      <div>
        <label
          className="mb-2 block text-sm font-medium"
          style={{ color: "var(--text-secondary)" }}
        >
          Product Pages (optional, up to 5)
        </label>
        <div className="flex gap-2">
          <input
            type="url"
            value={newProductUrl}
            onChange={(e) => setNewProductUrl(e.target.value)}
            placeholder="https://your-website.com/product"
            className="flex-1 rounded-xl px-4 py-2 transition-all duration-200 focus:outline-none focus:ring-2"
            style={{
              backgroundColor: "var(--bg-input)",
              border: "1px solid var(--border-primary)",
              color: "var(--text-primary)",
              // @ts-expect-error CSS custom property
              "--tw-ring-color": "var(--accent-primary)",
            }}
          />
          <button
            type="button"
            onClick={addProductUrl}
            disabled={productUrls.length >= 5}
            className="rounded-xl px-4 py-2 text-sm font-medium transition-colors disabled:opacity-50"
            style={{
              backgroundColor: "var(--bg-tertiary)",
              color: "var(--text-secondary)",
            }}
          >
            Add
          </button>
        </div>
        {productUrls.length > 0 && (
          <ul className="mt-3 space-y-2">
            {productUrls.map((url, i) => (
              <li
                key={i}
                className="flex items-center justify-between rounded-lg px-3 py-2 text-sm"
                style={{ backgroundColor: "var(--bg-tertiary)" }}
              >
                <span className="truncate" style={{ color: "var(--text-secondary)" }}>
                  {url}
                </span>
                <button
                  type="button"
                  onClick={() => removeProductUrl(i)}
                  className="ml-2 transition-colors"
                  style={{ color: "var(--text-muted)" }}
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {error && (
        <p className="text-sm" style={{ color: "var(--error)" }}>
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full rounded-xl px-6 py-3 font-medium transition-all duration-300 disabled:opacity-50"
        style={{
          background: "linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))",
          color: "var(--bg-primary)",
          boxShadow: "0 4px 20px var(--accent-glow-strong)",
        }}
      >
        {isSubmitting ? "Starting Analysis..." : "Analyze & Generate Campaign"}
      </button>
    </form>
  );
}

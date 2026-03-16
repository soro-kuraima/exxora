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
          className="mb-2 block text-sm font-medium text-gray-300"
        >
          Website URL
        </label>
        <input
          id="website-url"
          type="url"
          value={websiteUrl}
          onChange={(e) => setWebsiteUrl(e.target.value)}
          placeholder="https://your-website.com"
          className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-3 text-white placeholder-gray-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          required
        />
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium text-gray-300">
          Product Pages (optional, up to 5)
        </label>
        <div className="flex gap-2">
          <input
            type="url"
            value={newProductUrl}
            onChange={(e) => setNewProductUrl(e.target.value)}
            placeholder="https://your-website.com/product"
            className="flex-1 rounded-lg border border-gray-700 bg-gray-900 px-4 py-2 text-white placeholder-gray-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
          <button
            type="button"
            onClick={addProductUrl}
            disabled={productUrls.length >= 5}
            className="rounded-lg bg-gray-800 px-4 py-2 text-sm font-medium text-gray-300 hover:bg-gray-700 disabled:opacity-50"
          >
            Add
          </button>
        </div>
        {productUrls.length > 0 && (
          <ul className="mt-3 space-y-2">
            {productUrls.map((url, i) => (
              <li
                key={i}
                className="flex items-center justify-between rounded-md bg-gray-900 px-3 py-2 text-sm"
              >
                <span className="truncate text-gray-300">{url}</span>
                <button
                  type="button"
                  onClick={() => removeProductUrl(i)}
                  className="ml-2 text-gray-500 hover:text-red-400"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {error && <p className="text-sm text-red-400">{error}</p>}

      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full rounded-lg bg-blue-600 px-6 py-3 font-medium text-white hover:bg-blue-500 disabled:opacity-50"
      >
        {isSubmitting ? "Starting Analysis..." : "Analyze & Generate Campaign"}
      </button>
    </form>
  );
}

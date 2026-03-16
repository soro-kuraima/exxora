"use client";

import { useState } from "react";
import type { StoryPart } from "@/lib/types";

interface InterleavedContentProps {
  parts: StoryPart[];
  projectId: string;
  brandName?: string;
}

function StoryImage({
  artifact,
  projectId,
  index,
}: {
  artifact: string;
  projectId: string;
  index: number;
}) {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);
  const imageUrl = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/assets/${projectId}/${artifact}`;

  if (error) {
    return (
      <div className="flex aspect-[16/10] items-center justify-center rounded-xl bg-gray-900 text-gray-600">
        Failed to load image
      </div>
    );
  }

  return (
    <figure className="overflow-hidden rounded-xl">
      {!loaded && (
        <div className="aspect-[16/10] animate-pulse rounded-xl bg-gray-800" />
      )}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={imageUrl}
        alt={`Brand story visual ${index + 1}`}
        className={`h-auto w-full object-cover transition-opacity duration-500 ${loaded ? "opacity-100" : "h-0 opacity-0"}`}
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
      />
    </figure>
  );
}

export function InterleavedContent({
  parts,
  projectId,
  brandName,
}: InterleavedContentProps) {
  if (parts.length === 0) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        No brand story content available yet.
      </div>
    );
  }

  let isFirstText = true;

  return (
    <article className="mx-auto max-w-3xl">
      {brandName && (
        <header className="mb-10 border-b border-gray-800 pb-6">
          <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">
            {brandName} — Brand Story
          </h2>
        </header>
      )}

      <div className="space-y-8">
        {parts.map((part, i) => {
          if (part.type === "text" && part.content) {
            const showDropCap = isFirstText;
            if (isFirstText) isFirstText = false;

            return (
              <p
                key={i}
                className={`text-lg leading-relaxed text-gray-300 ${showDropCap ? "first-letter:float-left first-letter:mr-3 first-letter:text-5xl first-letter:font-bold first-letter:leading-none first-letter:text-white" : ""}`}
              >
                {part.content}
              </p>
            );
          }
          if (part.type === "image" && part.artifact) {
            return (
              <StoryImage
                key={i}
                artifact={part.artifact}
                projectId={projectId}
                index={i}
              />
            );
          }
          return null;
        })}
      </div>
    </article>
  );
}

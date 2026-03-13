"use client";

interface StoryPart {
  type: "text" | "image";
  content?: string;
  artifact?: string;
}

interface InterleavedContentProps {
  parts: StoryPart[];
  projectId: string;
}

export function InterleavedContent({
  parts,
  projectId,
}: InterleavedContentProps) {
  if (parts.length === 0) {
    return (
      <div className="rounded-lg border border-gray-800 p-8 text-center text-gray-500">
        No brand story content available yet.
      </div>
    );
  }

  return (
    <article className="mx-auto max-w-3xl space-y-8">
      {parts.map((part, i) => {
        if (part.type === "text" && part.content) {
          return (
            <p key={i} className="text-lg leading-relaxed text-gray-300">
              {part.content}
            </p>
          );
        }
        if (part.type === "image" && part.artifact) {
          const imageUrl = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/assets/${projectId}/${part.artifact}`;
          return (
            <figure key={i} className="overflow-hidden rounded-xl">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={imageUrl}
                alt={`Brand story visual ${i + 1}`}
                className="h-auto w-full object-cover"
              />
            </figure>
          );
        }
        return null;
      })}
    </article>
  );
}

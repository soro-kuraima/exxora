"use client";

interface VideoPlayerProps {
  videoUrl: string | null;
  script: string | null;
  brandName: string;
}

export function VideoPlayer({ videoUrl, script, brandName }: VideoPlayerProps) {
  if (!videoUrl) {
    return (
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-8 text-center text-gray-500">
        Video ad not available. Video generation may still be in progress.
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-gray-800">
      <video
        controls
        className="aspect-video w-full bg-black"
        poster=""
      >
        <source src={videoUrl} type="video/mp4" />
        Your browser does not support video playback.
      </video>
      {script && (
        <div className="border-t border-gray-800 bg-gray-900 p-4">
          <h4 className="mb-1 text-sm font-medium text-gray-300">
            {brandName} — Video Ad Script
          </h4>
          <p className="text-sm text-gray-400">{script}</p>
        </div>
      )}
    </div>
  );
}

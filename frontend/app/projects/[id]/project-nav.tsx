"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { usePipelineState } from "@/lib/pipeline-context";

const NAV_ITEMS = [
  { label: "Pipeline", href: "", requiredStage: null },
  { label: "Brand DNA", href: "/brand-dna", requiredStage: "brand_dna" as const },
  { label: "Strategy", href: "/strategy", requiredStage: "market_research" as const },
  { label: "Campaign Kit", href: "/campaign-kit", requiredStage: "campaign_kit" as const },
  { label: "Launch", href: "/launch", requiredStage: "campaign_launch" as const },
  { label: "Dashboard", href: "/dashboard", requiredStage: "campaign_monitor" as const },
];

export function ProjectNav({ projectId }: { projectId: string }) {
  const pathname = usePathname();
  const basePath = `/projects/${projectId}`;
  const { stages } = usePipelineState();

  return (
    <nav
      className="mb-8 flex gap-1 overflow-x-auto rounded-xl p-1"
      style={{
        backgroundColor: "var(--bg-secondary)",
        border: "1px solid var(--border-primary)",
      }}
    >
      {NAV_ITEMS.map((item) => {
        const fullPath = `${basePath}${item.href}`;
        const isActive =
          item.href === ""
            ? pathname === basePath
            : pathname.startsWith(fullPath);

        const isLocked =
          item.requiredStage !== null &&
          stages[item.requiredStage] !== "complete";

        if (isLocked) {
          return (
            <span
              key={item.href}
              className="flex cursor-not-allowed items-center gap-1.5 whitespace-nowrap rounded-lg px-4 py-2 text-sm font-medium opacity-40"
              style={{ color: "var(--text-muted)" }}
              title={`Available after ${item.label} stage completes`}
            >
              <svg className="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
              </svg>
              {item.label}
            </span>
          );
        }

        return (
          <Link
            key={item.href}
            href={fullPath}
            className="whitespace-nowrap rounded-lg px-4 py-2 text-sm font-medium transition-all duration-300"
            style={{
              backgroundColor: isActive ? "var(--accent-glow-strong)" : "transparent",
              color: isActive ? "var(--accent-primary)" : "var(--text-muted)",
              boxShadow: isActive ? "0 0 12px var(--accent-glow)" : "none",
            }}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}

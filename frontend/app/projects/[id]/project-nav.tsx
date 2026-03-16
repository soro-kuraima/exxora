"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { label: "Pipeline", href: "" },
  { label: "Brand DNA", href: "/brand-dna" },
  { label: "Strategy", href: "/strategy" },
  { label: "Campaign Kit", href: "/campaign-kit" },
  { label: "Launch", href: "/launch" },
  { label: "Dashboard", href: "/dashboard" },
];

export function ProjectNav({ projectId }: { projectId: string }) {
  const pathname = usePathname();
  const basePath = `/projects/${projectId}`;

  return (
    <nav className="mb-8 flex gap-1 overflow-x-auto rounded-lg border border-gray-800 bg-gray-900 p-1">
      {NAV_ITEMS.map((item) => {
        const fullPath = `${basePath}${item.href}`;
        const isActive =
          item.href === ""
            ? pathname === basePath
            : pathname.startsWith(fullPath);

        return (
          <Link
            key={item.href}
            href={fullPath}
            className={`whitespace-nowrap rounded-md px-4 py-2 text-sm font-medium transition-colors ${
              isActive
                ? "bg-blue-600 text-white"
                : "text-gray-400 hover:bg-gray-800 hover:text-gray-200"
            }`}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}

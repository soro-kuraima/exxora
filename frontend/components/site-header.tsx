"use client";

import { useTheme, ThemeToggle } from "@/components/theme-provider";

export function SiteHeader() {
  const { theme } = useTheme();

  return (
    <header className="glass fixed left-0 right-0 top-0 z-50 px-6 py-3">
      <nav className="mx-auto flex max-w-7xl items-center justify-between">
        <a href="/" className="flex items-center">
          <img
            src={theme === "dark" ? "/logos/logo-dark.jpeg" : "/logos/logo-light.jpeg"}
            alt="Exxora"
            className="h-9 rounded-md"
          />
        </a>
        <div className="flex items-center gap-4">
          <span className="hidden text-sm sm:inline" style={{ color: "var(--text-muted)" }}>
            AI Performance Marketing
          </span>
          <ThemeToggle />
        </div>
      </nav>
    </header>
  );
}

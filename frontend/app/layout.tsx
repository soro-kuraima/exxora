import type { Metadata } from "next";
import "./globals.css";
import { ThemeProvider, ThemeToggle } from "@/components/theme-provider";

export const metadata: Metadata = {
  title: "Exxora — AI Performance Marketing",
  description:
    "Create, launch, and review marketing campaigns powered by AI agents",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen antialiased" style={{ backgroundColor: "var(--bg-primary)", color: "var(--text-primary)" }}>
        <ThemeProvider>
          <header
            className="px-6 py-4"
            style={{ borderBottom: "1px solid var(--border-primary)" }}
          >
            <nav className="mx-auto flex max-w-7xl items-center justify-between">
              <a href="/" className="flex items-center gap-2.5 text-xl font-bold tracking-tight">
                <span
                  className="flex h-8 w-8 items-center justify-center rounded-lg text-sm font-black"
                  style={{
                    backgroundColor: "var(--accent-glow-strong)",
                    color: "var(--accent-primary)",
                  }}
                >
                  E
                </span>
                <span>Exxora</span>
              </a>
              <div className="flex items-center gap-4">
                <span className="text-sm" style={{ color: "var(--text-muted)" }}>
                  AI Performance Marketing
                </span>
                <ThemeToggle />
              </div>
            </nav>
          </header>
          <main className="mx-auto max-w-7xl px-6 py-8">{children}</main>
        </ThemeProvider>
      </body>
    </html>
  );
}

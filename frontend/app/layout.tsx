import type { Metadata } from "next";
import "./globals.css";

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
    <html lang="en">
      <body className="min-h-screen bg-gray-950 text-white antialiased">
        <header className="border-b border-gray-800 px-6 py-4">
          <nav className="mx-auto flex max-w-7xl items-center justify-between">
            <a href="/" className="text-xl font-bold tracking-tight">
              Exxora
            </a>
            <span className="text-sm text-gray-400">
              AI Performance Marketing
            </span>
          </nav>
        </header>
        <main className="mx-auto max-w-7xl px-6 py-8">{children}</main>
      </body>
    </html>
  );
}

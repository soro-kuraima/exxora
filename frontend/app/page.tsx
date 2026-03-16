"use client";

import { useRef } from "react";
import { motion, useInView } from "motion/react";
import dynamic from "next/dynamic";
import { UrlInputForm } from "@/components/url-input-form";

const AnimatedBackground = dynamic(
  () =>
    import("@/components/animated-background").then(
      (mod) => mod.AnimatedBackground,
    ),
  { ssr: false },
);

const PIPELINE_STEPS = [
  {
    icon: "🧬",
    title: "Brand DNA",
    description: "AI crawls your site and extracts your brand identity, voice, colors, and values.",
  },
  {
    icon: "🔍",
    title: "Market Research",
    description: "Deep research pipeline analyzes competitors, audiences, and market positioning.",
  },
  {
    icon: "🎨",
    title: "Campaign Kit",
    description: "Generates social posts, ad creatives, brand stories with AI-generated images.",
  },
  {
    icon: "🚀",
    title: "Campaign Launch",
    description: "Deploys campaigns across Google, Meta, LinkedIn, and X with one click.",
  },
  {
    icon: "📊",
    title: "Performance Monitor",
    description: "Tracks KPIs, provides insights, and suggests real-time optimizations.",
  },
];

const FEATURES = [
  {
    title: "Multimodal AI",
    description: "Text, images, and video generated in a single pipeline by Gemini.",
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <rect x="2" y="2" width="20" height="20" rx="3" />
        <circle cx="8.5" cy="8.5" r="1.5" />
        <path d="M21 15l-5-5L5 21" />
      </svg>
    ),
  },
  {
    title: "5-Agent Pipeline",
    description: "Five specialized AI agents work in sequence to build your complete campaign.",
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 2L2 7l10 5 10-5-10-5z" />
        <path d="M2 17l10 5 10-5" />
        <path d="M2 12l10 5 10-5" />
      </svg>
    ),
  },
  {
    title: "Cross-Platform",
    description: "Launch on Google, Meta, LinkedIn, and X from a single dashboard.",
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10" />
        <path d="M2 12h20" />
        <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
      </svg>
    ),
  },
];

function AnimatedSection({ children, className, delay = 0 }: { children: React.ReactNode; className?: string; delay?: number }) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-80px" });

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 30 }}
      animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 30 }}
      transition={{ duration: 0.7, ease: [0.25, 0.46, 0.45, 0.94], delay }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

export default function HomePage() {
  return (
    <div className="relative">
      <AnimatedBackground />

      {/* ===== Hero Section ===== */}
      <section className="hero-gradient relative flex min-h-[85vh] flex-col items-center justify-center px-6 pt-12">
        {/* Decorative glow ring */}
        <div
          className="pointer-events-none absolute left-1/2 top-1/3 -z-[1] h-[500px] w-[500px] -translate-x-1/2 -translate-y-1/2 rounded-full opacity-30"
          style={{
            background: "radial-gradient(circle, var(--accent-glow-strong) 0%, transparent 70%)",
            animation: "glow-ring 4s ease-in-out infinite",
          }}
        />

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, ease: [0.25, 0.46, 0.45, 0.94] }}
          className="mb-6 text-center"
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="glass clay mb-8 inline-flex items-center gap-3 px-5 py-2 text-sm font-medium"
            style={{ color: "var(--text-accent)" }}
          >
            <img
              src="/logos/logo-icon.jpeg"
              alt=""
              className="h-5 w-5 rounded-full"
              style={{ boxShadow: "0 0 8px var(--accent-primary)" }}
            />
            Powered by 5 AI Agents
          </motion.div>

          <h1 className="mx-auto mb-6 max-w-4xl text-5xl font-bold leading-tight tracking-tight md:text-7xl">
            <motion.span
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="block"
            >
              Launch{" "}
              <span
                className="animate-gradient-shift bg-clip-text text-transparent"
                style={{
                  backgroundImage: "linear-gradient(135deg, var(--accent-primary), var(--accent-secondary), var(--accent-primary))",
                  backgroundSize: "200% 200%",
                }}
              >
                scroll-stopping
              </span>
            </motion.span>
            <motion.span
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.45 }}
              className="block"
            >
              campaigns in minutes
            </motion.span>
          </h1>

          <motion.p
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.6 }}
            className="mx-auto max-w-2xl text-lg leading-relaxed md:text-xl"
            style={{ color: "var(--text-secondary)" }}
          >
            Drop your website link and let Exxora&apos;s AI agents analyze your brand,
            research your market, and generate a complete campaign kit — with
            creative assets, ad copy, and video.
          </motion.p>
        </motion.div>

        {/* ===== Input Card ===== */}
        <motion.div
          initial={{ opacity: 0, y: 30, scale: 0.97 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ duration: 0.7, delay: 0.8, ease: [0.25, 0.46, 0.45, 0.94] }}
          className="glass-strong clay mt-4 w-full max-w-xl p-8"
        >
          <UrlInputForm />
        </motion.div>

        {/* Scroll indicator */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.5, duration: 0.8 }}
          className="animate-float mt-16"
        >
          <svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            style={{ color: "var(--text-muted)" }}
          >
            <path d="M7 13l5 5 5-5" />
            <path d="M7 6l5 5 5-5" />
          </svg>
        </motion.div>
      </section>

      {/* ===== How It Works ===== */}
      <section className="mx-auto max-w-6xl px-6 py-24">
        <AnimatedSection className="mb-16 text-center">
          <h2 className="mb-4 text-3xl font-bold md:text-4xl">
            How Exxora Works
          </h2>
          <p className="mx-auto max-w-xl text-base" style={{ color: "var(--text-secondary)" }}>
            Five specialized AI agents work in sequence — from understanding your brand
            to launching and monitoring your campaigns.
          </p>
        </AnimatedSection>

        <div className="relative">
          {/* Vertical connector line */}
          <div
            className="absolute bottom-0 left-8 top-0 hidden w-px md:left-1/2 md:block"
            style={{
              background: "linear-gradient(180deg, transparent, var(--border-accent), transparent)",
            }}
          />

          <div className="space-y-8">
            {PIPELINE_STEPS.map((step, i) => (
              <AnimatedSection key={step.title} delay={i * 0.1}>
                <div
                  className={`flex items-start gap-6 md:gap-12 ${
                    i % 2 === 0 ? "md:flex-row" : "md:flex-row-reverse"
                  }`}
                >
                  <div className={`flex-1 ${i % 2 === 0 ? "md:text-right" : "md:text-left"}`}>
                    <div
                      className="glass clay inline-block p-6 transition-all duration-300 hover:scale-[1.02]"
                      style={{
                        borderLeft: i % 2 === 0 ? "none" : `3px solid var(--accent-primary)`,
                        borderRight: i % 2 !== 0 ? "none" : `3px solid var(--accent-primary)`,
                      }}
                    >
                      <div className="mb-2 text-2xl">{step.icon}</div>
                      <h3 className="mb-2 text-lg font-semibold">{step.title}</h3>
                      <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                        {step.description}
                      </p>
                    </div>
                  </div>

                  {/* Step number */}
                  <div className="relative z-10 hidden md:block">
                    <div
                      className="neu-raised flex h-10 w-10 items-center justify-center rounded-full text-sm font-bold"
                      style={{
                        backgroundColor: "var(--bg-secondary)",
                        color: "var(--accent-primary)",
                        border: "2px solid var(--border-accent)",
                      }}
                    >
                      {i + 1}
                    </div>
                  </div>

                  <div className="hidden flex-1 md:block" />
                </div>
              </AnimatedSection>
            ))}
          </div>
        </div>
      </section>

      {/* ===== Features ===== */}
      <section className="mx-auto max-w-5xl px-6 py-24">
        <AnimatedSection className="mb-14 text-center">
          <h2 className="mb-4 text-3xl font-bold md:text-4xl">
            Built for Modern Marketing
          </h2>
          <p className="mx-auto max-w-lg text-base" style={{ color: "var(--text-secondary)" }}>
            Everything you need to go from zero to a full campaign — powered by Google&apos;s latest AI.
          </p>
        </AnimatedSection>

        <div className="grid gap-6 md:grid-cols-3">
          {FEATURES.map((feat, i) => (
            <AnimatedSection key={feat.title} delay={i * 0.12}>
              <div
                className="glass clay group flex h-full flex-col p-7 transition-all duration-300 hover:scale-[1.03]"
              >
                <div
                  className="neu-raised mb-5 flex h-12 w-12 items-center justify-center rounded-2xl"
                  style={{
                    backgroundColor: "var(--bg-tertiary)",
                    color: "var(--accent-primary)",
                  }}
                >
                  {feat.icon}
                </div>
                <h3 className="mb-2 text-lg font-semibold">{feat.title}</h3>
                <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {feat.description}
                </p>
              </div>
            </AnimatedSection>
          ))}
        </div>
      </section>

      {/* ===== CTA Section ===== */}
      <section className="px-6 py-24">
        <AnimatedSection>
          <div
            className="glass-strong clay mx-auto max-w-3xl p-12 text-center"
          >
            <h2 className="mb-4 text-3xl font-bold md:text-4xl">
              Ready to create your campaign?
            </h2>
            <p className="mx-auto mb-8 max-w-md text-base" style={{ color: "var(--text-secondary)" }}>
              Just paste your website URL and watch the magic happen. No sign-up required.
            </p>
            <motion.a
              href="#"
              onClick={(e) => {
                e.preventDefault();
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
              whileHover={{ scale: 1.04 }}
              whileTap={{ scale: 0.97 }}
              className="inline-flex items-center gap-2 rounded-2xl px-8 py-4 font-semibold transition-shadow duration-300"
              style={{
                background: "linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))",
                color: "var(--bg-primary)",
                boxShadow: "0 4px 24px var(--accent-glow-strong)",
              }}
            >
              Get Started
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14" />
                <path d="M12 5l7 7-7 7" />
              </svg>
            </motion.a>
          </div>
        </AnimatedSection>
      </section>

      {/* ===== Footer ===== */}
      <footer className="px-6 py-10 text-center">
        <p className="text-sm" style={{ color: "var(--text-muted)" }}>
          Built for the Gemini Live Agent Hackathon — Creative Storyteller Category
        </p>
      </footer>
    </div>
  );
}

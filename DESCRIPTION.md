# Exxora — AI Performance Marketing Platform

## Project Summary

Exxora is a multimodal AI-powered performance marketing platform that transforms any website URL into a complete, launch-ready advertising campaign. Built for the **Gemini Live Agent Hackathon (Creative Storyteller category)**, it orchestrates five specialized AI agents through Google's Agent Development Kit (ADK) to automate the entire marketing workflow — from brand analysis to campaign monitoring — in a single, seamless pipeline.

A user simply pastes their website URL. Within minutes, Exxora crawls the site, extracts the brand's identity, conducts deep market research across the web, generates a full creative campaign kit with AI-generated images and video, launches campaigns across four major ad platforms, and delivers a performance dashboard with actionable insights.

## Features and Functionality

### 1. Brand DNA Extraction (Agent 1)
The pipeline begins by crawling the target website using Crawl4AI's async web crawler. The Brand DNA agent analyzes the extracted content to build a comprehensive brand profile including brand name, mission, values, tone of voice, color palette, products/services, target audience signals, competitive positioning, and unique selling propositions. It also identifies the best product and hero images from the site to use in downstream creative generation.

### 2. Deep Market Research (Agent 2)
A 4-stage sequential sub-pipeline (Source Gatherer -> Data Collector -> Research Analyst -> Strategy Reporter) conducts Perplexity-style deep research. It generates categorized search queries, uses Google Search to discover sources, crawls up to 20 URLs concurrently with a semaphore-controlled batch crawler, and synthesizes the collected data into a structured MarketStrategy with audience segments, competitive analysis, content strategy, platform recommendations, and budget allocation.

### 3. Creative Campaign Kit — The Creative Storyteller Showcase (Agent 3)
This is the hackathon centerpiece. The Campaign Kit agent uses Gemini's `response_modalities=["TEXT", "IMAGE"]` to generate interleaved multimodal content in a single generation call:
- **3 Social Media Posts** (Instagram, LinkedIn, X) — each with platform-appropriate copy and an AI-generated image
- **1 Display Ad Creative** — banner ad with headline, body copy, and generated image
- **1 Interleaved Brand Story** — a magazine-style narrative that weaves alternating text paragraphs and AI-generated images into a compelling, emotionally resonant brand narrative
- **1 Video Ad** — generated using Google's Veo video generation model with a custom script

All generated binary assets (images, video) are stored via ADK's artifact system backed by Google Cloud Storage.

### 4. Cross-Platform Campaign Launch (Agent 4)
The Campaign Launch agent deploys campaigns across four major advertising platforms using production-ready API schemas:
- **Google Ads** (Search + Display campaigns via Ads API v18)
- **Meta / Facebook + Instagram** (via Marketing API v21.0)
- **LinkedIn** (via Marketing API v202401)
- **X / Twitter** (via Ads API v12)

A mock-first architecture (`EXXORA_MOCK_ADS=true`) returns realistic simulated responses with proper resource IDs and campaign structures, while the real API integration is wired and ready for when platform approvals are obtained.

### 5. Performance Monitoring & Insights (Agent 5)
The Campaign Monitor agent fetches metrics for each launched campaign, aggregates cross-platform KPIs (impressions, clicks, CTR, conversions, spend, ROAS, CPC), compares performance against industry benchmarks, and produces a comprehensive report with:
- Per-platform and aggregated metrics
- 7-day daily breakdown trends
- At least 5 data-backed insights referencing specific numbers
- At least 5 actionable optimization recommendations
- An executive summary

### 6. Full-Stack Dashboard
The Next.js 16 frontend provides:
- **Animated landing page** with URL input form and pipeline explainer
- **Real-time pipeline progress** via Server-Sent Events (SSE) with animated stepper, elapsed timer, and progress bar
- **Brand DNA viewer** with extracted brand profile and product images
- **Strategy viewer** with audience segments, competitive analysis, and recommendations
- **Asset gallery** with filter tabs, click-to-enlarge modal, platform badges, and image loading states
- **Interleaved content viewer** for the brand story with magazine-style layout
- **Video player** with script display and graceful fallback
- **Campaign launch dashboard** with platform-branded cards, status badges, budget, and targeting details
- **Performance dashboard** with Recharts bar/line charts, KPI cards, insights, and recommendations
- **Download campaign kit** as a ZIP with organized folders (posts, ad-creatives, video) plus a campaign-guide.md

### 7. Infrastructure as Code
Terraform (OpenTofu) configurations for full Google Cloud deployment:
- Cloud Run for the backend (with Secret Manager integration)
- App Engine Flexible for the frontend
- GCS bucket with CORS and lifecycle policies
- IAM service accounts with least-privilege roles
- Artifact Registry for Docker images
- Firestore Native database

## Technologies Used

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **AI Orchestration** | Google ADK (Agent Development Kit) 1.26.0 | SequentialAgent pipeline orchestration, tool registration, session state management |
| **LLM** | Gemini 2.5 Pro, Gemini 2.5 Flash, Gemini 2.5 Flash Lite | Agent reasoning with model fallback chains for rate-limit resilience |
| **Image Generation** | Gemini 2.5 Flash (interleaved output), Imagen 4.0 | AI-generated social posts, ad creatives, brand story illustrations |
| **Video Generation** | Veo 3.0 / Veo 3.1 | AI-generated video ads with fallback chain |
| **Web Search** | Google Search (via ADK GoogleSearchTool) | Market research source discovery |
| **Web Crawling** | Crawl4AI 0.8.0 (Playwright-backed) | Website content extraction, concurrent batch crawling |
| **Backend Framework** | FastAPI 0.135.1 + Uvicorn | REST API, SSE streaming, background task pipeline execution |
| **Data Validation** | Pydantic v2 | Typed request/response models, agent data structures |
| **Frontend Framework** | Next.js 16 (App Router) + TypeScript (strict mode) | Server/client components, routing, API integration |
| **Styling** | Tailwind CSS v4 | Utility-first CSS with custom property theming, light/dark mode |
| **Animations** | Motion (Framer Motion) | Page transitions, scroll-triggered animations, micro-interactions |
| **Charts** | Recharts | Performance dashboard bar/line/area charts |
| **Database** | Google Cloud Firestore (Native mode) | Project state, agent outputs, pipeline progress |
| **Object Storage** | Google Cloud Storage (GCS) | Generated images, videos, and binary artifacts |
| **Containerization** | Docker + Docker Compose | Local development and production builds |
| **IaC** | Terraform / OpenTofu | GCP infrastructure provisioning (Cloud Run, App Engine, GCS, IAM, Secrets) |
| **Dev Environment** | Nix Flakes | Reproducible development environment with scoped dependencies |

## Data Sources

1. **User-provided website URLs** — The primary input. Crawl4AI extracts markdown content, headings, links, images, and structured data from the target website and up to 5 product URLs.

2. **Google Search results** — The Market Research agent uses Google Search (via ADK's GoogleSearchTool) to discover industry reports, competitor analyses, audience research, platform benchmarks, and content strategy sources. Up to 16 categorized queries are executed per project.

3. **Crawled web sources** — The Data Collector sub-agent crawls up to 20 discovered URLs concurrently to extract full-text content for analysis. Sources include industry blogs, competitor websites, market reports, and social media benchmarks.

4. **Simulated ad platform data** — Campaign metrics are generated using platform-specific statistical profiles that model realistic distributions for impressions, clicks, CTR, conversions, spend, revenue, ROAS, CPC, and engagement rates. Each platform (Google Ads, Meta, LinkedIn, X) has its own performance profile reflecting real-world patterns.

5. **Industry benchmarks** — The performance report tool includes built-in benchmark data by platform and campaign objective, used to contextualize campaign performance in insights and recommendations.

## Findings and Learnings

### Interleaved Multimodal Output is Powerful but Fragile
Gemini's `response_modalities=["TEXT", "IMAGE"]` capability enables genuinely novel content — a brand story where images are generated inline with the narrative flow. However, rate limits on image generation are aggressive. We had to implement strict sequential tool calling (one image at a time) and a model fallback chain (Gemini Flash Image -> Imagen 4.0 -> Imagen 4.0 Fast) to handle 429 errors gracefully.

### Model Fallback Chains are Essential
No single Gemini model can sustain the throughput of a 5-agent pipeline with 8+ image generations and 1 video generation. Distributing load across model families (Pro, Flash, Flash Lite for reasoning; Flash Image, Imagen 4.0 for images; Veo 3.0/3.1 for video) with automatic fallback on RESOURCE_EXHAUSTED errors was critical to pipeline reliability.

### ADK's SequentialAgent is the Right Abstraction
Using a fixed-order SequentialAgent instead of letting an LLM decide routing saved significant tokens and eliminated routing errors. The `output_key` / `{placeholder}` pattern for inter-agent communication is simple and effective — each agent writes to session state, and the next agent reads from it.

### LLM Output Normalization is Non-Trivial
Despite detailed instructions, LLMs return data in varying structures across runs. The backend includes extensive normalization logic (campaign kit, launch results, performance reports) that handles nested keys, flat lists, string-wrapped JSON, markdown code fences, and inconsistent field names. Building robust normalizers was as important as writing good prompts.

### Mock-First Architecture Unlocks Velocity
Building all four ad platform tools with real API schemas but simulated responses behind a feature flag (`EXXORA_MOCK_ADS=true`) allowed us to complete the full pipeline end-to-end without waiting for platform approval processes that take days or weeks. The real API code is wired and ready.

### SSE for Pipeline Progress is a Great UX Pattern
Server-Sent Events provide a lightweight, unidirectional streaming mechanism that's perfect for long-running pipeline progress. Combined with a pub/sub queue pattern on the backend, it gives users real-time visibility into which agent is running, what step it's on, and when each stage completes.

### Crawl4AI + Playwright is Reliable for Content Extraction
Crawl4AI with Playwright browsers handles JavaScript-rendered pages, extracts clean markdown, and provides structured data (headings, links, images) reliably. Concurrent crawling with semaphore control was essential for the market research phase, which needs to crawl 10-20 URLs without overwhelming target servers.

### Nix Flakes for Dev Environment Reproducibility
Using Nix Flakes to scope all dependencies (Python, Node, gcloud, Terraform) to the project directory eliminated "works on my machine" issues. The shell hook automatically configures project-scoped git config, environment variables, and tool versions.

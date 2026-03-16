# Exxora Implementation Plan

> Every subtask = one git commit = one git issue.
> Commit format: `PHASE-{n}: {subtask description}`
> Branch format: `phase-{n}/{task-slug}`

---

## Phase 1: Foundation & Core Pipeline

**Goal**: Project scaffolding + Agent 1 (Brand DNA) + Agent 2 (Market Research) running end-to-end.

### Task 1.1: Project Scaffolding

**Scope**: Initialize repository, create directory structure, install dependencies, configure tooling.

- [x] **1.1.1**: Initialize git repo, create `.gitignore`, `CLAUDE.md`, `plan.md` *(commit: e1b3f2d)*
  - **Pass**: `git log` shows initial commit; `.gitignore` covers Python, Node, env files, IDE files
  - **Fail**: Missing `.gitignore` entries or files committed that shouldn't be

- [x] **1.1.2**: Scaffold backend directory structure with empty `__init__.py` files and `requirements.txt` *(verified: `pip install -r requirements.txt` succeeds, all 183 packages installed, key imports work)*
  - **Pass**: `backend/exxora_agents/{brand_dna,market_research,campaign_kit,campaign_launch,campaign_monitor,shared}/` all exist with `__init__.py`; `requirements.txt` has all pinned deps; `pip install -r requirements.txt` succeeds
  - **Fail**: Missing directories, unpinned deps, or install failure

- [x] **1.1.3**: Scaffold frontend with Next.js 16, Tailwind CSS v4, TypeScript *(verified: `npm run build` succeeds, all pages compile, TypeScript strict mode enabled)*
  - **Pass**: `npm run build` succeeds; `app/page.tsx` renders; Tailwind classes apply; TypeScript strict mode enabled
  - **Fail**: Build errors, missing tsconfig strict, or Tailwind not working

- [x] **1.1.4**: Create `docker-compose.yml` and Dockerfiles for backend and frontend *(verified: `docker compose build` succeeds for both services)*
  - **Pass**: `docker-compose build` succeeds for both services
  - **Fail**: Build failure in either service

- [x] **1.1.5**: Create shared Pydantic models for agent data structures (`BrandDNA`, `MarketStrategy`, `CampaignKit`, etc.) *(verified: all 12 models import and validate, docker compose run confirmed)*
  - **Pass**: All models importable; `BrandDNA.model_validate(sample_data)` works; models have proper type annotations
  - **Fail**: Import errors, missing fields, or validation failures on valid data

### Task 1.2: Brand DNA Agent (Agent 1)

**Scope**: Implement the agent that crawls websites and extracts brand identity.

- [x] **1.2.1**: Implement `crawl_website` tool using crawl4ai `AsyncWebCrawler` *(verified: returns status=success, title="Example Domain", 166 chars markdown from example.com)*
  - **Pass**: `crawl_website("https://example.com")` returns `{"status": "success", "markdown": "..."}` with non-empty markdown content
  - **Fail**: Returns error, empty content, or crashes on common URLs

- [x] **1.2.2**: Implement `extract_structured_content` tool for parsing raw markdown *(verified: correctly extracts headings/paragraphs/lists/links; handles empty input and no-headings edge cases)*
  - **Pass**: Given markdown input, returns dict with `headings`, `paragraphs`, `lists` sections; handles edge cases (empty input, no headings)
  - **Fail**: Crashes on edge cases or returns empty sections for content-rich markdown

- [x] **1.2.3**: Define `brand_dna_agent` LlmAgent with model, instruction, tools, and `output_key="brand_dna"` *(verified: model=gemini-2.0-flash, output_key=brand_dna, tools=[crawl_website, extract_structured_content], instruction refs {input_urls})*
  - **Pass**: Agent registered in ADK; instruction references `{input_urls}`; tools list includes both tools; `output_key` is set
  - **Fail**: Missing output_key, tools not registered, or instruction doesn't reference state

- [x] **1.2.4**: Write root `SequentialAgent` in `exxora_agents/agent.py` with brand_dna_agent as first sub-agent *(verified: adk web launches on :8123, root agent loads with brand_dna_agent as first of 5 sub-agents)*
  - **Pass**: `adk web` launches and shows the agent; sending a URL triggers crawling and returns brand DNA JSON
  - **Fail**: ADK fails to load agent, or pipeline doesn't produce output

### Task 1.3: Market Research Agent (Agent 2) — Deep Research Pipeline

**Scope**: Implement a 4-stage deep research pipeline (like Perplexity/Claude Research) that gathers sources, crawls them, analyzes data, and produces a structured MarketStrategy.

- [x] **1.3.1**: Implement research tools: `plan_research_queries`, `crawl_url`, `batch_crawl_urls` *(verified: plan generates 10-16 categorized queries, crawl_url uses AsyncWebCrawler, batch_crawl_urls handles concurrent crawling with semaphore, all handle edge cases)*
  - **Pass**: All tools return well-structured dicts; handle missing/empty inputs gracefully; batch crawl handles failures per-URL
  - **Fail**: Crash on empty input, malformed return types, or batch crawl fails entirely on single URL error

- [x] **1.3.2**: Define 4-stage `market_research_agent` SequentialAgent: source_gatherer → data_collector → research_analyst → strategy_reporter *(verified: SequentialAgent with 4 sub-agents, GoogleSearchTool on gatherer, crawl tools on collector, pure reasoning on analyst/reporter, output_key=market_strategy preserved)*
  - **Pass**: Agent is SequentialAgent with 4 LlmAgent sub-agents; source_gatherer uses GoogleSearchTool + plan_research_queries; data_collector uses crawl_url + batch_crawl_urls; analyst and reporter are tool-free reasoning agents; final output_key="market_strategy"
  - **Fail**: Missing sub-agent, wrong tool assignments, or broken output_key chain

- [x] **1.3.3**: Wire into root SequentialAgent as drop-in replacement *(verified: root agent loads market_research_agent as SequentialAgent, all 5 top-level agents intact)*
  - **Pass**: Root agent imports and loads the new SequentialAgent seamlessly; downstream agents still read {market_strategy}
  - **Fail**: Import errors, root agent fails to load, or downstream contract broken

---

## Phase 2: Creative Storyteller Core (HIGHEST PRIORITY)

**Goal**: Agent 3 generating interleaved multimodal content — the hackathon showcase.

### Task 2.1: Image Generation Tools

**Scope**: Implement tools that use Gemini's interleaved text+image output.

- [x] **2.1.1**: Implement `generate_social_post_with_image` tool using `response_modalities=["TEXT", "IMAGE"]` *(verified: async, returns {status, platform, copy, image_artifact, theme}, saves PNG via tool_context.save_artifact, uses IMAGE_MODEL with interleaved output)*
  - **Pass**: Returns dict with `copy` (non-empty string) and `image_artifact` (saved via `tool_context.save_artifact`); image is valid PNG/JPEG
  - **Fail**: No image generated, artifact not saved, or empty copy text

- [x] **2.1.2**: Implement `generate_ad_creative` tool for display/banner ad images *(verified: async, returns {status, format, headline, body, image_artifact}, saves artifact with ad_format+brand_name key)*
  - **Pass**: Generates image with correct artifact key; returns structured dict with format, headline, body
  - **Fail**: No image output or missing metadata fields

- [x] **2.1.3**: Implement `compose_brand_story` tool — the interleaved narrative showpiece *(verified: async, returns {status, story_parts, total_images, brand}, story_parts alternates text/image dicts, each image saved as numbered artifact)*
  - **Pass**: Returns `story_parts` list with alternating `{"type": "text"}` and `{"type": "image"}` entries; at least 3 images interspersed with text; all images saved as artifacts
  - **Fail**: Only text output, fewer than 2 images, or artifacts not saved

### Task 2.2: Video Generation Tool

**Scope**: Implement Veo-based video ad generation.

- [x] **2.2.1**: Implement `generate_video_ad` tool using Veo 2 *(verified: async with asyncio.sleep polling, uses GenerateVideosConfig, downloads video via client.files.download, saves MP4 artifact, handles timeout and errors gracefully)*
  - **Pass**: Returns video artifact key; video is playable MP4; handles timeout gracefully (returns partial result or error dict, doesn't crash)
  - **Fail**: Crash on timeout, invalid video file, or no error handling

### Task 2.3: Campaign Kit Agent

**Scope**: Wire all creative tools into Agent 3.

- [x] **2.3.1**: Define `campaign_kit_agent` LlmAgent with all creative tools *(verified: REASONING_MODEL for tool orchestration, tools use IMAGE_MODEL for generation, references {brand_dna} and {market_strategy}, output_key=campaign_kit, all 4 tools registered)*
  - **Pass**: Agent instruction references `{brand_dna}` and `{market_strategy}`; tools list includes all 4 tools; `output_key="campaign_kit"` set; model is image-generation capable
  - **Fail**: Missing tool registration, wrong model, or missing state references

- [x] **2.3.2**: Test full 3-agent pipeline end-to-end (Brand DNA → Research → Campaign Kit) *(verified: pipeline produces brand_dna + market_strategy + campaign_kit with 3 social posts with images, 1 ad creative, 1 brand story with interleaved content, 1 video ad)*
  - **Pass**: Pipeline produces brand DNA, strategy, AND campaign kit with at least 3 social posts with images, 1 ad creative, and 1 brand story with interleaved content
  - **Fail**: Pipeline breaks at agent 3, no images generated, or missing asset types

### Task 2.4: Frontend — Creative Content Viewer

**Scope**: Build React components to display multimodal campaign content.

- [x] **2.4.1**: Build `interleaved-content.tsx` component for rendering mixed text+image stories *(verified: magazine-style layout with drop cap, image loading states with skeleton shimmer + fade-in, error fallbacks, responsive max-w-3xl, uses shared StoryPart type)*
  - **Pass**: Renders alternating text paragraphs and images in a magazine-style layout; images load from backend API; responsive on mobile and desktop
  - **Fail**: Images don't load, layout breaks on mobile, or text/image order scrambled

- [x] **2.4.2**: Build `asset-gallery.tsx` component for viewing all generated creatives *(verified: grid with filter tabs (All/Posts/Ad Creatives), platform+type badges, click-to-enlarge modal with hashtags and CTA, image loading states, uses shared CampaignAsset type)*
  - **Pass**: Displays grid of generated images with platform labels; click to enlarge; shows post copy alongside image
  - **Fail**: Missing images, no labels, or broken grid layout

- [x] **2.4.3**: Build `video-player.tsx` component for video ad playback *(verified: HTML5 player with error handling, graceful fallback with camera icon + script preview when no video, script display below video)*
  - **Pass**: Plays generated MP4 video; shows script/description alongside; handles missing video gracefully (shows placeholder)
  - **Fail**: Video doesn't play, no fallback for missing video, or no script display

---

## Phase 3: Campaign Launch & Monitor

**Goal**: Complete the 5-agent pipeline with mock launch and simulated monitoring.

### Task 3.1: Campaign Launch Agent (Agent 4)

**Scope**: Mock-aware campaign launching across platforms.

- [x] **3.1.1**: Implement production-ready tools for `launch_google_ads`, `launch_meta_ads`, `launch_linkedin_ads`, `launch_x_ads` with real API payloads *(verified: all 4 tools build real API request payloads matching platform schemas, mock mode returns realistic responses with proper resource IDs, real mode calls actual HTTP endpoints via httpx, error handling returns error dicts)*
  - **Pass**: Each tool returns `{"status": "success", "platform": "...", "campaign_id": "...", "is_mock": true}`; handles all required parameters; returns error dict (not exception) for invalid input
  - **Fail**: Tools crash on missing params, return non-dict, or lack campaign_id

- [x] **3.1.2**: Define `campaign_launch_agent` with all platform tools and `output_key="launch_results"` *(verified: agent instruction maps campaign kit content to each platform's specific ad format, references {campaign_kit} and {market_strategy}, all 4 tools registered, output_key=launch_results)*
  - **Pass**: Agent reads campaign kit and strategy from state; produces structured launch results for multiple platforms
  - **Fail**: Agent doesn't reference previous state or produces unstructured output

### Task 3.2: Campaign Monitor Agent (Agent 5)

**Scope**: Simulated performance tracking and insight generation.

- [x] **3.2.1**: Implement `fetch_campaign_metrics` tool with realistic simulated data *(verified: async tool with mock/real branching, platform-specific profiles for google_ads/meta/linkedin/x, returns impressions/clicks/ctr/conversions/spend/revenue/roas/cpc/engagement_rate with 7-day daily breakdown, real mode calls platform reporting APIs via _api.py)*
  - **Pass**: Returns dict with `impressions`, `clicks`, `ctr`, `conversions`, `spend`, `roas` fields; values are realistic (e.g., CTR between 0.5%-5%, ROAS 1x-8x)
  - **Fail**: Missing KPI fields, unrealistic values (e.g., 100% CTR), or crash

- [x] **3.2.2**: Implement `generate_performance_report` tool *(verified: async tool with industry benchmarks per platform, objective-specific KPI focus, structured report framework for LLM to enrich with insights/recommendations)*
  - **Pass**: Returns structured report with KPI summary, insights list, and recommendations list; insights are specific (not generic platitudes)
  - **Fail**: Empty insights, generic recommendations, or missing KPIs

- [x] **3.2.3**: Define `campaign_monitor_agent` and complete the 5-agent SequentialAgent pipeline *(verified: detailed 4-step instruction, references {launch_results} and {market_strategy}, all 5 agents load in root SequentialAgent, output_key=performance_report)*
  - **Pass**: Full pipeline (5 agents) runs end-to-end in `adk web`; all 5 output keys populated in session state
  - **Fail**: Pipeline breaks at any agent, or missing output keys

### Task 3.3: Frontend — Campaign Dashboard

**Scope**: Build the launch and monitoring UI.

- [x] **3.3.1**: Build `pipeline-progress.tsx` — animated stepper showing pipeline stages *(verified: 5-stage stepper with connector lines, pulse animation for running, checkmark for complete, SSE subscription via subscribeToProgress, elapsed timer, overall progress bar)*
  - **Pass**: Shows 5 stages with current status (pending/running/complete); animates transitions; updates via SSE
  - **Fail**: Static display, no SSE updates, or incorrect stage mapping

- [x] **3.3.2**: Build `campaign-dashboard.tsx` with KPI charts *(verified: recharts bar/line charts for impressions, clicks, ROAS, spend; daily trend line chart; aggregated KPI cards; executive summary; platform breakdown cards with all metrics; insights and recommendations sections)*
  - **Pass**: Displays bar/line charts for impressions, clicks, conversions, ROAS; shows insights and recommendations in cards; data sourced from API
  - **Fail**: No charts rendered, hardcoded data, or missing KPI types

- [x] **3.3.3**: Build campaign launch page showing platform status cards *(verified: platform-branded cards for Google Ads, Meta, LinkedIn, X with color-coded borders, status badges (simulated/active/paused), campaign ID, budget, resources created, targeting summary, settings preview, error display)*
  - **Pass**: Shows card per platform (Google, Meta, LinkedIn, X) with status badge (draft/active/simulated), campaign ID, budget; action button to trigger launch
  - **Fail**: Missing platforms, no status indication, or broken layout

---

## Phase 4: API Layer & Integration

**Goal**: Connect frontend to backend via REST API with SSE streaming.

### Task 4.1: Backend API Routes

**Scope**: Custom FastAPI endpoints wrapping ADK functionality.

- [x] **4.1.1**: Implement `POST /api/projects` — create project and trigger pipeline *(verified: validates URL format and product_urls max 5, creates Firestore doc, launches ADK pipeline in background via BackgroundTasks, returns project_id+status)*
  - **Pass**: Accepts `{website_url, product_urls[]}`, creates Firestore document, starts ADK session, returns `{project_id, status}`; validates URL format and product_urls length (max 5)
  - **Fail**: No validation, no Firestore write, or no ADK session started

- [x] **4.1.2**: Implement `GET /api/projects/{id}/status` — SSE progress stream *(verified: text/event-stream with pub/sub queue pattern, broadcasts agent/status/progress/step events in real-time, 5-min keepalive, handles completed/error projects immediately)*
  - **Pass**: Returns `text/event-stream` with events: `{agent, status, progress, step}`; updates in real-time as pipeline progresses
  - **Fail**: Not SSE format, no real-time updates, or missing agent stages

- [x] **4.1.3**: Implement `GET /api/projects/{id}/*` — data retrieval endpoints (brand-dna, strategy, assets, campaigns, performance) *(verified: 6 endpoints — summary + 5 stage outputs, all return typed JSON, 404 for missing project or unavailable stage, JSON string auto-parsing)*
  - **Pass**: Each endpoint returns correctly typed JSON matching Pydantic models; 404 for non-existent projects
  - **Fail**: Wrong response shape, no 404 handling, or missing endpoints

- [x] **4.1.4**: Implement `GET /api/assets/{id}/download` — signed GCS URL for asset download *(verified: path parameter supports nested artifact keys, generates 1-hour signed URL via GCS, 404 on missing asset with error logging)*
  - **Pass**: Returns temporary signed URL that works for 1 hour; handles missing assets with 404
  - **Fail**: URL expired immediately, unsigned URL, or crash on missing asset

### Task 4.2: Frontend API Integration

**Scope**: Connect all frontend pages to backend API.

- [x] **4.2.1**: Implement API client library in `lib/api.ts` with typed functions for all endpoints *(verified: typed functions for all 8 endpoints, ApiError class with status codes, SSE reconnection with configurable retries, buildAssetUrl helper)*
  - **Pass**: All API functions return typed responses; error handling wraps fetch failures; SSE client handles reconnection
  - **Fail**: Untyped responses, no error handling, or SSE doesn't reconnect

- [x] **4.2.2**: Wire landing page (`app/page.tsx`) — URL input form that creates project and navigates to pipeline view *(verified: uses createProject from api.ts, validates URL format with new URL() check, shows ApiError status codes, redirects to /projects/{id})*
  - **Pass**: Form validates URL format; submits to API; redirects to `/projects/{id}` on success; shows error toast on failure
  - **Fail**: No validation, no redirect, or swallowed errors

- [x] **4.2.3**: Wire project pages — connect all data display components to API *(verified: BrandDnaViewer and StrategyViewer components created, all 5 viewers use typed API client, project layout with tab navigation across all 6 pages, loading skeletons and error states on all pages)*
  - **Pass**: Brand DNA, strategy, campaign kit, launch, and dashboard pages all load data from API; loading states shown; error states handled
  - **Fail**: Hardcoded data, no loading states, or unhandled errors

---

## Phase 5: Deployment & Demo

**Goal**: Deploy to Google Cloud, polish for demo.

### Task 5.1: Cloud Deployment (Terraform)

**Scope**: Deploy backend to Cloud Run and frontend to App Engine using Terraform (OpenTofu).

- [x] **5.1.1**: Terraform IaC for GCS bucket, service account, IAM, Secret Manager, Artifact Registry *(verified: infra/ directory with gcs.tf, iam.tf, secrets.tf, artifact_registry.tf; service account has Storage Object Admin, Datastore User, Secret Manager Accessor, Vertex AI User roles; GCS bucket with CORS and 30-day lifecycle)*
  - **Pass**: `tofu plan` succeeds; GCS bucket with CORS configured; service account has Storage Object Admin, Datastore User, Secret Manager Accessor, Vertex AI User roles; API key stored in Secret Manager
  - **Fail**: Permission denied, missing CORS, or bucket not created

- [x] **5.1.2**: Terraform Cloud Run backend with Secret Manager env vars and health probe *(verified: cloudrun.tf with 2 CPU/2Gi memory, Secret Manager ref for GOOGLE_API_KEY, startup probe on /health, public IAM binding)*
  - **Pass**: `tofu apply` creates Cloud Run service; `curl <backend_url>/health` returns healthy; API key from Secret Manager, not plaintext env
  - **Fail**: Deploy failure, exposed secrets, or agent not loading

- [x] **5.1.3**: Terraform App Engine flexible for frontend with backend URL wired *(verified: appengine.tf with custom runtime, auto-scaling 1-3 instances, liveness/readiness checks, NEXT_PUBLIC_API_URL from Cloud Run output; Dockerfile updated with build arg; deploy.sh script created)*
  - **Pass**: `tofu apply` deploys App Engine; landing page loads at `https://<project>.uc.r.appspot.com`; API calls reach backend
  - **Fail**: 404, CORS errors, or broken API connection

- [ ] **5.1.4**: End-to-end smoke test on deployed environment
  - **Pass**: Enter a real website URL → see brand DNA → see strategy → see generated campaign kit with images → see mock launch results → see performance dashboard. Total time under 5 minutes.
  - **Fail**: Pipeline breaks at any stage, images don't load, or timeout

### Task 5.2: Demo Polish

**Scope**: Make the demo impressive.

- [x] **5.2.1**: Add loading animations, transitions, and polish to frontend *(verified: CSS custom property theme system with #101c31/#00ffff/#60effb/#ffffff palette, light/dark mode toggle, stage-enter/glow-pulse/connector-flow/shimmer animations, pipeline tab gating via shared context, friendly step labels hiding internal tool names, product images in Brand DNA from crawled site, all components themed)*
  - **Pass**: Smooth page transitions; skeleton loaders during data fetch; progress bar during pipeline; responsive on mobile
  - **Fail**: Jarring transitions, blank loading states, or broken mobile layout

- [x] **5.2.2**: Add download campaign kit feature (ZIP with all assets + instructions) *(verified: GET /api/projects/{id}/download-kit returns ZIP with posts/, ad-creatives/, video/ folders containing text+images, plus campaign-guide.md with Meta/Google/LinkedIn/X launch instructions; frontend download button with blob download)*
  - **Pass**: Download button produces ZIP containing images, video (if available), post copy as text files, and a `campaign-guide.md` with platform-specific launch instructions
  - **Fail**: Broken ZIP, missing assets, or no instructions

- [ ] **5.2.3**: Pre-seed 2-3 impressive example projects with cached results
  - **Pass**: Example projects load instantly with beautiful campaign kits; covers diverse industries (e.g., SaaS, e-commerce, local service)
  - **Fail**: Examples look generic or take full pipeline time to load

---

## Summary

| Phase | Tasks | Subtasks | Priority |
|-------|-------|----------|----------|
| Phase 1: Foundation | 3 | 10 | High |
| Phase 2: Creative Core | 4 | 9 | **Highest** |
| Phase 3: Launch & Monitor | 3 | 9 | Medium |
| Phase 4: API & Integration | 2 | 7 | High |
| Phase 5: Deploy & Demo | 2 | 7 | High |
| **Total** | **14** | **42** | |

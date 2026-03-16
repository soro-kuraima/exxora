# Exxora Architecture Diagram

## System Architecture

```mermaid
flowchart TB
    subgraph USER["User"]
        Browser["Browser"]
    end

    subgraph FRONTEND["Frontend — Next.js 16 + Tailwind CSS v4"]
        Landing["Landing Page<br/>URL Input Form"]
        Pipeline["Pipeline Progress<br/>(SSE Real-time)"]
        BrandView["Brand DNA Viewer"]
        StratView["Strategy Viewer"]
        AssetGallery["Asset Gallery<br/>+ Brand Story Viewer<br/>+ Video Player"]
        LaunchDash["Campaign Launch<br/>Dashboard"]
        PerfDash["Performance Dashboard<br/>(Recharts)"]
        Download["Download Kit<br/>(ZIP Export)"]
    end

    subgraph BACKEND["Backend — FastAPI + Google ADK"]
        API["FastAPI REST API<br/>/api/*"]
        SSE["SSE Stream<br/>/api/projects/{id}/status"]

        subgraph PIPELINE["ADK SequentialAgent Pipeline"]
            direction LR
            A1["Agent 1<br/>Brand DNA<br/><i>gemini-2.5-pro</i>"]
            A2["Agent 2<br/>Market Research<br/><i>4-stage SequentialAgent</i>"]
            A3["Agent 3<br/>Campaign Kit<br/><i>Creative Storyteller</i>"]
            A4["Agent 4<br/>Campaign Launch<br/><i>Cross-platform</i>"]
            A5["Agent 5<br/>Performance Monitor<br/><i>Analytics</i>"]
            A1 -->|"output_key:<br/>brand_dna"| A2
            A2 -->|"output_key:<br/>market_strategy"| A3
            A3 -->|"output_key:<br/>campaign_kit"| A4
            A4 -->|"output_key:<br/>launch_results"| A5
        end
    end

    subgraph GEMINI["Google Gemini AI"]
        LLM["Gemini 2.5 Pro / Flash / Flash Lite<br/>(Reasoning + Tool Orchestration)"]
        ImageGen["Gemini 2.5 Flash Image<br/>+ Imagen 4.0<br/>(Image Generation)"]
        VideoGen["Veo 3.0 / 3.1<br/>(Video Generation)"]
        Search["Google Search<br/>(via ADK GoogleSearchTool)"]
    end

    subgraph GCP["Google Cloud Platform"]
        Firestore["Cloud Firestore<br/>(Project State +<br/>Agent Outputs)"]
        GCS["Cloud Storage<br/>(Images, Videos,<br/>Binary Artifacts)"]
        SecretMgr["Secret Manager<br/>(API Keys)"]
        CloudRun["Cloud Run<br/>(Backend)"]
        AppEngine["App Engine Flexible<br/>(Frontend)"]
        ArtifactReg["Artifact Registry<br/>(Docker Images)"]
    end

    subgraph EXTERNAL["External Data Sources"]
        WebSites["Target Websites<br/>(Crawl4AI)"]
        WebSources["Web Sources<br/>(Market Research<br/>20+ URLs)"]
    end

    subgraph ADPLATFORMS["Ad Platforms (Mock / Real)"]
        Google["Google Ads<br/>API v18"]
        Meta["Meta Marketing<br/>API v21.0"]
        LinkedIn["LinkedIn Marketing<br/>API v202401"]
        XAds["X (Twitter) Ads<br/>API v12"]
    end

    Browser --> Landing
    Landing -->|"POST /api/projects"| API
    Browser --> Pipeline
    Pipeline -->|"GET /status"| SSE
    Browser --> BrandView & StratView & AssetGallery & LaunchDash & PerfDash & Download

    BrandView & StratView & AssetGallery & LaunchDash & PerfDash -->|"GET /api/projects/{id}/*"| API
    Download -->|"GET /download-kit"| API

    API -->|"BackgroundTask"| PIPELINE
    SSE -->|"pub/sub queue"| PIPELINE

    A1 -->|"crawl_website<br/>extract_content"| WebSites
    A2 -->|"google_search<br/>batch_crawl"| WebSources
    A2 --> Search
    A3 -->|"generate images"| ImageGen
    A3 -->|"generate video"| VideoGen
    A4 --> Google & Meta & LinkedIn & XAds
    A5 -->|"fetch_metrics<br/>generate_report"| ADPLATFORMS

    PIPELINE --> LLM
    PIPELINE -->|"save artifacts"| GCS
    API -->|"read/write"| Firestore
    API -->|"serve assets"| GCS

    CloudRun -.->|"hosts"| BACKEND
    AppEngine -.->|"hosts"| FRONTEND
    SecretMgr -.->|"injects"| CloudRun
    ArtifactReg -.->|"images"| CloudRun & AppEngine
```

## Agent Pipeline Detail

```mermaid
flowchart LR
    subgraph A1["Agent 1: Brand DNA"]
        A1T1["crawl_website<br/>(Crawl4AI)"]
        A1T2["extract_structured_content"]
        A1T1 --> A1T2
    end

    subgraph A2["Agent 2: Market Research (SequentialAgent)"]
        direction TB
        A2S1["Stage 1: Source Gatherer<br/>GoogleSearchTool + plan_research_queries"]
        A2S2["Stage 2: Data Collector<br/>crawl_url + batch_crawl_urls"]
        A2S3["Stage 3: Research Analyst<br/>(pure reasoning)"]
        A2S4["Stage 4: Strategy Reporter<br/>(pure reasoning)"]
        A2S1 --> A2S2 --> A2S3 --> A2S4
    end

    subgraph A3["Agent 3: Campaign Kit (Creative Storyteller)"]
        A3T1["generate_social_post_with_image<br/>(x3 platforms)"]
        A3T2["generate_ad_creative<br/>(display banner)"]
        A3T3["compose_brand_story<br/>(interleaved text+image)"]
        A3T4["generate_video_ad<br/>(Veo)"]
        A3T1 --> A3T2 --> A3T3 --> A3T4
    end

    subgraph A4["Agent 4: Campaign Launch"]
        A4T1["launch_google_ads"]
        A4T2["launch_meta_ads"]
        A4T3["launch_linkedin_ads"]
        A4T4["launch_x_ads"]
    end

    subgraph A5["Agent 5: Campaign Monitor"]
        A5T1["fetch_campaign_metrics<br/>(per platform)"]
        A5T2["generate_performance_report"]
        A5T1 --> A5T2
    end

    A1 -->|"brand_dna"| A2
    A2 -->|"market_strategy"| A3
    A3 -->|"campaign_kit"| A4
    A4 -->|"launch_results"| A5
    A5 -->|"performance_report"| OUT["Final Output"]
```

## Model Fallback Strategy

```mermaid
flowchart LR
    subgraph REASONING["Reasoning Models"]
        R1["gemini-2.5-pro"] -->|"429"| R2["gemini-2.5-flash"] -->|"429"| R3["gemini-2.5-flash-lite"]
    end

    subgraph IMAGE["Image Generation"]
        I1["gemini-2.5-flash-image"] -->|"429"| I2["imagen-4.0-generate-001"] -->|"429"| I3["imagen-4.0-fast-generate-001"]
    end

    subgraph VIDEO["Video Generation"]
        V1["veo-3.1-generate-001"] -->|"429"| V2["veo-3.0-generate-001"] -->|"429"| V3["veo-3.1-fast-generate-001"]
    end
```

## Data Flow

```
User pastes URL
     │
     ▼
┌─────────────────────────────────────────────────────────────────┐
│  POST /api/projects  { website_url, product_urls[] }            │
│  → Creates Firestore doc → Launches pipeline in BackgroundTask  │
└─────────────────┬───────────────────────────────────────────────┘
                  │
     ┌────────────▼────────────┐
     │  ADK Session State      │
     │  (shared across agents) │
     └────────────┬────────────┘
                  │
  ┌───────────────▼───────────────┐
  │  Agent 1: Brand DNA           │
  │  Reads: input_urls            │
  │  Writes: brand_dna            │  → Crawl4AI fetches website
  │  Saves: product images → GCS  │
  └───────────────┬───────────────┘
                  │
  ┌───────────────▼───────────────┐
  │  Agent 2: Market Research     │
  │  Reads: brand_dna             │
  │  Writes: market_strategy      │  → Google Search + crawl 20 URLs
  └───────────────┬───────────────┘
                  │
  ┌───────────────▼───────────────┐
  │  Agent 3: Campaign Kit        │
  │  Reads: brand_dna,            │
  │         market_strategy       │
  │  Writes: campaign_kit         │  → Gemini Image + Veo Video → GCS
  └───────────────┬───────────────┘
                  │
  ┌───────────────▼───────────────┐
  │  Agent 4: Campaign Launch     │
  │  Reads: campaign_kit,         │
  │         market_strategy       │
  │  Writes: launch_results       │  → 4 Ad Platform APIs (mock/real)
  └───────────────┬───────────────┘
                  │
  ┌───────────────▼───────────────┐
  │  Agent 5: Performance Monitor │
  │  Reads: launch_results,       │
  │         market_strategy       │
  │  Writes: performance_report   │  → Metrics + benchmarks → insights
  └───────────────┬───────────────┘
                  │
     ┌────────────▼────────────┐
     │  All outputs saved to   │
     │  Firestore + GCS        │
     │  SSE events → Frontend  │
     └─────────────────────────┘
```

/**
 * Typed API client for the Exxora backend.
 */

import type {
  BrandDNA,
  MarketStrategy,
  CampaignKit,
  LaunchResults,
  PerformanceReport,
  StoryPart,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ---------------------------------------------------------------------------
// Request / Response types
// ---------------------------------------------------------------------------

export interface CreateProjectRequest {
  website_url: string;
  product_urls: string[];
}

export interface CreateProjectResponse {
  project_id: string;
  status: string;
  adk_session_id: string | null;
}

export interface ProjectSummary {
  project_id: string;
  website_url: string;
  status: string;
  progress: number;
  current_agent: string | null;
  created_at: string;
  error: string | null;
}

export interface ProjectStatusEvent {
  agent: string;
  status: string;
  progress: number;
  step?: string;
}

export interface AssetDownloadResponse {
  artifact_key: string;
  download_url: string;
  expires_in_seconds: number;
}

export interface CampaignKitResponse {
  project_id: string;
  campaign_kit: CampaignKit;
  story_parts?: StoryPart[];
  brand_name?: string;
}

// ---------------------------------------------------------------------------
// Error wrapper
// ---------------------------------------------------------------------------

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const text = await response.text().catch(() => "");
    throw new ApiError(
      text || `Request failed: ${response.status}`,
      response.status,
    );
  }
  return response.json() as Promise<T>;
}

// ---------------------------------------------------------------------------
// Project CRUD
// ---------------------------------------------------------------------------

export async function createProject(
  data: CreateProjectRequest,
): Promise<CreateProjectResponse> {
  return apiFetch<CreateProjectResponse>("/api/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function getProject(projectId: string): Promise<ProjectSummary> {
  return apiFetch<ProjectSummary>(`/api/projects/${projectId}`);
}

// ---------------------------------------------------------------------------
// Stage data endpoints
// ---------------------------------------------------------------------------

export async function getBrandDna(
  projectId: string,
): Promise<{ project_id: string; brand_dna: BrandDNA }> {
  return apiFetch(`/api/projects/${projectId}/brand-dna`);
}

export async function getStrategy(
  projectId: string,
): Promise<{ project_id: string; market_strategy: MarketStrategy }> {
  return apiFetch(`/api/projects/${projectId}/strategy`);
}

export async function getCampaignKit(
  projectId: string,
): Promise<CampaignKitResponse> {
  return apiFetch(`/api/projects/${projectId}/assets`);
}

export async function getCampaigns(
  projectId: string,
): Promise<{ project_id: string; launch_results: LaunchResults }> {
  return apiFetch(`/api/projects/${projectId}/campaigns`);
}

export async function getPerformance(
  projectId: string,
): Promise<{ project_id: string; performance_report: PerformanceReport }> {
  return apiFetch(`/api/projects/${projectId}/performance`);
}

// ---------------------------------------------------------------------------
// Asset download
// ---------------------------------------------------------------------------

export async function getAssetDownloadUrl(
  artifactKey: string,
): Promise<AssetDownloadResponse> {
  return apiFetch(`/api/assets/${artifactKey}/download`);
}

export function buildAssetUrl(projectId: string, artifactKey: string): string {
  return `${API_BASE}/api/assets/${projectId}/${artifactKey}`;
}

export function buildDownloadKitUrl(projectId: string): string {
  return `${API_BASE}/api/projects/${projectId}/download-kit`;
}

// ---------------------------------------------------------------------------
// Retry pipeline from a specific stage
// ---------------------------------------------------------------------------

export async function retryFromStage(
  projectId: string,
  stage: string,
): Promise<{ project_id: string; status: string; from_stage: string }> {
  return apiFetch(`/api/projects/${projectId}/retry?stage=${stage}`, {
    method: "POST",
  });
}

// ---------------------------------------------------------------------------
// SSE progress stream with reconnection
// ---------------------------------------------------------------------------

export function subscribeToProgress(
  projectId: string,
  onEvent: (event: ProjectStatusEvent) => void,
  options?: { maxRetries?: number },
): () => void {
  const maxRetries = options?.maxRetries ?? 3;
  let retryCount = 0;
  let eventSource: EventSource | null = null;
  let closed = false;

  function connect() {
    if (closed) return;

    eventSource = new EventSource(
      `${API_BASE}/api/projects/${projectId}/status`,
    );

    eventSource.onmessage = (event) => {
      retryCount = 0;
      const data: ProjectStatusEvent = JSON.parse(event.data);
      onEvent(data);

      if (
        data.agent === "pipeline" &&
        (data.status === "complete" || data.status === "error")
      ) {
        eventSource?.close();
        closed = true;
      }
    };

    eventSource.onerror = () => {
      eventSource?.close();
      if (!closed && retryCount < maxRetries) {
        retryCount++;
        setTimeout(connect, 1000 * retryCount);
      }
    };
  }

  connect();

  return () => {
    closed = true;
    eventSource?.close();
  };
}

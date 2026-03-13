/**
 * API client for the Exxora backend.
 * Will be fully implemented in Phase 4 (Task 4.2.1).
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface CreateProjectRequest {
  website_url: string;
  product_urls: string[];
}

export interface CreateProjectResponse {
  project_id: string;
  status: string;
  adk_session_id: string | null;
}

export async function createProject(
  data: CreateProjectRequest
): Promise<CreateProjectResponse> {
  const response = await fetch(`${API_BASE}/api/projects`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error(`Failed to create project: ${response.status}`);
  }

  return response.json();
}

export async function getProject(projectId: string): Promise<unknown> {
  const response = await fetch(`${API_BASE}/api/projects/${projectId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch project: ${response.status}`);
  }
  return response.json();
}

export function subscribeToProgress(
  projectId: string,
  onEvent: (event: { agent: string; status: string; progress: number; step?: string }) => void
): () => void {
  const eventSource = new EventSource(
    `${API_BASE}/api/projects/${projectId}/status`
  );

  eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);
    onEvent(data);
  };

  eventSource.onerror = () => {
    eventSource.close();
  };

  return () => eventSource.close();
}

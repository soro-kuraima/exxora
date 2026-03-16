# App Engine application (must exist once per project)
resource "google_app_engine_application" "frontend" {
  project     = var.project_id
  location_id = var.region

  depends_on = [google_project_service.apis]
}

# App Engine flexible environment for the Next.js frontend
resource "google_app_engine_flexible_app_version" "frontend" {
  version_id = "v1"
  project    = var.project_id
  service    = "default"
  runtime    = "custom"

  deployment {
    container {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.docker.repository_id}/exxora-frontend:latest"
    }
  }

  env_variables = {
    NEXT_PUBLIC_API_URL = google_cloud_run_v2_service.backend.uri
  }

  liveness_check {
    path = "/"
  }

  readiness_check {
    path = "/"
  }

  resources {
    cpu       = 1
    memory_gb = 0.5
    disk_gb   = 10
  }

  automatic_scaling {
    min_total_instances = 1
    max_total_instances = 3
    cool_down_period    = "120s"

    cpu_utilization {
      target_utilization = 0.6
    }
  }

  noop_on_destroy = true

  depends_on = [
    google_app_engine_application.frontend,
    google_cloud_run_v2_service.backend,
  ]
}

output "backend_url" {
  description = "Cloud Run backend service URL"
  value       = var.deploy_services ? google_cloud_run_v2_service.backend[0].uri : "(not deployed yet — set deploy_services = true)"
}

output "frontend_url" {
  description = "App Engine frontend URL"
  value       = "https://${var.project_id}.uc.r.appspot.com"
}

output "gcs_bucket" {
  description = "GCS bucket for campaign assets"
  value       = google_storage_bucket.assets.name
}

output "artifact_registry" {
  description = "Docker image registry"
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.docker.repository_id}"
}

output "backend_service_account" {
  description = "Backend service account email"
  value       = google_service_account.backend.email
}

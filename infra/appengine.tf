# App Engine application (must exist once per project)
# Import existing: tofu import google_app_engine_application.frontend exxora
resource "google_app_engine_application" "frontend" {
  project     = var.project_id
  location_id = "us-central" # App Engine uses legacy location IDs (no number suffix)

  depends_on = [google_project_service.apis]
}

# App Engine versions are deployed via `gcloud app deploy` in deploy.sh
# Terraform manages the app resource; gcloud handles version deployments.

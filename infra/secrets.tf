# Store the Gemini API key in Secret Manager
resource "google_secret_manager_secret" "google_api_key" {
  secret_id = "exxora-google-api-key"

  replication {
    auto {}
  }

  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_version" "google_api_key" {
  secret      = google_secret_manager_secret.google_api_key.id
  secret_data = var.google_api_key
}

# Service account for the backend Cloud Run service
resource "google_service_account" "backend" {
  account_id   = "exxora-backend"
  display_name = "Exxora Backend (Cloud Run)"

  depends_on = [google_project_service.apis]
}

# Backend needs: GCS read/write, Firestore read/write, Secret Manager access
resource "google_project_iam_member" "backend_storage" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

resource "google_project_iam_member" "backend_firestore" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

resource "google_project_iam_member" "backend_secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Vertex AI access for Gemini models
resource "google_project_iam_member" "backend_vertex_ai" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# App Engine flex service agent needs network access
resource "google_project_iam_member" "appengine_service_agent" {
  project = var.project_id
  role    = "roles/compute.networkViewer"
  member  = "serviceAccount:service-562958812192@gae-api-prod.google.com.iam.gserviceaccount.com"
}

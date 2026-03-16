# Firestore Native Mode database (separate from the default Datastore Mode one)
resource "google_firestore_database" "exxora" {
  project     = var.project_id
  name        = "exxora"
  location_id = "nam5" # Multi-region US
  type        = "FIRESTORE_NATIVE"

  depends_on = [google_project_service.apis]
}

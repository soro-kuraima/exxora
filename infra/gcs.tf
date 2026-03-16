# GCS bucket for generated campaign assets (images, videos)
resource "google_storage_bucket" "assets" {
  name     = "${var.project_id}-exxora-assets"
  location = var.region

  uniform_bucket_level_access = true
  force_destroy               = true

  cors {
    origin          = ["*"] # Tightened post-deploy to actual frontend URL
    method          = ["GET", "HEAD"]
    response_header = ["Content-Type", "Content-Length"]
    max_age_seconds = 3600
  }

  lifecycle_rule {
    condition {
      age = 30 # Clean up assets older than 30 days
    }
    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.apis]
}

variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region for Cloud Run, GCS, Artifact Registry (e.g. us-central1)"
  type        = string
  default     = "us-central1"
}

variable "google_api_key" {
  description = "Gemini API key"
  type        = string
  sensitive   = true
}

variable "exxora_mock_ads" {
  description = "Whether to use mock ad platform APIs"
  type        = string
  default     = "true"
}

variable "deploy_services" {
  description = "Set to true after images are pushed to Artifact Registry"
  type        = bool
  default     = false
}

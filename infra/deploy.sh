#!/usr/bin/env bash
set -euo pipefail

# Exxora deployment script
# Usage: ./infra/deploy.sh [plan|apply|destroy|build|push|all]
#
# Commands:
#   build   - Build Docker images locally
#   push    - Push images to Artifact Registry
#   plan    - Run tofu plan
#   apply   - Run tofu apply
#   destroy - Run tofu destroy
#   all     - Build, push, then apply (full deploy)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
INFRA_DIR="$SCRIPT_DIR"

# Load project config from tfvars
if [[ ! -f "$INFRA_DIR/terraform.tfvars" ]]; then
  echo "Error: infra/terraform.tfvars not found. Copy terraform.tfvars.example and fill in values."
  exit 1
fi

PROJECT_ID=$(grep 'project_id' "$INFRA_DIR/terraform.tfvars" | sed 's/.*= *"\(.*\)"/\1/')
REGION=$(grep 'region' "$INFRA_DIR/terraform.tfvars" | sed 's/.*= *"\(.*\)"/\1/')
REGISTRY="${REGION}-docker.pkg.dev/${PROJECT_ID}/exxora"
TAG="${TAG:-latest}"

build() {
  echo "==> Building backend image..."
  docker build -t "${REGISTRY}/exxora-backend:${TAG}" "$ROOT_DIR/backend"

  echo "==> Building frontend image..."
  BACKEND_URL=$(cd "$INFRA_DIR" && tofu output -raw backend_url 2>/dev/null || echo "https://exxora-backend-placeholder.run.app")
  docker build \
    --build-arg "NEXT_PUBLIC_API_URL=${BACKEND_URL}" \
    -t "${REGISTRY}/exxora-frontend:${TAG}" \
    "$ROOT_DIR/frontend"

  echo "==> Images built."
}

push() {
  echo "==> Configuring Docker auth for Artifact Registry..."
  gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

  echo "==> Pushing backend image..."
  docker push "${REGISTRY}/exxora-backend:${TAG}"

  echo "==> Pushing frontend image..."
  docker push "${REGISTRY}/exxora-frontend:${TAG}"

  echo "==> Images pushed."
}

plan() {
  cd "$INFRA_DIR"
  tofu init -upgrade
  tofu plan
}

apply() {
  cd "$INFRA_DIR"
  tofu init -upgrade
  tofu apply
}

destroy() {
  cd "$INFRA_DIR"
  tofu destroy
}

all() {
  apply  # Create infra first (Artifact Registry, etc.)
  build
  push
  # Re-apply to update Cloud Run / App Engine with pushed images
  apply
}

CMD="${1:-plan}"
case "$CMD" in
  build)   build ;;
  push)    push ;;
  plan)    plan ;;
  apply)   apply ;;
  destroy) destroy ;;
  all)     all ;;
  *)
    echo "Unknown command: $CMD"
    echo "Usage: $0 [plan|apply|destroy|build|push|all]"
    exit 1
    ;;
esac

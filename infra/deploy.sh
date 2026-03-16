#!/usr/bin/env bash
set -euo pipefail

# Exxora deployment script
# Usage: ./infra/deploy.sh [plan|apply|destroy|build|push|deploy-frontend|all]
#
# Workflow:
#   1. ./infra/deploy.sh apply                        → infra (registry, bucket, IAM, secrets)
#   2. ./infra/deploy.sh build && ./infra/deploy.sh push  → backend Docker image
#   3. ./infra/deploy.sh apply -var deploy_services=true  → deploy Cloud Run backend
#   4. ./infra/deploy.sh deploy-frontend              → deploy frontend to App Engine
#
#   Or: ./infra/deploy.sh all   → does everything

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
  echo "==> Backend image built."
}

push() {
  echo "==> Configuring Docker auth for Artifact Registry..."
  gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

  echo "==> Pushing backend image..."
  docker push "${REGISTRY}/exxora-backend:${TAG}"
  echo "==> Backend image pushed."
}

deploy_frontend() {
  # Get backend URL from Cloud Run
  BACKEND_URL=$(cd "$INFRA_DIR" && tofu output -raw backend_url 2>/dev/null || echo "")
  if [[ -z "$BACKEND_URL" || "$BACKEND_URL" == *"not deployed"* ]]; then
    echo "Error: Backend not deployed yet. Run 'deploy.sh apply -var deploy_services=true' first."
    exit 1
  fi

  echo "==> Deploying frontend to App Engine (backend: ${BACKEND_URL})..."

  # Inject real backend URL into app.yaml
  cd "$ROOT_DIR/frontend"
  sed "s|BACKEND_URL_PLACEHOLDER|${BACKEND_URL}|" app.yaml > app.deploy.yaml

  gcloud app deploy app.deploy.yaml --project="${PROJECT_ID}" --quiet
  rm -f app.deploy.yaml

  echo "==> Frontend deployed to https://${PROJECT_ID}.uc.r.appspot.com"
}

plan() {
  cd "$INFRA_DIR"
  tofu init -upgrade
  tofu plan "${@}"
}

apply() {
  cd "$INFRA_DIR"
  tofu init -upgrade
  tofu apply -auto-approve "${@}"
}

destroy() {
  cd "$INFRA_DIR"
  tofu destroy
}

all() {
  echo "=== Stage 1: Create infrastructure ==="
  apply

  echo ""
  echo "=== Stage 2: Build and push backend image ==="
  build
  push

  echo ""
  echo "=== Stage 3: Deploy Cloud Run backend ==="
  apply -var deploy_services=true

  echo ""
  echo "=== Stage 4: Deploy App Engine frontend ==="
  deploy_frontend

  echo ""
  echo "=== Deployment complete ==="
  cd "$INFRA_DIR"
  tofu output
}

CMD="${1:-plan}"
shift || true
case "$CMD" in
  build)            build ;;
  push)             push ;;
  deploy-frontend)  deploy_frontend ;;
  plan)             plan "${@}" ;;
  apply)            apply "${@}" ;;
  destroy)          destroy ;;
  all)              all ;;
  *)
    echo "Unknown command: $CMD"
    echo "Usage: $0 [plan|apply|destroy|build|push|deploy-frontend|all]"
    exit 1
    ;;
esac

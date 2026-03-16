# Exxora — AI Performance Marketing Platform

Exxora transforms any website URL into a complete, launch-ready advertising campaign using five specialized AI agents orchestrated through Google's Agent Development Kit (ADK). Built for the **Gemini Live Agent Hackathon — Creative Storyteller Category**.

**Pipeline**: URL Input -> Brand DNA -> Market Research -> Campaign Kit (Creative Storyteller) -> Campaign Launch -> Performance Monitor

---

## Prerequisites

- **Python 3.12+**
- **Node.js 22 LTS**
- **Google Cloud account** with a project and billing enabled
- **Gemini API key** from [ai.google.dev](https://ai.google.dev)
- **Docker + Docker Compose** (for containerized setup)
- *Optional*: [Nix](https://nixos.org/download.html) (for reproducible dev environment via `nix develop`)

---

## Local Setup — Step by Step

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/exxora.git
cd exxora
```

### 2. Set Up Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
cat > backend/.env << 'EOF'
# Required
GOOGLE_API_KEY=your-gemini-api-key-here
GOOGLE_CLOUD_PROJECT=your-gcp-project-id

# Storage (create a GCS bucket or use default)
GCS_BUCKET=exxora-assets

# Feature flags
EXXORA_MOCK_ADS=true

# Optional: Firestore database ID (uses "(default)" if not set)
# FIRESTORE_DATABASE=

# Optional: Ad Platform APIs (only needed when EXXORA_MOCK_ADS=false)
# META_ACCESS_TOKEN=
# GOOGLE_ADS_DEVELOPER_TOKEN=
# LINKEDIN_ACCESS_TOKEN=
# X_BEARER_TOKEN=
EOF
```

### 3. Set Up Google Cloud Resources

```bash
# Authenticate with Google Cloud
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID

# Create a Firestore database (Native mode)
gcloud firestore databases create --location=us-central1

# Create a GCS bucket for generated assets
gcloud storage buckets create gs://exxora-assets --location=us-central1

# Configure CORS on the bucket (required for frontend asset loading)
cat > /tmp/cors.json << 'EOF'
[{
  "origin": ["http://localhost:3000", "https://YOUR_DOMAIN"],
  "method": ["GET"],
  "responseHeader": ["Content-Type"],
  "maxAgeSeconds": 3600
}]
EOF
gcloud storage buckets update gs://exxora-assets --cors-file=/tmp/cors.json
```

### 4. Backend Setup

```bash
cd backend

# Create and activate a Python virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers (required by Crawl4AI for web crawling)
crawl4ai-setup

# Start the backend server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The backend API will be available at `http://localhost:8000`. Verify with:

```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","service":"exxora-backend"}
```

### 5. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`.

### 6. Using the ADK Dev UI (Optional)

The ADK dev UI lets you interact with the agent pipeline directly without the custom frontend:

```bash
cd backend
source .venv/bin/activate
adk web --port 8123
```

Open `http://localhost:8123` to interact with the agents directly.

---

## Docker Compose Setup

For a single-command setup using Docker:

```bash
# Ensure backend/.env exists (see step 2 above)

# Build and start both services
docker compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

To stop:

```bash
docker compose down
```

---

## Nix Development Environment (Optional)

If you have Nix with flakes enabled, the project includes a `flake.nix` that provides all dependencies:

```bash
nix develop

# This gives you Python 3.12, Node 22, gcloud CLI, Terraform, and all system libraries
# Then follow steps 4-5 above
```

---

## Cloud Deployment — Google Cloud Platform

The project includes Terraform (OpenTofu) configurations in `infra/` for full GCP deployment.

### 1. Build and Push Docker Images

```bash
# Configure Docker for Artifact Registry
gcloud auth configure-docker us-central1-docker.pkg.dev

# Build and push backend
cd backend
docker build -t us-central1-docker.pkg.dev/YOUR_PROJECT/exxora/backend:latest .
docker push us-central1-docker.pkg.dev/YOUR_PROJECT/exxora/backend:latest

# Build and push frontend (with backend URL)
cd ../frontend
docker build \
  --build-arg NEXT_PUBLIC_API_URL=https://exxora-backend-HASH.run.app \
  -t us-central1-docker.pkg.dev/YOUR_PROJECT/exxora/frontend:latest .
docker push us-central1-docker.pkg.dev/YOUR_PROJECT/exxora/frontend:latest
```

### 2. Deploy Infrastructure with Terraform

```bash
cd infra

# Initialize Terraform
tofu init

# Review the plan
tofu plan -var="project_id=YOUR_PROJECT_ID" -var="google_api_key=YOUR_API_KEY"

# Apply
tofu apply -var="project_id=YOUR_PROJECT_ID" -var="google_api_key=YOUR_API_KEY"
```

This provisions:

| Resource | Service | Purpose |
|----------|---------|---------|
| Cloud Run | `exxora-backend` | Backend API (2 CPU, 2Gi memory, auto-scaling) |
| App Engine Flexible | `default` | Frontend (auto-scaling 1-3 instances) |
| Cloud Storage | `exxora-assets` | Generated images, videos, artifacts |
| Firestore | Native mode | Project state, agent outputs |
| Secret Manager | `exxora-google-api-key` | Secure API key storage |
| Artifact Registry | `exxora` | Docker image registry |
| IAM | `exxora-backend-sa` | Least-privilege service account |

### 3. Verify Deployment

```bash
# Get the deployed URLs
tofu output

# Test backend health
curl https://exxora-backend-HASH.run.app/health

# Open the frontend
open https://YOUR_PROJECT.uc.r.appspot.com
```

---

## Project Structure

```
exxora/
├── backend/
│   ├── exxora_agents/           # ADK agent definitions
│   │   ├── agent.py             # Root SequentialAgent (5-agent pipeline)
│   │   ├── brand_dna/           # Agent 1: Website crawling + brand extraction
│   │   ├── market_research/     # Agent 2: 4-stage deep research pipeline
│   │   ├── campaign_kit/        # Agent 3: Creative Storyteller (multimodal)
│   │   ├── campaign_launch/     # Agent 4: Cross-platform ad deployment
│   │   ├── campaign_monitor/    # Agent 5: Performance tracking + insights
│   │   └── shared/              # Config, models, storage, model fallback
│   ├── api/                     # FastAPI routes, Firestore, pipeline runner
│   ├── main.py                  # Entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/                     # Next.js App Router pages
│   ├── components/              # React components (gallery, dashboard, etc.)
│   ├── lib/                     # API client, types, utilities
│   ├── Dockerfile
│   └── package.json
├── infra/                       # Terraform IaC for GCP deployment
├── docker-compose.yml
├── flake.nix                    # Nix dev environment
├── CLAUDE.md                    # AI assistant instructions
└── plan.md                      # Implementation plan (42 subtasks)
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/projects` | Create project, start pipeline |
| `GET` | `/api/projects/{id}` | Get project summary |
| `GET` | `/api/projects/{id}/status` | SSE progress stream |
| `GET` | `/api/projects/{id}/brand-dna` | Brand DNA output |
| `GET` | `/api/projects/{id}/strategy` | Market strategy output |
| `GET` | `/api/projects/{id}/assets` | Campaign kit (creative assets) |
| `GET` | `/api/projects/{id}/campaigns` | Campaign launch results |
| `GET` | `/api/projects/{id}/performance` | Performance report |
| `GET` | `/api/projects/{id}/download-kit` | Download ZIP of all assets |
| `POST` | `/api/projects/{id}/retry?stage=X` | Retry pipeline from a stage |
| `GET` | `/api/assets/{id}/{filename}` | Serve asset from GCS |

---

## License

Built for the Gemini Live Agent Hackathon — Creative Storyteller Category.

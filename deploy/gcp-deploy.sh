#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-project-fd4a1a48-d150-4dbc-a3d}"
REGION="${GCP_REGION:-asia-southeast1}"
AR_REPO="flux-kb-repo"
IMAGE_NAME="flux-kb-agent"
IMAGE_TAG="$(git rev-parse --short HEAD)"
IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${AR_REPO}/${IMAGE_NAME}:${IMAGE_TAG}"

JOB_NAME="flux-kb-sync"
SCHEDULER_NAME="flux-kb-daily"
SECRET_NAME="flux-kb-gemini-api-key"
SA_NAME="flux-kb-runner"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
LOG_BUCKET="flux-kb-logs-project-fd4a1a48"
LOG_OBJECT="last_run.log"

read_gemini_key() {
  python3 -c '
import os
from pathlib import Path

key = (os.environ.get("API_KEY") or os.environ.get("GEMINI_API_KEY") or "").strip()
if not key and Path(".env").exists():
    env_map = {}
    for raw in Path(".env").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env_map[k.strip()] = v.strip().strip("\"\x27")
    key = (env_map.get("API_KEY") or env_map.get("GEMINI_API_KEY") or "").strip()

if not key:
    raise SystemExit("ERROR: Set API_KEY/GEMINI_API_KEY in environment or .env before deploying.")
print(key, end="")
'
}

echo "[1/8] Reading Gemini API key from env / .env..."
GEMINI_KEY="$(read_gemini_key)"

echo "[2/8] Enabling required GCP APIs on ${PROJECT_ID}..."
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudscheduler.googleapis.com \
  secretmanager.googleapis.com \
  storage.googleapis.com \
  --project="${PROJECT_ID}"

echo "[3/8] Ensuring Artifact Registry repository ${AR_REPO} (${REGION})..."
if ! gcloud artifacts repositories describe "${AR_REPO}" \
  --location="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud artifacts repositories create "${AR_REPO}" \
    --repository-format=docker \
    --location="${REGION}" \
    --description="Container images for flux-kb-agent" \
    --project="${PROJECT_ID}"
fi

gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet
docker build -t "${IMAGE_URI}" .
docker push "${IMAGE_URI}"

echo "[4/8] Ensuring public-read GCS log bucket gs://${LOG_BUCKET}..."
if ! gcloud storage buckets describe "gs://${LOG_BUCKET}" \
  --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud storage buckets create "gs://${LOG_BUCKET}" \
    --project="${PROJECT_ID}" \
    --location="${REGION}" \
    --uniform-bucket-level-access
fi
gcloud storage buckets add-iam-policy-binding "gs://${LOG_BUCKET}" \
  --member="allUsers" \
  --role="roles/storage.objectViewer" \
  --project="${PROJECT_ID}" >/dev/null

echo "[5/8] Updating Secret Manager secret ${SECRET_NAME}..."
if ! gcloud secrets describe "${SECRET_NAME}" \
  --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud secrets create "${SECRET_NAME}" \
    --replication-policy="automatic" \
    --project="${PROJECT_ID}"
fi
printf '%s' "${GEMINI_KEY}" | gcloud secrets versions add "${SECRET_NAME}" \
  --data-file=- --project="${PROJECT_ID}" >/dev/null
unset GEMINI_KEY

echo "[6/8] Ensuring least-privilege Service Account ${SA_EMAIL}..."
if ! gcloud iam service-accounts describe "${SA_EMAIL}" \
  --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud iam service-accounts create "${SA_NAME}" \
    --display-name="flux-kb-agent daily sync runner" \
    --project="${PROJECT_ID}"
  sleep 5
fi

gcloud secrets add-iam-policy-binding "${SECRET_NAME}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/secretmanager.secretAccessor" \
  --project="${PROJECT_ID}" >/dev/null

gcloud storage buckets add-iam-policy-binding "gs://${LOG_BUCKET}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/storage.objectAdmin" \
  --project="${PROJECT_ID}" >/dev/null

gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/run.invoker" >/dev/null

echo "[7/8] Deploying Cloud Run Job ${JOB_NAME} (${REGION})..."
gcloud run jobs deploy "${JOB_NAME}" \
  --image="${IMAGE_URI}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --service-account="${SA_EMAIL}" \
  --set-env-vars="GEMINI_STORE_NAME=flux-kb-store,GEMINI_MODEL=gemini-3.5-flash,MAX_ARTICLES=40,DOCS_DIR=/tmp/docs,GCS_LOG_BUCKET=${LOG_BUCKET},GCS_LOG_OBJECT=${LOG_OBJECT}" \
  --set-secrets="API_KEY=${SECRET_NAME}:latest" \
  --task-timeout=15m \
  --max-retries=1

echo "[8/8] Ensuring daily Cloud Scheduler trigger ${SCHEDULER_NAME} (0 2 * * * UTC)..."
SCHEDULER_URI="https://${REGION}-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${PROJECT_ID}/jobs/${JOB_NAME}:run"
if gcloud scheduler jobs describe "${SCHEDULER_NAME}" \
  --location="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud scheduler jobs update http "${SCHEDULER_NAME}" \
    --location="${REGION}" \
    --project="${PROJECT_ID}" \
    --schedule="0 2 * * *" \
    --time-zone="UTC" \
    --uri="${SCHEDULER_URI}" \
    --http-method=POST \
    --oauth-service-account-email="${SA_EMAIL}"
else
  gcloud scheduler jobs create http "${SCHEDULER_NAME}" \
    --location="${REGION}" \
    --project="${PROJECT_ID}" \
    --schedule="0 2 * * *" \
    --time-zone="UTC" \
    --uri="${SCHEDULER_URI}" \
    --http-method=POST \
    --oauth-service-account-email="${SA_EMAIL}"
fi

echo ""
echo "Deployment complete!"
echo "  Job:        ${JOB_NAME} (${REGION})"
echo "  Schedule:   0 2 * * * UTC (${SCHEDULER_NAME})"
echo "  Public Log: https://storage.googleapis.com/${LOG_BUCKET}/${LOG_OBJECT}"

#!/usr/bin/env bash
set -euo pipefail

# Configuration
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:?GOOGLE_CLOUD_PROJECT must be set}"
REGION="${GOOGLE_CLOUD_REGION:-us-central1}"
SERVICE_NAME="logistics-ai-agent"

echo "=== Deploying Logistics AI Agent to Cloud Run ==="
echo "Project: $PROJECT_ID"
echo "Region:  $REGION"
echo "Service: $SERVICE_NAME"
echo ""

# Ensure correct project
gcloud config set project "$PROJECT_ID"

# Enable required APIs (idempotent)
echo "Enabling required APIs..."
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    --quiet

# Deploy using ADK CLI
echo "Deploying to Cloud Run..."
adk deploy cloud_run \
    --project="$PROJECT_ID" \
    --region="$REGION" \
    --service_name="$SERVICE_NAME" \
    --with_ui \
    ./logistics_agent

echo ""
echo "=== Deployment complete ==="
echo "Visit the URL above to access the agent UI"

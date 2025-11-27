#!/bin/bash
set -e

APP_NAME="weather-agent-app"
REGION="us-central1"
PROJECT_ID=$(gcloud config get-value project)

echo "Deploying $APP_NAME to project $PROJECT_ID in region $REGION..."

# Build and deploy using Google Cloud Buildpacks (source deploy) or Dockerfile if present
gcloud run deploy $APP_NAME \
    --source . \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --project $PROJECT_ID

echo "Deployment complete."

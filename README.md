# MindCool — Quickstart

## Local run (backend)
1. Create a Python venv and activate it
2. cd backend
3. pip install -r requirements.txt
4. Set ADC or export GOOGLE_APPLICATION_CREDENTIALS to your service account key JSON
5. export GCP_PROJECT=your-gcp-project-id
6. python app.py  # or gunicorn -b 0.0.0.0:8080 app:app

## Local run (frontend)
1. cd frontend
2. pip install streamlit requests
3. streamlit run app.py

## Deploy to Cloud Run
1. Build container and push to Container Registry / Artifact Registry
2. gcloud run deploy mindcool-backend --image gcr.io/PROJECT/IMAGE --platform managed --region us-central1 --allow-unauthenticated

(See the full README in the repo for step-by-step gcloud commands.)
# mental-wellness-ai
Prototype for Youth Mental Wellness AI Hackathon

# Deploying Skylark BI Agent to Render

This guide walks through deploying the repo to Render using a Docker build.

Prerequisites
- A Render account (https://render.com)
- The GitHub repository for this project pushed to your GitHub account
- Render service ID and API key (for optional GitHub Actions deploy)

Steps

1) Connect your GitHub repo to Render
- In Render dashboard, click "New" → "Web Service".
- Choose "Connect a repository" and select this repo and the `main` branch.
- For Environment, choose "Docker".
- Set the Dockerfile path to `/Dockerfile` (root).

2) Set environment variables (required)
- In the new service's Settings → Environment, add the following env vars (do NOT paste sensitive tokens into code):
  - `MONDAY_API_TOKEN` — your monday API token (secret)
  - `DEALS_BOARD_ID` — e.g. `5030843520`
  - `WORK_ORDERS_BOARD_ID` — e.g. `5030844414`

3) Start service
- Click "Create Web Service". Render will build the Docker image and deploy.
- After deployment, note the service URL (https://<your-service>.onrender.com).

4) Register the monday iframe app (dev/test)
- Update `monday_app_manifest.json` `url` to `https://<your-service>.onrender.com/app-embed` (or use ngrok for local testing).
- Follow steps in `MONDAY_APP.md` to register the iframe app in monday.

Optional: Automatic deploys from GitHub Actions
- Add two repository secrets in GitHub: `RENDER_API_KEY` (your Render API key) and `RENDER_SERVICE_ID` (the service id from Render).
- A provided workflow file will POST to Render's deploy API on pushes to `main`.

Notes & troubleshooting
- If the service fails to start, check Render's build logs. Ensure `requirements.txt` is correct and `Procfile` contains a working `web` command (this repo already includes a `Procfile`).
- For local testing use `ngrok http 5000` and set the iframe URL to the ngrok URL.


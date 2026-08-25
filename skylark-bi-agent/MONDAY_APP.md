# Registering the Skylark BI Agent as a monday.com App

This guide walks through registering the app as an iframe App in the monday.com Developers area.

1) Deploy your app to a public HTTPS host (Render/Heroku/Railway) and note the public URL, e.g. `https://skylark.example.com`.

2) In the repo `monday_app_manifest.json` set `url` to `https://<your-host>/app-embed` and host an icon at the `icons` URL.

3) Go to https://monday.com/developers/apps and create a new App.

4) Add a Feature -> App (Custom) -> IFrame and set the iframe URL to `https://<your-host>/app-embed`.

5) Configure OAuth / tokens as needed; this prototype uses a server-side Monday API token set in environment variables for read-only access. For production, implement OAuth following monday.com's docs.

6) Install the App in your monday account and add it to a board. The iframe will receive `boardId` and other parameters when launched.

Notes & Security
- Do NOT commit tokens. Keep `MONDAY_API_TOKEN` in your host's environment configuration.
- For a proper monday App, implement OAuth to request tokens per-user. This guide focuses on a minimal embedded read-only iframe.


# Monday BI Agent — Skylark Drones (Prototype)

Overview
- Lightweight prototype that connects to monday.com (read-only), normalizes messy board data, and computes basic BI metrics (pipeline totals, sector breakdowns) with simple data-quality reporting.

Architecture
- `src/monday_client.py`: monday.com GraphQL client with retries and pagination helpers.
- `src/etl.py`: ETL helpers — flatten column values, parse dates and money, autodiscovery, data-quality summary.
- `src/bi_agent.py`: BI functions for pipeline totals and sector breakdowns.
- `run_agent.py`: example CLI demo that fetches Deals and prints metrics for the current quarter.

Setup
1. Create and activate a Python virtualenv.
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Create a `.env` in project root with:
- `MONDAY_API_TOKEN` (required)
- `DEALS_BOARD_ID` (recommended)
- `WORK_ORDERS_BOARD_ID` (optional)
- Optional column overrides: `DEALS_SECTOR_COLUMN`, `DEALS_VALUE_COLUMN`, `DEALS_CLOSE_DATE_COLUMN`

Run the demo
```bash
python run_agent.py
```

Notes
- The agent uses heuristics to guess column roles; when guesses are incorrect, set the column env vars to the actual column ids used in your monday import.
- This prototype focuses on read-only analysis and data-quality transparency.

Next steps
- Add a lightweight web UI for conversational queries and column mapping.
- Add tests and CI, and a Docker deployment for the hosted prototype.

Deployment (Docker)
1. Build the image:
```bash
docker build -t skylark-bi-agent:latest .
```
2. Run with env vars (recommended keep token out of source):
```bash
docker run -e MONDAY_API_TOKEN="$MONDAY_API_TOKEN" -e DEALS_BOARD_ID="$DEALS_BOARD_ID" -p 5000:5000 skylark-bi-agent:latest
```

Local dev with docker-compose:
```bash
export MONDAY_API_TOKEN=your_token
export DEALS_BOARD_ID=5030843520
docker-compose up --build
```

Heroku / cloud: Use the included `Procfile` and push to a container-friendly host that supports Gunicorn. Ensure environment variables are configured in the host.

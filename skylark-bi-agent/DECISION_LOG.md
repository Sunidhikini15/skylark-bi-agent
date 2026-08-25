# Decision Log — Monday BI Agent (Skylark Drones)

Summary of key assumptions, trade-offs, and next steps (concise).

Assumptions
- The imported monday.com boards for Deals and Work Orders contain columns that can be identified by heuristics (names, sample values).
- The agent reads boards in read-only mode; no writes to monday.com are performed.
- Column ids may differ between installations; environment overrides are provided to map columns when autodiscovery fails.

Trade-offs
- Time vs. robustness: prioritized a simple, repeatable ETL and parsing heuristics (date parsing via `dateutil`, money via regex). This is fast to implement but may mis-classify highly irregular formats.
- No full schema mapping UI: chosen to implement heuristics and env-var overrides rather than an interactive column-mapping UI to meet the timebox.

What I'd do with more time
- Add an interactive column-mapping UI (web) to let users confirm/rename columns after import.
- Improve money parsing with locale awareness and currency normalization.
- Add unit tests and CI; add more robust retry/backoff and rate-limit handling for large boards.

Leadership updates interpretation
- "Prepare data for leadership updates" was interpreted as: provide cleaned, aggregated metrics (pipeline totals, sector breakdowns) and surface data-quality caveats so leaders can trust the numbers. This prototype focuses on automated aggregation plus a data-quality report.

Notes
- Environment variables supported: `MONDAY_API_TOKEN`, `DEALS_BOARD_ID`, `WORK_ORDERS_BOARD_ID`, optional `DEALS_SECTOR_COLUMN`, `DEALS_VALUE_COLUMN`, `DEALS_CLOSE_DATE_COLUMN`.
- Decision log kept intentionally short.

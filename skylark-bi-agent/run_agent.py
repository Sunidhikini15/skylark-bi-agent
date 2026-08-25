import os
import json
from dotenv import load_dotenv
from src.monday_client import MondayClient
from src.etl import normalize_items, discover_column_samples, guess_field_types_from_samples, data_quality_summary
from src.bi_agent import total_pipeline_value, sector_breakdown
from datetime import datetime


load_dotenv()


def current_year_quarter():
    now = datetime.utcnow()
    q = (now.month - 1) // 3 + 1
    return now.year, q


def demo_energy_pipeline():
    client = MondayClient()

    # load saved mapping if present (saved by web UI)
    proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    mapping_file = os.path.join(proj_root, 'mappings.json')
    mapping = {}
    try:
        with open(mapping_file, 'r', encoding='utf-8') as fh:
            mapping = json.load(fh)
    except Exception:
        mapping = {}

    deals_board = os.getenv("DEALS_BOARD_ID") or client.deals_board_id

    if not deals_board:
        print("DEALS_BOARD_ID not set in environment. Set it and retry.")
        return

    print("Fetching deals from monday.com...")
    items = client.get_all_board_items(deals_board)

    # Attempt to autodiscover columns from samples returned by monday
    samples = discover_column_samples(items)
    guesses = guess_field_types_from_samples(samples)

    # Allow environment overrides, else saved mapping, otherwise use guesses
    sector_col = os.getenv("DEALS_SECTOR_COLUMN") or mapping.get('sector_col') or guesses.get("best_sector")
    value_col = os.getenv("DEALS_VALUE_COLUMN") or mapping.get('value_col') or (guesses.get("money_fields") or [None])[0]
    close_col = os.getenv("DEALS_CLOSE_DATE_COLUMN") or mapping.get('close_col') or (guesses.get("date_fields") or [None])[0]

    if mapping:
        print("Using saved column mapping:", mapping)

    print("Autodiscovered columns:")
    print(f" - sector: {sector_col}")
    print(f" - value: {value_col}")
    print(f" - close_date: {close_col}")

    # Print quick data-quality summary
    dq = data_quality_summary(items)
    print("\nData quality samples:")
    for cid, info in list(dq.items())[:8]:
        print(f" - {cid}: missing={info['missing']}/{info['total_rows']}, uniques={info['unique_count']}")

    normalized = normalize_items(
        items,
        date_fields=[c for c in ([close_col] if close_col else [])],
        money_fields=[c for c in ([value_col] if value_col else [])]
    )

    year, quarter = current_year_quarter()

    res = total_pipeline_value(
        normalized,
        sector_field=sector_col,
        value_field=value_col,
        year=year,
        quarter=quarter
    )

    print(f"Pipeline total for sector 'energy' in Q{quarter} {year}: ${res['total']:,.2f}")
    print(f"Missing values encountered: {res['missing_values']}")

    breakdown = sector_breakdown(
        normalized,
        sector_field=sector_col,
        value_field=value_col,
        year=year,
        quarter=quarter
    )

    print("\nTop sectors this quarter:")
    for row in breakdown[:5]:
        print(f" - {row['sector']}: ${row['total']:,.2f} ({row['count']} deals)")


if __name__ == '__main__':
    demo_energy_pipeline()

from collections import defaultdict
from datetime import datetime


def quarter_of_date(dt: datetime):
    return (dt.month - 1) // 3 + 1


def total_pipeline_value(normalized_deals, sector_field, value_field, year=None, quarter=None):
    """
    Sum `value_field__num` for deals matching `sector_field` (text), optionally filtered by year and quarter on `close_date__dt`.

    `normalized_deals` is a list of dicts from `normalize_items`.
    """
    total = 0.0
    missing_values = 0

    for d in normalized_deals:
        sector = d.get(sector_field)
        val = d.get(f"{value_field}__num")
        dt = d.get("close_date__dt")

        if sector is None:
            continue

        if year or quarter:
            if not dt:
                continue
            if year and dt.year != year:
                continue
            if quarter and quarter_of_date(dt) != quarter:
                continue

        if val is None:
            missing_values += 1
            continue

        try:
            total += float(val)
        except Exception:
            missing_values += 1

    return {
        "total": total,
        "missing_values": missing_values
    }


def sector_breakdown(normalized_deals, sector_field, value_field, year=None, quarter=None):
    by_sector = defaultdict(float)
    counts = defaultdict(int)

    for d in normalized_deals:
        sector = (d.get(sector_field) or "Unknown").strip()
        val = d.get(f"{value_field}__num")
        dt = d.get("close_date__dt")

        if year or quarter:
            if not dt:
                continue
            if year and dt.year != year:
                continue
            if quarter and quarter_of_date(dt) != quarter:
                continue

        if val is None:
            continue

        try:
            by_sector[sector] += float(val)
            counts[sector] += 1
        except Exception:
            continue

    result = []
    for s, tot in by_sector.items():
        result.append({"sector": s, "total": tot, "count": counts[s]})

    # sort descending by total
    result.sort(key=lambda x: x["total"], reverse=True)

    return result

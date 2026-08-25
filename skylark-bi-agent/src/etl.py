from dateutil import parser as dateparser
import re


def columns_to_dict(column_values):
    """
    Convert monday `column_values` (list of dicts) into a dict mapping id -> {'text', 'value'}
    """
    out = {}

    for col in column_values:
        cid = col.get("id")
        out[cid] = {
            "text": col.get("text"),
            "value": col.get("value")
        }

    return out


def parse_date(value):
    if not value:
        return None

    try:
        return dateparser.parse(value)
    except Exception:
        return None


def parse_money(text):
    if text is None:
        return None

    # Remove non-numeric, keep dot and minus
    s = re.sub(r"[^0-9.\-]","", str(text))

    try:
        return float(s) if s != "" else None
    except Exception:
        return None


def normalize_items(items, date_fields=None, money_fields=None):
    """
    Normalize a list of monday items into a list of dicts with flattened columns.

    - `date_fields` and `money_fields` are iterables of column ids or keys to coerce.
    """
    date_fields = set(date_fields or [])
    money_fields = set(money_fields or [])

    normalized = []

    for item in items:
        row = {
            "id": item.get("id"),
            "name": item.get("name")
        }

        cols = columns_to_dict(item.get("column_values", []))

        # copy raw texts
        for cid, val in cols.items():
            row[cid] = val.get("text")

        # coerce dates
        for df in date_fields:
            if df in row:
                row[f"{df}__dt"] = parse_date(row.get(df))

        # coerce money
        for mf in money_fields:
            if mf in row:
                row[f"{mf}__num"] = parse_money(row.get(mf))

        normalized.append(row)

    return normalized


def discover_column_samples(items, sample_n=100):
    """
    Return a mapping of column_id -> list of sample text values (non-empty), up to `sample_n` samples.
    """
    samples = {}

    for item in items:
        cols = columns_to_dict(item.get("column_values", []))

        for cid, val in cols.items():
            txt = val.get("text")
            if txt is None or txt == "":
                continue
            lst = samples.setdefault(cid, [])
            if len(lst) < sample_n:
                lst.append(txt)

    return samples


def guess_field_types_from_samples(samples):
    """
    Given samples mapping from `discover_column_samples`, guess which columns are dates, money, or likely sector.

    Returns: dict with keys `date_fields`, `money_fields`, `text_candidates` (list), and `best_sector` (optional)
    """
    date_fields = []
    money_fields = []
    text_candidates = []

    # heuristics
    sector_keywords = ["sector", "industry", "vertical", "market"]
    best_sector = None

    for cid, vals in samples.items():
        date_hits = 0
        money_hits = 0
        text_tokens = []

        for v in vals[:50]:
            if parse_date(v) is not None:
                date_hits += 1
            if parse_money(v) is not None:
                money_hits += 1
            text_tokens.append(v.lower())

        # decide
        if date_hits >= max(1, len(vals) * 0.25):
            date_fields.append(cid)
            continue

        if money_hits >= max(1, len(vals) * 0.25):
            money_fields.append(cid)
            continue

        text_candidates.append(cid)

        # check for sector-like names by inspecting sample values and cid
        joined = " ".join(text_tokens)
        lcid = cid.lower() if cid else ""
        if any(k in lcid for k in sector_keywords) or any(k in joined for k in sector_keywords):
            best_sector = cid

    return {
        "date_fields": date_fields,
        "money_fields": money_fields,
        "text_candidates": text_candidates,
        "best_sector": best_sector,
    }


def data_quality_summary(items, column_ids=None):
    """
    Simple data-quality summary for provided column ids (or auto-discover).

    Returns a dict mapping column_id -> {total, missing, unique_count, sample_values}
    """
    samples = discover_column_samples(items, sample_n=200)

    # if column_ids provided include others
    all_cols = set(samples.keys())
    if column_ids:
        all_cols.update(column_ids)

    summary = {}

    for cid in sorted(all_cols):
        total = 0
        missing = 0
        uniques = set()
        date_parsable = 0
        money_parsable = 0

        for item in items:
            cols = columns_to_dict(item.get("column_values", []))
            total += 1
            txt = None
            if cid in cols:
                txt = cols[cid].get("text")

            if not txt:
                missing += 1
            else:
                uniques.add(txt)
                # parsability checks
                if parse_date(txt) is not None:
                    date_parsable += 1
                if parse_money(txt) is not None:
                    money_parsable += 1

        summary[cid] = {
            "total_rows": total,
            "missing": missing,
            "unique_count": len(uniques),
            "sample_values": samples.get(cid, [])[:5]
        }

        # add parsability diagnostics
        if total > 0:
            summary[cid]["date_parsable"] = date_parsable
            summary[cid]["date_parsable_pct"] = round(100.0 * date_parsable / (total - missing), 1) if (total - missing) > 0 else 0.0
            summary[cid]["money_parsable"] = money_parsable
            summary[cid]["money_parsable_pct"] = round(100.0 * money_parsable / (total - missing), 1) if (total - missing) > 0 else 0.0

    return summary

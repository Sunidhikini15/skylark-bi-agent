import re
from datetime import datetime
from src.etl import normalize_items
from src.bi_agent import total_pipeline_value, sector_breakdown


def parse_quarter_text(text):
    text = text.lower()
    now = datetime.utcnow()
    if 'this quarter' in text or 'current quarter' in text:
        return now.year, (now.month - 1) // 3 + 1
    m = re.search(r'q([1-4])\s*(\d{4})', text, re.I)
    if m:
        return int(m.group(2)), int(m.group(1))
    m = re.search(r'(\d{4})', text)
    if m:
        return int(m.group(1)), None
    return None, None


def extract_sector(text):
    # naive extraction: look for 'energy' or other known sectors mentioned
    for sector in ['energy', 'health', 'finance', 'utilities', 'construction']:
        if sector in text.lower():
            return sector
    return None


def answer_query(query, client, mapping=None):
    """Answer simple founder-level BI queries using monday data.

    `mapping` is optional dict with keys sector_col, value_col, close_col.
    """
    q = query.lower()

    # determine intent
    if 'pipeline' in q or 'pipeline value' in q or 'how' in q and 'pipeline' in q:
        intent = 'pipeline_value'
    elif 'work order' in q or 'work orders' in q:
        intent = 'work_orders'
    else:
        intent = 'pipeline_value'

    # parse quarter and sector
    year, quarter = parse_quarter_text(q)
    sector = extract_sector(q)

    # fallback: use current quarter
    if intent == 'pipeline_value':
        board_id = mapping.get('deals_board') if mapping else None
        if not board_id:
            board_id = client.deals_board_id

        items = client.get_all_board_items(board_id)

        sector_col = mapping.get('sector_col') if mapping else None
        value_col = mapping.get('value_col') if mapping else None
        close_col = mapping.get('close_col') if mapping else None

        normalized = normalize_items(items, date_fields=[c for c in ([close_col] if close_col else [])], money_fields=[c for c in ([value_col] if value_col else [])])

        if sector is None:
            # if no sector in query, try to respond with total pipeline
            res = total_pipeline_value(normalized, sector_field=sector_col or 'sector', value_field=value_col or 'value', year=year, quarter=quarter)
            return f"Total pipeline value for Q{quarter} {year} is ${res['total']:,.2f} (missing values: {res['missing_values']})"

        res = total_pipeline_value(normalized, sector_field=sector_col or 'sector', value_field=value_col or 'value', year=year, quarter=quarter)
        return f"Pipeline for sector '{sector}' in Q{quarter} {year}: ${res['total']:,.2f} (missing values: {res['missing_values']})"

    if intent == 'work_orders':
        board_id = mapping.get('work_orders_board') if mapping else None
        if not board_id:
            board_id = client.work_orders_board_id

        items = client.get_all_board_items(board_id)
        # simple count
        return f"Total work orders: {len(items)}"

    return "Sorry, I couldn't interpret that question."

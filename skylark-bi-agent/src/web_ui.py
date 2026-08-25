from flask import Flask, render_template, request, redirect, url_for, jsonify
from dotenv import load_dotenv
import json
import os

from src.etl import discover_column_samples, guess_field_types_from_samples, data_quality_summary
from src.chat_agent import answer_query


# Try to load .env from project root explicitly to ensure values are available
proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
env_path = os.path.join(proj_root, '.env')
load_dotenv(env_path)
load_dotenv()

templates_dir = os.path.join(proj_root, 'templates')
app = Flask(__name__, template_folder=templates_dir)

# storage for submitted mappings
MAPPING_FILE = os.path.join(proj_root, 'mappings.json')


def save_mapping(mapping):
    try:
        with open(MAPPING_FILE, 'w', encoding='utf-8') as fh:
            json.dump(mapping, fh, indent=2)
    except Exception:
        pass


def load_mapping():
    try:
        with open(MAPPING_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return {}


@app.route('/')
def index():
    return redirect(url_for('map_columns'))


@app.route('/map', methods=['GET', 'POST'])
def map_columns():
    # Require MONDAY_API_TOKEN; show a helpful message if missing instead of raising
    if not os.getenv('MONDAY_API_TOKEN'):
        safe_context = {
            'samples': {},
            'guesses': {'best_sector': None, 'money_fields': [], 'date_fields': []},
            'dq': {},
            'mapping': {},
        }
        return render_template('map_columns.html', error='MONDAY_API_TOKEN not set in environment; add it to .env or set the env var and restart the app', **safe_context)

    # Import MondayClient lazily after loading environment variables
    try:
        from src.monday_client import MondayClient
        client = MondayClient()
    except Exception as e:
        safe_context = {
            'samples': {},
            'guesses': {'best_sector': None, 'money_fields': [], 'date_fields': []},
            'dq': {},
            'mapping': {},
        }
        return render_template('map_columns.html', error=f'Monday client init error: {e}', **safe_context)

    board_id = os.getenv('DEALS_BOARD_ID') or client.deals_board_id

    if request.method == 'POST':
        mapping = {
            'sector_col': request.form.get('sector_col') or None,
            'value_col': request.form.get('value_col') or None,
            'close_col': request.form.get('close_col') or None,
        }
        save_mapping(mapping)
        safe_context = {
            'samples': {},
            'guesses': {'best_sector': None, 'money_fields': [], 'date_fields': []},
            'dq': {},
            'mapping': mapping,
        }
        return render_template('map_columns.html', submitted=True, **safe_context)

    if not board_id:
        safe_context = {
            'samples': {},
            'guesses': {'best_sector': None, 'money_fields': [], 'date_fields': []},
            'dq': {},
            'mapping': {},
        }
        return render_template('map_columns.html', error='DEALS_BOARD_ID not set in environment', **safe_context)

    items = client.get_all_board_items(board_id)
    samples = discover_column_samples(items)
    guesses = guess_field_types_from_samples(samples)
    dq = data_quality_summary(items)

    return render_template(
        'map_columns.html',
        samples=samples,
        guesses=guesses,
        dq=dq,
        mapping=load_mapping()
    )


@app.route('/mapping', methods=['GET'])
def mapping():
    return jsonify(load_mapping())


@app.route('/chat', methods=['GET', 'POST'])
def chat():
    mapping = load_mapping()

    if request.method == 'POST':
        question = request.form.get('question')
        # lazy import client
        try:
            from src.monday_client import MondayClient
            client = MondayClient()
        except Exception as e:
            return render_template('chat.html', error=f'Failed to init Monday client: {e}', mapping=mapping)

        answer = answer_query(question, client, mapping={
            'sector_col': mapping.get('sector_col'),
            'value_col': mapping.get('value_col'),
            'close_col': mapping.get('close_col'),
            'deals_board': os.getenv('DEALS_BOARD_ID') or client.deals_board_id,
            'work_orders_board': os.getenv('WORK_ORDERS_BOARD_ID') or client.work_orders_board_id,
        })

        return render_template('chat.html', question=question, answer=answer, mapping=mapping)

    return render_template('chat.html', mapping=mapping)


@app.route('/app-embed')
def app_embed():
    """Endpoint intended to be loaded inside a monday.com iframe app.

    monday will send query params like `boardId`, `itemId`, and `context` depending on the app type.
    """
    board_id = request.args.get('boardId') or request.args.get('board_id')
    item_id = request.args.get('itemId') or request.args.get('item_id')

    # show a small embedded UI that lets a user ask BI questions scoped to this board
    return render_template('app_embed.html', board_id=board_id, item_id=item_id)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

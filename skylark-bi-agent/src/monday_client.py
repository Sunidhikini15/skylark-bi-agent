import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv


load_dotenv()


class MondayClient:

    def __init__(self):
        self.token = os.getenv("MONDAY_API_TOKEN")
        self.url = "https://api.monday.com/v2"

        if not self.token:
            raise ValueError(
                "MONDAY_API_TOKEN is missing from the .env file."
            )

        self.headers = {
            "Authorization": self.token,
            "Content-Type": "application/json"
        }

        # Use a Session with retries/backoff to be resilient to transient errors
        self.session = requests.Session()
        retries = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        # Optional: board ids from environment for convenience
        self.deals_board_id = os.getenv("DEALS_BOARD_ID")
        self.work_orders_board_id = os.getenv("WORK_ORDERS_BOARD_ID")

    def execute(self, query, variables=None):
        """
        Execute a GraphQL query against Monday.com.
        """

        try:
            response = self.session.post(
                self.url,
                json={
                    "query": query,
                    "variables": variables or {}
                },
                headers=self.headers,
                timeout=30
            )
        except requests.RequestException as exc:
            raise RuntimeError(f"Network error when contacting Monday API: {exc}")

        print("\n--- Monday API DEBUG ---")
        print("HTTP Status:", response.status_code)
        print("------------------------")

        if response.status_code != 200:
            # attempt to show useful diagnostics
            body = None
            try:
                body = response.text
            except Exception:
                body = "<unreadable response>"

            raise RuntimeError(
                f"Monday API returned HTTP {response.status_code}: {body}"
            )

        try:
            result = response.json()
        except ValueError:
            raise RuntimeError("Monday API returned non-JSON response")

        if "errors" in result and result["errors"]:
            raise RuntimeError(
                f"Monday GraphQL error: {result['errors']}"
            )

        return result["data"]

    def get_current_user(self):
        """
        Test Monday authentication.
        """

        query = """
        query {
            me {
                id
                name
                email
            }
        }
        """

        return self.execute(query)

    def get_board(self, board_id):
        """
        Get board information and column metadata.
        """

        query = """
        query ($board_id: ID!) {
            boards(ids: [$board_id]) {
                id
                name
                columns {
                    id
                    title
                    type
                }
            }
        }
        """

        return self.execute(
            query,
            {
                "board_id": str(board_id)
            }
        )

    def get_board_columns(self, board_id):
        """
        Return columns metadata for a given board id.
        """

        query = """
        query ($board_id: ID!) {
            boards(ids: [$board_id]) {
                columns {
                    id
                    title
                    type
                }
            }
        }
        """

        result = self.execute(
            query,
            {"board_id": str(board_id)}
        )

        boards = result.get("boards") or []

        if not boards:
            return []

        return boards[0].get("columns", [])

    def get_board_items(self, board_id, limit=100):
        """
        Get the first page of items from a Monday board.
        """

        query = """
        query ($board_id: ID!, $limit: Int!) {

            boards(ids: [$board_id]) {

                id
                name

                items_page(limit: $limit) {

                    cursor

                    items {

                        id
                        name

                        column_values {
                            id
                            text
                            value
                        }

                    }
                }
            }
        }
        """

        return self.execute(
            query,
            {
                "board_id": str(board_id),
                "limit": limit
            }
        )

    def get_next_items_page(self, cursor, limit=100):
        """
        Get the next page of board items using a cursor.
        """

        query = """
        query ($cursor: String!, $limit: Int!) {

            next_items_page(
                cursor: $cursor,
                limit: $limit
            ) {

                cursor

                items {

                    id
                    name

                    column_values {
                        id
                        text
                        value
                    }

                }
            }
        }
        """

        return self.execute(
            query,
            {
                "cursor": cursor,
                "limit": limit
            }
        )

    def get_all_board_items(self, board_id):
        """
        Retrieve ALL items from a Monday board.

        Handles cursor-based pagination automatically.
        """

        all_items = []

        print("\nFetching board items...")

        # Get first page
        result = self.get_board_items(board_id, limit=100)

        boards = result.get("boards") or []
        if not boards:
            print("No boards returned for id", board_id)
            return all_items

        board = boards[0]

        items_page = board.get("items_page") or {}
        items = items_page.get("items", [])
        cursor = items_page.get("cursor")

        all_items.extend(items)

        print(f"Fetched {len(items)} items (page 1)")

        # Continue fetching pages
        page = 2
        while cursor:
            result = self.get_next_items_page(cursor, limit=100)

            items_page = result.get("next_items_page") or {}
            items = items_page.get("items", [])

            cursor = items_page.get("cursor")

            all_items.extend(items)

            print(f"Fetched {len(items)} items (page {page}); {len(all_items)} total")
            page += 1

        print(f"\nFinished! Total items fetched: {len(all_items)}")

        return all_items
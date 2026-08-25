import os
from dotenv import load_dotenv
from src.monday_client import MondayClient


# Load .env
load_dotenv()


# Get Deals board ID
board_id = os.getenv("DEALS_BOARD_ID")


if not board_id:
    raise ValueError(
        "DEALS_BOARD_ID is missing from the .env file."
    )


# Create Monday client
client = MondayClient()


# Fetch ALL Deals
items = client.get_all_board_items(
    board_id
)


print("\n================================")
print("DEALS FETCH TEST")
print("================================")

print(
    f"Total Deals fetched: {len(items)}"
)


# Show first 3 deals
print("\nFIRST 3 DEALS")
print("================================")

for item in items[:3]:

    print("\nDeal ID:", item["id"])

    print(
        "Deal Name:",
        item["name"]
    )

    print("Columns:")

    for column in item["column_values"]:

        print(
            f"  {column['id']} "
            f"→ {column['text']}"
        )


print("\n================================")
print("SUCCESS")
print("================================")
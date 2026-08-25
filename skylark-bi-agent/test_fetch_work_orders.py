import os
from dotenv import load_dotenv
from src.monday_client import MondayClient


# Load .env
load_dotenv()


# Get Work Orders board ID
board_id = os.getenv("WORK_ORDERS_BOARD_ID")


if not board_id:
    raise ValueError(
        "WORK_ORDERS_BOARD_ID is missing from the .env file."
    )


# Create Monday client
client = MondayClient()


# Fetch ALL Work Orders
items = client.get_all_board_items(
    board_id
)


print("\n================================")
print("WORK ORDERS FETCH TEST")
print("================================")

print(
    f"Total Work Orders fetched: {len(items)}"
)


# Show first 3 work orders
print("\nFIRST 3 WORK ORDERS")
print("================================")

for item in items[:3]:

    print("\nWork Order ID:", item["id"])

    print(
        "Work Order Name:",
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
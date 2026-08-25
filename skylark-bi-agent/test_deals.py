import os
from dotenv import load_dotenv
from src.monday_client import MondayClient


# Load variables from .env
load_dotenv()


# Get Deals board ID
board_id = os.getenv("DEALS_BOARD_ID")


# Check whether board ID exists
print("Deals Board ID:", repr(board_id))


if not board_id:
    raise ValueError(
        "DEALS_BOARD_ID is missing from the .env file."
    )


# Create Monday client
client = MondayClient()


# Get board information
result = client.get_board(board_id)


# Check whether Monday returned a board
if not result.get("boards"):
    raise ValueError(
        "No board was returned. Check that the Deals Board ID is correct "
        "and that your Monday account has access to the board."
    )


# Get the first board
board = result["boards"][0]


# Display board information
print("\n================================")
print("DEALS BOARD")
print("================================")

print("Board Name:", board["name"])
print("Board ID:", board["id"])


# Display columns
print("\n================================")
print("COLUMNS")
print("================================")

for column in board["columns"]:
    print(
        f"ID: {column['id']} | "
        f"Name: {column['title']} | "
        f"Type: {column['type']}"
    )


print("\n================================")
print("SUCCESS")
print("================================")

print("Successfully connected to the Deals board!")
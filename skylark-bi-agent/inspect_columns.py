from src.monday_client import MondayClient

client = MondayClient()

print("\n" + "=" * 50)
print("DEALS BOARD COLUMNS")
print("=" * 50)

deals_columns = client.get_board_columns(client.deals_board_id)

for column in deals_columns:
    print(f"ID: {column['id']}")
    print(f"Name: {column['title']}")
    print(f"Type: {column['type']}")
    print("-" * 30)


print("\n" + "=" * 50)
print("WORK ORDERS BOARD COLUMNS")
print("=" * 50)

work_order_columns = client.get_board_columns(client.work_orders_board_id)

for column in work_order_columns:
    print(f"ID: {column['id']}")
    print(f"Name: {column['title']}")
    print(f"Type: {column['type']}")
    print("-" * 30)
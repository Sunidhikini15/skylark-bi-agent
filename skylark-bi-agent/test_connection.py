from src.monday_client import MondayClient


client = MondayClient()

user = client.get_current_user()

print("Connected successfully!")
print()
print("Monday user:")
print(user)
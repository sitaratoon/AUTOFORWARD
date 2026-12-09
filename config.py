import os

API_ID = int(os.environ.get("API_ID", "24147922"))
API_HASH = os.environ.get("API_HASH", "3ce94689cd378835681a4b0f8b60ee0e")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "7707522221:AAHOF0tTZOYa9Ctg7QflLtZLvcI4-YvnfZg")
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://Kdramast:Kdramast@cluster0.uhf52.mongodb.net/?retryWrites=true&w=majority")
DB_NAME = os.environ.get("DB_NAME", "autoforward_db")
ADMIN_IDS = [
    int(x.strip())
    for x in os.environ.get("ADMIN_IDS", "6692613520").split(",")
    if x.strip().isdigit()
]
PORT = int(os.environ.get("PORT", "8080"))

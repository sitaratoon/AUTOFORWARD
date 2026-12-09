import os

API_ID = int(os.environ.get("API_ID", "18946488"))
API_HASH = os.environ.get("API_HASH", "c163d4e28e63196c3806cf3b9b2885de")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8791531964:AAEZjvvpK-n-eMKA2mEXZtWJRLGwylfNnPg")
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://Kdramast:Kdramast@cluster0.uhf52.mongodb.net/?retryWrites=true&w=majority")
DB_NAME = os.environ.get("DB_NAME", "autoforward_db")
ADMIN_IDS = [
    int(x.strip())
    for x in os.environ.get("ADMIN_IDS", "6692613520 7273593616").split(",")
    if x.strip().isdigit()
]
PORT = int(os.environ.get("PORT", "8080"))

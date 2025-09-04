import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent

LOG_DIR = BASE_DIR / "data" / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

bot_token = os.getenv("BOT_TOKEN")
support_group_id = int(os.getenv("SUPPORT_GROUP_ID"))
admin = int(os.getenv("ADMIN"))
psql_database_url = os.getenv("PSQL_DATABASE_URL")

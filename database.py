import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlmodel import SQLModel, create_engine

load_dotenv()

MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "fastapi")

# Quote password so special characters in the URL are safe
DATABASE_URL = (
    f"mysql+mysqlclient://{MYSQL_USER}:{quote_plus(MYSQL_PASSWORD)}"
    f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
    )

def init_db() -> None:
    SQLModel.metadata.create_all(engine)
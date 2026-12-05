
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# SQLite is the default database.
# You can change DATABASE_URL later to connect to MySQL.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///database/medical_assistant.db"
)

# SQLite needs this setting for Flask's threaded environment.
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False


engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

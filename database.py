import json
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


BASE_DIR = Path(__file__).resolve().parent


class Base(DeclarativeBase):
    pass


def load_config(config_path=None):
    path = Path(config_path) if config_path else BASE_DIR / "config.json"

    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object")

    database_url = config.get("database_url")

    if not isinstance(database_url, str) or not database_url.strip():
        raise ValueError("database_url must be a non-empty string")

    if not database_url.startswith("sqlite:///"):
        raise ValueError("Only SQLite database URLs are supported")

    if not isinstance(config.get("application_name"), str):
        raise ValueError("application_name must be a string")

    if not isinstance(config.get("debug"), bool):
        raise ValueError("debug must be true or false")

    return config


def get_engine(database_url):
    if not isinstance(database_url, str) or not database_url.startswith("sqlite:///"):
        raise ValueError("A valid SQLite database URL is required")

    return create_engine(
        database_url,
        connect_args={"check_same_thread": False}
    )


def get_session_factory(engine):
    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False
    )
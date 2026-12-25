
import json
import pytest

from sqlalchemy import text

from database import (
    load_config,
    get_engine,
    get_session_factory
)


def create_config_file(tmp_path, data):
    config_file = tmp_path / "test_config.json"
    config_file.write_text(
        json.dumps(data),
        encoding="utf-8"
    )
    return config_file


def test_load_valid_config(tmp_path):
    config_file = create_config_file(
        tmp_path,
        {
            "database_url": "sqlite:///test.db",
            "application_name": "Test Library",
            "debug": True
        }
    )

    config = load_config(config_file)

    assert config["application_name"] == "Test Library"
    assert config["debug"] is True


def test_load_config_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "missing.json")


def test_load_invalid_json(tmp_path):
    config_file = tmp_path / "invalid.json"
    config_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_config(config_file)


def test_config_must_be_dictionary(tmp_path):
    config_file = tmp_path / "list.json"
    config_file.write_text('["invalid"]', encoding="utf-8")

    with pytest.raises(ValueError, match="JSON object"):
        load_config(config_file)


@pytest.mark.parametrize("database_url", [None, "", 123])
def test_invalid_database_url_in_config(tmp_path, database_url):
    config_file = create_config_file(
        tmp_path,
        {
            "database_url": database_url,
            "application_name": "Test Library",
            "debug": False
        }
    )

    with pytest.raises(ValueError, match="database_url"):
        load_config(config_file)


def test_unsupported_database_type(tmp_path):
    config_file = create_config_file(
        tmp_path,
        {
            "database_url": "mysql://localhost/library",
            "application_name": "Test Library",
            "debug": False
        }
    )

    with pytest.raises(ValueError, match="Only SQLite"):
        load_config(config_file)


def test_invalid_application_name(tmp_path):
    config_file = create_config_file(
        tmp_path,
        {
            "database_url": "sqlite:///test.db",
            "application_name": 123,
            "debug": False
        }
    )

    with pytest.raises(ValueError, match="application_name"):
        load_config(config_file)


@pytest.mark.parametrize("debug_value", ["true", 1, None])
def test_invalid_debug_value(tmp_path, debug_value):
    config_file = create_config_file(
        tmp_path,
        {
            "database_url": "sqlite:///test.db",
            "application_name": "Test Library",
            "debug": debug_value
        }
    )

    with pytest.raises(ValueError, match="debug"):
        load_config(config_file)


@pytest.mark.parametrize(
    "database_url",
    [None, "", "mysql://localhost/library", 123]
)
def test_get_engine_rejects_invalid_url(database_url):
    with pytest.raises(ValueError, match="SQLite"):
        get_engine(database_url)


def test_get_engine_creates_sqlite_database(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'engine_test.db'}"

    engine = get_engine(database_url)

    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1")).scalar()

    assert result == 1

    engine.dispose()


def test_get_session_factory_creates_working_session(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'session_test.db'}"

    engine = get_engine(database_url)
    Session = get_session_factory(engine)

    with Session() as session:
        result = session.execute(text("SELECT 1")).scalar()

    assert result == 1

    engine.dispose()

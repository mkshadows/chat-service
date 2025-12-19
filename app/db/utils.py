from pathlib import Path

from sqlalchemy.engine.url import make_url


def ensure_sqlite_directory(database_url: str) -> None:
    try:
        url = make_url(database_url)
    except Exception:
        return

    if not str(url.drivername).startswith("sqlite"):
        return

    db_path = url.database
    if not db_path or db_path == ":memory:":
        return

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

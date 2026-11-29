import logging
import os
import time
from urllib.parse import parse_qs, unquote, urlparse

import pyodbc

logger = logging.getLogger(__name__)


def get_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    parsed = urlparse(database_url)
    query = parse_qs(parsed.query)

    driver = query.get(
        "driver",
        ["ODBC Driver 18 for SQL Server"]
    )[0]

    trust_certificate = query.get(
        "TrustServerCertificate",
        ["yes"]
    )[0]

    server = parsed.hostname
    if parsed.port:
        server = f"{server},{parsed.port}"

    connection_string = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={parsed.path.lstrip('/')};"
        f"UID={unquote(parsed.username or '')};"
        f"PWD={unquote(parsed.password or '')};"
        f"Encrypt=yes;"
        f"TrustServerCertificate={trust_certificate};"
        f"Connection Timeout=15;"
    )

    for attempt in range(1, 4):
        try:
            return pyodbc.connect(connection_string)
        except pyodbc.Error:
            if attempt == 3:
                logger.exception(
                    "Database connection failed after 3 attempts"
                )
                raise

            delay = 2 ** attempt
            logger.warning(
                "Database connection attempt %s failed; retrying in %s seconds",
                attempt,
                delay,
            )
            time.sleep(delay)

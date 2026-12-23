"""Prepare the games schema, apply Alembic migrations, then ensure the shared score row.

Initialization order:
1. Wait until MySQL accepts connections.
2. The empty `games` schema is created by MYSQL_DATABASE on first start.
   This script also runs CREATE DATABASE IF NOT EXISTS when the account is allowed to.
3. Alembic upgrade creates or updates the tables.
4. Insert the shared score row only when it is missing. An existing score is left unchanged.
"""

import os
import sys

import pymysql
from alembic import command
from alembic.config import Config

from db import DatabaseError, wait_for_database


def ensure_schema():
    host = os.environ.get("MYSQL_HOST", "127.0.0.1")
    port = int(os.environ.get("MYSQL_PORT", "3306"))
    user = os.environ.get("MYSQL_USER")
    password = os.environ.get("MYSQL_PASSWORD", "")
    database = os.environ.get("MYSQL_DATABASE", "games")
    try:
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset="utf8mb4",
            autocommit=True,
        )
    except pymysql.MySQLError:
        # The application user may be limited to the games schema.
        # MYSQL_DATABASE creates that empty schema on first start.
        return

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    except pymysql.MySQLError:
        pass
    finally:
        connection.close()


def ensure_score_row():
    from db import connect

    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO users_scores (id, score) VALUES (1, 0) "
                "ON DUPLICATE KEY UPDATE id = id"
            )
        connection.commit()
    finally:
        connection.close()


def main():
    try:
        ensure_schema()
        wait_for_database()
        config = Config(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alembic.ini"))
        command.upgrade(config, "head")
        ensure_score_row()
    except DatabaseError as e:
        print(f"Migration failed: {e}", file=sys.stderr)
        sys.exit(1)
    print("Database is ready.")


if __name__ == "__main__":
    main()

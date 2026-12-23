import os
import time

import pymysql
from pymysql.cursors import DictCursor


class DatabaseError(Exception):
    pass


def settings():
    password = os.environ.get("MYSQL_PASSWORD")
    user = os.environ.get("MYSQL_USER")
    if not user or password is None or password == "":
        raise DatabaseError("database connection settings are missing")
    return {
        "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.environ.get("MYSQL_PORT", "3306")),
        "user": user,
        "password": password,
        "database": os.environ.get("MYSQL_DATABASE", "games"),
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
        "connect_timeout": int(os.environ.get("MYSQL_CONNECT_TIMEOUT", "5")),
    }


def connect():
    try:
        return pymysql.connect(**settings())
    except DatabaseError:
        raise
    except pymysql.MySQLError as e:
        raise DatabaseError(f"cannot connect to MySQL ({e})") from e


def wait_for_database(timeout_seconds=None):
    timeout = timeout_seconds
    if timeout is None:
        timeout = int(os.environ.get("DB_WAIT_SECONDS", "60"))
    deadline = time.time() + timeout
    last_error = None
    while time.time() < deadline:
        try:
            connection = connect()
            connection.close()
            return
        except DatabaseError as e:
            last_error = e
            time.sleep(2)
    raise DatabaseError(f"MySQL was not ready in time ({last_error})")

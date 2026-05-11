"""SQLite 连接管理"""

import sqlite3
from contextlib import contextmanager
from config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """获取 SQLite 连接（每次请求调用后关闭）"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    """SQLite 连接上下文管理器，自动关闭连接"""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def run_migration(sql: str) -> None:
    """执行数据库迁移 SQL"""
    with get_db() as conn:
        conn.execute(sql)
        conn.commit()

import re
import sqlite3
import threading

import config

_connection = None
_lock = threading.RLock()


SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    nickname TEXT DEFAULT '专注者',
    avatar_url TEXT DEFAULT '',
    stars INTEGER DEFAULT 50,
    total_focus_seconds INTEGER DEFAULT 0,
    sound_enabled INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    task_name TEXT NOT NULL,
    icon TEXT DEFAULT '⏱️',
    is_preset INTEGER DEFAULT 0,
    total_duration INTEGER DEFAULT 0,
    focus_count INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS focus_records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    task_id INTEGER,
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,
    duration INTEGER NOT NULL,
    stars_earned INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS pets (
    pet_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    name TEXT DEFAULT '团团',
    level INTEGER DEFAULT 1,
    hunger INTEGER DEFAULT 60,
    cleanliness INTEGER DEFAULT 60,
    happiness INTEGER DEFAULT 60,
    mood TEXT DEFAULT '平静',
    last_updated DATETIME DEFAULT (datetime('now', 'localtime')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_focus_user ON focus_records(user_id);
CREATE INDEX IF NOT EXISTS idx_tasks_user ON tasks(user_id);
"""


def init_pool():
    global _connection
    if config.DATABASE_BACKEND == 'mysql':
        import pymysql
        _connection = pymysql.connect(
            host=config.MYSQL_HOST, port=config.MYSQL_PORT,
            user=config.MYSQL_USER, password=config.MYSQL_PASSWORD,
            database=config.MYSQL_DATABASE, charset='utf8mb4',
            autocommit=True, cursorclass=pymysql.cursors.DictCursor
        )
        print('[DB] MySQL 数据库连接成功')
        return

    _connection = sqlite3.connect(
        config.SQLITE_PATH, check_same_thread=False,
        detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
    )
    _connection.row_factory = sqlite3.Row
    _connection.execute('PRAGMA foreign_keys = ON')
    _connection.executescript(SQLITE_SCHEMA)
    _connection.commit()
    print(f'[DB] SQLite 数据库已就绪: {config.SQLITE_PATH}')


def get_connection():
    global _connection
    if _connection is None:
        init_pool()
    return _connection


def _sqlite_sql(sql):
    sql = sql.replace('%s', '?')
    sql = re.sub(r'\bNOW\(\)', 'CURRENT_TIMESTAMP', sql, flags=re.I)
    sql = re.sub(r'\bCURDATE\(\)', "DATE('now', 'localtime')", sql, flags=re.I)
    sql = re.sub(r'\bLEAST\(100,\s*([^)]+)\)', r'MIN(100, \1)', sql, flags=re.I)
    # 当前项目唯一的 DATE_SUB 用法。
    sql = re.sub(
        r"DATE_SUB\(DATE\('now', 'localtime'\), INTERVAL \? DAY\)",
        "DATE('now', '-' || ? || ' day')", sql, flags=re.I
    )
    return sql


def execute_query(sql, params=None, fetch_one=False, fetch_all=False):
    conn = get_connection()
    try:
        with _lock:
            query = _sqlite_sql(sql) if config.DATABASE_BACKEND == 'sqlite' else sql
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            if fetch_one:
                row = cursor.fetchone()
                return dict(row) if row is not None else None
            if fetch_all:
                return [dict(row) for row in cursor.fetchall()]
            conn.commit()
            return cursor.rowcount
    except Exception as exc:
        print(f'[DB] 查询失败: {exc}; SQL={sql}')
        return None


def execute_transaction(queries):
    conn = get_connection()
    try:
        with _lock:
            for sql, params in queries:
                query = _sqlite_sql(sql) if config.DATABASE_BACKEND == 'sqlite' else sql
                conn.execute(query, params or ())
            conn.commit()
        return True
    except Exception as exc:
        conn.rollback()
        print(f'[DB] 事务失败: {exc}')
        return False

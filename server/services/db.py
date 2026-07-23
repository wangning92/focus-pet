import pymysql
import config
import threading

_pool = None
_lock = threading.Lock()


def init_pool():
    """初始化数据库连接（单连接模式）"""
    global _pool
    try:
        _pool = pymysql.connect(
            host=config.MYSQL_HOST,
            port=config.MYSQL_PORT,
            user=config.MYSQL_USER,
            password=config.MYSQL_PASSWORD,
            database=config.MYSQL_DATABASE,
            charset='utf8mb4',
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor
        )
        print("[DB] 数据库连接成功")
    except Exception as e:
        print(f"[DB] 数据库连接失败: {e}")
        print("[DB] 服务将以无数据库模式运行，API返回模拟数据")
        _pool = None


def get_connection():
    """获取数据库连接"""
    global _pool
    if _pool is None:
        return None
    try:
        _pool.ping(reconnect=True)
    except Exception:
        _pool = None
        init_pool()
    return _pool


def execute_query(sql, params=None, fetch_one=False, fetch_all=False):
    """执行SQL查询"""
    conn = get_connection()
    if conn is None:
        return None
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            if fetch_one:
                return cursor.fetchone()
            elif fetch_all:
                return cursor.fetchall()
            else:
                return cursor.rowcount
    except Exception as e:
        print(f"[DB] 查询失败: {e}")
        return None


def execute_transaction(queries):
    """在事务中执行多条SQL"""
    conn = get_connection()
    if conn is None:
        return False
    try:
        conn.begin()
        with conn.cursor() as cursor:
            for sql, params in queries:
                cursor.execute(sql, params)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"[DB] 事务失败: {e}")
        return False

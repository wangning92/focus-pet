import os
from pathlib import Path

# 默认使用零配置 SQLite；部署时设置 DATABASE_BACKEND=mysql 可切换到 MySQL。
DATABASE_BACKEND = os.getenv('DATABASE_BACKEND', 'sqlite').lower()
SQLITE_PATH = os.getenv(
    'SQLITE_PATH',
    str(Path(__file__).resolve().parent / 'db' / 'focus_pet.sqlite3')
)

MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', '3306'))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'focus_pet')

# JWT 配置
JWT_SECRET = os.getenv(
    'JWT_SECRET',
    'focus-pet-local-development-secret-key-change-in-production-2026'
)
JWT_EXPIRES = 86400  # 24小时（秒）

# Flask 配置
DEBUG = os.getenv('DEBUG', 'true').lower() == 'true'
JSON_AS_ASCII = False

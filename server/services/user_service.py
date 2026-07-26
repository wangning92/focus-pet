from datetime import datetime

from services.db import execute_query, execute_transaction
from utils import hash_password, verify_password


def register(username, password, email, nickname='专注者'):
    """
    注册新用户，自动创建默认宠物和默认任务
    :return: (success: bool, user_id: int or None, message: str)
    """
    hashed_pwd = hash_password(password)

    # 检查用户名是否已存在
    existing = execute_query(
        "SELECT user_id FROM users WHERE username = %s",
        (username,),
        fetch_one=True
    )
    if existing:
        return False, None, '用户名已存在'

    # 检查邮箱是否已存在
    existing_email = execute_query(
        "SELECT user_id FROM users WHERE email = %s",
        (email,),
        fetch_one=True
    )
    if existing_email:
        return False, None, '邮箱已存在'

    # 创建用户
    conn = execute_query(
        "INSERT INTO users (username, password_hash, email, nickname) VALUES (%s, %s, %s, %s)",
        (username, hashed_pwd, email, nickname)
    )
    if conn is None:
        return False, None, '创建用户失败'

    user = execute_query(
        "SELECT user_id FROM users WHERE username = %s",
        (username,),
        fetch_one=True
    )
    if not user:
        return False, None, '获取用户ID失败'

    user_id = user['user_id']

    # 创建默认宠物
    execute_query(
        "INSERT INTO pets (user_id, name, level, hunger, cleanliness, happiness, mood, last_updated) "
        "VALUES (%s, '喵喵', 1, 60, 60, 60, '平静', %s)",
        (user_id, datetime.now())
    )

    # 创建5个默认任务
    default_tasks = [
        ('学习', '📖'),
        ('工作', '💻'),
        ('阅读', '📚'),
        ('冥想', '🧘'),
        ('运动', '🏃'),
    ]
    for task_name, task_icon in default_tasks:
        execute_query(
            "INSERT INTO tasks (user_id, task_name, icon, is_preset) VALUES (%s, %s, %s, 1)",
            (user_id, task_name, task_icon)
        )

    return True, user_id, '注册成功'


def login(username, password):
    """
    用户登录
    :return: (success: bool, user_dict: dict or None, message: str)
    """
    user = execute_query(
        "SELECT user_id, username, email, nickname, avatar_url, stars, total_focus_seconds, sound_enabled, password_hash FROM users WHERE username = %s",
        (username,),
        fetch_one=True
    )
    if user and verify_password(password, user['password_hash']):
        # 移除密码哈希后返回
        user.pop('password_hash', None)
        return True, user, '登录成功'
    return False, None, '用户名或密码错误'


def get_user_info(user_id):
    """获取用户信息"""
    return execute_query(
        "SELECT user_id, username, email, nickname, avatar_url, stars, total_focus_seconds, sound_enabled, created_at FROM users WHERE user_id = %s",
        (user_id,),
        fetch_one=True
    )


def update_profile(user_id, nickname=None, email=None):
    """
    更新用户个人信息
    :return: (success, message)
    """
    updates = []
    params = []
    if nickname:
        updates.append("nickname = %s")
        params.append(nickname)
    if email:
        # 检查邮箱是否已被其他用户使用
        existing = execute_query(
            "SELECT user_id FROM users WHERE email = %s AND user_id != %s",
            (email, user_id),
            fetch_one=True
        )
        if existing:
            return False, '邮箱已被其他用户使用'
        updates.append("email = %s")
        params.append(email)

    if not updates:
        return False, '没有要更新的内容'

    params.append(user_id)
    sql = "UPDATE users SET " + ", ".join(updates) + " WHERE user_id = %s"
    execute_query(sql, tuple(params))
    return True, '个人信息更新成功'


def upload_avatar(user_id, avatar_url):
    """
    更新用户头像
    :return: (success, message)
    """
    execute_query(
        "UPDATE users SET avatar_url = %s WHERE user_id = %s",
        (avatar_url, user_id)
    )
    return True, '头像更新成功'

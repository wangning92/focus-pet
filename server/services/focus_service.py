from datetime import datetime, date
from services.db import execute_query

# 内存中的专注会话（生产环境应使用Redis）
_focus_sessions = {}


def start_focus(user_id, duration, task_id=None):
    """
    开始专注会话
    :return: (success, session_dict_or_None, message)
    """
    session_id = f"{user_id}_{int(datetime.now().timestamp())}"
    _focus_sessions[session_id] = {
        'user_id': user_id,
        'task_id': task_id,
        'duration': duration,
        'start_time': datetime.now(),
        'status': 'running'
    }
    return True, {'session_id': session_id, 'start_time': _focus_sessions[session_id]['start_time'].isoformat()}, '专注开始'


def pause_focus(session_id):
    """
    暂停专注会话
    :return: (success, session_dict_or_None, message)
    """
    session = _focus_sessions.get(session_id)
    if not session:
        return False, None, '会话不存在'
    if session['status'] != 'running':
        return False, None, '会话未在运行中'

    session['status'] = 'paused'
    session['paused_at'] = datetime.now()
    elapsed = (session['paused_at'] - session['start_time']).total_seconds()
    return True, {'session_id': session_id, 'elapsed_seconds': int(elapsed), 'status': 'paused'}, '专注已暂停'


def reset_focus(session_id):
    """
    重置专注会话
    :return: (success, message)
    """
    session = _focus_sessions.get(session_id)
    if not session:
        return False, '会话不存在'

    session['status'] = 'reset'
    session['start_time'] = datetime.now()
    if 'paused_at' in session:
        del session['paused_at']
    return True, '专注已重置'


def complete_focus(session_id):
    """
    完成专注会话
    :param session_id: 专注会话ID
    :return: (success, record_dict_or_None, message)
    """
    session = _focus_sessions.get(session_id)
    if not session:
        return False, None, '会话不存在'

    user_id = session['user_id']
    task_id = session['task_id']
    start_time = session['start_time']
    end_time = datetime.now()
    duration = int((end_time - start_time).total_seconds())

    if duration <= 0:
        return False, None, '专注时长无效'

    stars_earned = duration // 1800

    # 保存专注记录
    ok = execute_query(
        "INSERT INTO focus_records (user_id, task_id, start_time, end_time, duration, stars_earned) VALUES (%s, %s, %s, %s, %s, %s)",
        (user_id, task_id, start_time, end_time, duration, stars_earned)
    )
    if ok is None:
        return False, None, '保存专注记录失败'

    # 更新用户总专注时长
    execute_query(
        "UPDATE users SET total_focus_seconds = total_focus_seconds + %s WHERE user_id = %s",
        (duration, user_id)
    )

    # 更新用户星星
    execute_query(
        "UPDATE users SET stars = stars + %s WHERE user_id = %s",
        (stars_earned, user_id)
    )

    # 更新任务累计时长和次数
    if task_id:
        execute_query(
            "UPDATE tasks SET total_duration = total_duration + %s, focus_count = focus_count + 1 WHERE task_id = %s",
            (duration, task_id)
        )

    # 清理会话
    del _focus_sessions[session_id]

    # 查询刚插入的记录
    record = execute_query(
        "SELECT record_id, user_id, task_id, start_time, end_time, duration, stars_earned, created_at "
        "FROM focus_records WHERE user_id = %s ORDER BY record_id DESC LIMIT 1",
        (user_id,),
        fetch_one=True
    )

    return True, record, f'专注完成！获得 {stars_earned} 颗星星'


def get_records(user_id, start_date=None, end_date=None):
    """获取专注记录"""
    sql = """
        SELECT fr.record_id, fr.task_id, t.task_name, t.icon AS task_icon,
               fr.start_time, fr.end_time, fr.duration, fr.stars_earned, fr.created_at
        FROM focus_records fr
        LEFT JOIN tasks t ON fr.task_id = t.task_id
        WHERE fr.user_id = %s
    """
    params = [user_id]

    if start_date:
        sql += " AND DATE(fr.start_time) >= %s"
        params.append(start_date)
    if end_date:
        sql += " AND DATE(fr.start_time) <= %s"
        params.append(end_date)

    sql += " ORDER BY fr.start_time DESC"

    return execute_query(sql, tuple(params), fetch_all=True)

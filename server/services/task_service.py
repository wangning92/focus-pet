from services.db import execute_query


def get_tasks(user_id):
    """获取用户的任务列表"""
    return execute_query(
        "SELECT task_id, user_id, task_name, icon, is_preset, total_duration, focus_count, created_at "
        "FROM tasks WHERE user_id = %s ORDER BY is_preset DESC, created_at ASC",
        (user_id,),
        fetch_all=True
    )


def get_preset_tasks():
    """获取预设任务模板列表"""
    return [
        {'task_name': '学习', 'icon': '📖'},
        {'task_name': '工作', 'icon': '💻'},
        {'task_name': '阅读', 'icon': '📚'},
        {'task_name': '冥想', 'icon': '🧘'},
        {'task_name': '运动', 'icon': '🏃'},
    ]


def create_task(user_id, task_name, icon='⏱️'):
    """
    创建任务
    :return: (success, task_dict_or_None, message)
    """
    # 检查任务名是否重复
    existing = execute_query(
        "SELECT task_id FROM tasks WHERE user_id = %s AND task_name = %s",
        (user_id, task_name),
        fetch_one=True
    )
    if existing:
        return False, None, '任务名称已存在'

    execute_query(
        "INSERT INTO tasks (user_id, task_name, icon) VALUES (%s, %s, %s)",
        (user_id, task_name, icon)
    )

    task = execute_query(
        "SELECT task_id, user_id, task_name, icon, is_preset, total_duration, focus_count, created_at "
        "FROM tasks WHERE user_id = %s ORDER BY task_id DESC LIMIT 1",
        (user_id,),
        fetch_one=True
    )
    return True, task, '创建任务成功'


def update_task_duration(task_id, duration):
    """
    更新任务累计专注时长
    :return: (success, message)
    """
    execute_query(
        "UPDATE tasks SET total_duration = total_duration + %s, focus_count = focus_count + 1 WHERE task_id = %s",
        (duration, task_id)
    )
    return True, '任务时长更新成功'


def delete_task(user_id, task_id):
    """
    删除任务（预设任务和自定义任务均可删除）
    :return: (success, message)
    """
    # 检查任务是否存在且属于该用户
    task = execute_query(
        "SELECT task_id FROM tasks WHERE task_id = %s AND user_id = %s",
        (task_id, user_id),
        fetch_one=True
    )
    if not task:
        return False, '任务不存在'

    execute_query(
        "DELETE FROM tasks WHERE task_id = %s AND user_id = %s",
        (task_id, user_id)
    )
    return True, '删除任务成功'

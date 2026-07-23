from services.db import execute_query


def get_summary(user_id):
    """
    获取统计摘要
    :param user_id: 用户ID
    :return: 统计字典
    """
    # 用户基本信息
    user = execute_query(
        "SELECT stars, total_focus_seconds FROM users WHERE user_id = %s",
        (user_id,),
        fetch_one=True
    )
    if not user:
        return None

    # 总专注次数
    total_count = execute_query(
        "SELECT COUNT(*) AS cnt FROM focus_records WHERE user_id = %s",
        (user_id,),
        fetch_one=True
    )

    # 今日专注数据
    today = execute_query(
        "SELECT COALESCE(SUM(duration), 0) AS today_seconds, "
        "COUNT(*) AS today_count, "
        "COALESCE(SUM(stars_earned), 0) AS today_stars "
        "FROM focus_records WHERE user_id = %s AND DATE(start_time) = CURDATE()",
        (user_id,),
        fetch_one=True
    )

    # 宠物状态
    pet = execute_query(
        "SELECT name, level, hunger, cleanliness, happiness, mood FROM pets WHERE user_id = %s",
        (user_id,),
        fetch_one=True
    )

    return {
        'total_focus_seconds': user['total_focus_seconds'],
        'total_focus_count': total_count['cnt'] if total_count else 0,
        'stars': user['stars'],
        'today_focus_seconds': today['today_seconds'] if today else 0,
        'today_focus_count': today['today_count'] if today else 0,
        'today_stars_earned': today['today_stars'] if today else 0,
        'pet': pet
    }


def get_ranking():
    """
    获取平台用户专注时长排行榜
    :return: 排行列表
    """
    return execute_query(
        "SELECT user_id, username, nickname, total_focus_seconds "
        "FROM users WHERE total_focus_seconds > 0 "
        "ORDER BY total_focus_seconds DESC LIMIT 50",
        fetch_all=True
    )


def get_pie_data(user_id):
    """
    获取任务时长占比饼图数据
    :return: 饼图数据列表 [{name, value}]
    """
    data = execute_query(
        "SELECT task_name, total_duration FROM tasks WHERE user_id = %s AND total_duration > 0 ORDER BY total_duration DESC",
        (user_id,),
        fetch_all=True
    )
    if not data:
        return []
    return [{'name': d['task_name'], 'value': d['total_duration']} for d in data]


def get_line_data(user_id, days=7):
    """
    获取专注趋势折线图数据
    :param days: 最近N天
    :return: {dates: [], durations: []}
    """
    data = execute_query(
        "SELECT DATE(start_time) AS date, SUM(duration) AS total_duration "
        "FROM focus_records WHERE user_id = %s AND start_time >= DATE_SUB(CURDATE(), INTERVAL %s DAY) "
        "GROUP BY DATE(start_time) ORDER BY date",
        (user_id, days),
        fetch_all=True
    )
    if not data:
        return {'dates': [], 'durations': []}
    return {
        'dates': [str(d['date']) for d in data],
        'durations': [d['total_duration'] for d in data]
    }

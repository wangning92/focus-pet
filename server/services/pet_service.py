from datetime import datetime, timedelta
from services.db import execute_query


def get_pet_status(user_id):
    """获取宠物状态（含衰减计算）"""
    # 计算衰减
    pet = execute_query(
        "SELECT pet_id, user_id, name, level, hunger, cleanliness, happiness, mood, last_updated FROM pets WHERE user_id = %s",
        (user_id,),
        fetch_one=True
    )
    if not pet:
        return None

    # 计算距上次更新经过的5分钟周期数
    last_updated = pet['last_updated']
    if last_updated:
        if isinstance(last_updated, str):
            last_updated = datetime.strptime(last_updated, '%Y-%m-%d %H:%M:%S')
        elapsed = (datetime.now() - last_updated).total_seconds()
        periods = int(elapsed // 300)  # 每5分钟一个周期
        if periods > 0:
            new_hunger = max(0, pet['hunger'] - periods * 2)
            new_cleanliness = max(0, pet['cleanliness'] - periods * 1)
            new_happiness = max(0, pet['happiness'] - periods * 1)
            new_mood = calculate_mood(new_hunger, new_cleanliness, new_happiness)
            execute_query(
                "UPDATE pets SET hunger = %s, cleanliness = %s, happiness = %s, mood = %s, last_updated = NOW() WHERE user_id = %s",
                (new_hunger, new_cleanliness, new_happiness, new_mood, user_id)
            )
            pet['hunger'] = new_hunger
            pet['cleanliness'] = new_cleanliness
            pet['happiness'] = new_happiness
            pet['mood'] = new_mood

    return pet


def calculate_mood(hunger, cleanliness, happiness):
    """
    根据三维属性计算情绪状态
    :return: 情绪字符串
    """
    avg = (hunger + cleanliness + happiness) / 3
    if avg >= 70:
        return '开心'
    elif avg >= 50:
        return '平静'
    elif avg >= 30:
        return '疲惫'
    else:
        return '生病'


def feed_pet(user_id):
    """喂食宠物"""
    return _care_pet(user_id, 'feed')


def clean_pet(user_id):
    """清洁宠物"""
    return _care_pet(user_id, 'clean')


def play_with_pet(user_id):
    """与宠物玩耍"""
    return _care_pet(user_id, 'play')


def _care_pet(user_id, care_type):
    """照顾宠物（内部通用方法）"""
    care_rules = {
        'feed': {'cost': 5, 'attr': 'hunger', 'gain': 10, 'desc': '喂食'},
        'play': {'cost': 4, 'attr': 'happiness', 'gain': 12, 'desc': '玩耍'},
        'clean': {'cost': 3, 'attr': 'cleanliness', 'gain': 8, 'desc': '清洁'},
    }

    if care_type not in care_rules:
        return False, None, '无效的照顾类型，支持: feed, play, clean'

    rule = care_rules[care_type]

    # 检查星星
    user = execute_query(
        "SELECT stars FROM users WHERE user_id = %s", (user_id,), fetch_one=True
    )
    if not user:
        return False, None, '用户不存在'
    if user['stars'] < rule['cost']:
        return False, None, f'星星不足，{rule["desc"]}需要 {rule["cost"]} 颗星星'

    # 扣星+加属性
    execute_query(
        "UPDATE users SET stars = stars - %s WHERE user_id = %s AND stars >= %s",
        (rule['cost'], user_id, rule['cost'])
    )
    execute_query(
        f"UPDATE pets SET {rule['attr']} = LEAST(100, {rule['attr']} + %s) WHERE user_id = %s",
        (rule['gain'], user_id)
    )

    # 更新情绪
    pet = execute_query(
        "SELECT hunger, cleanliness, happiness FROM pets WHERE user_id = %s",
        (user_id,), fetch_one=True
    )
    if pet:
        new_mood = calculate_mood(pet['hunger'], pet['cleanliness'], pet['happiness'])
        execute_query(
            "UPDATE pets SET mood = %s WHERE user_id = %s",
            (new_mood, user_id)
        )

    pet = execute_query(
        "SELECT pet_id, user_id, name, level, hunger, cleanliness, happiness, mood, last_updated FROM pets WHERE user_id = %s",
        (user_id,), fetch_one=True
    )
    user_updated = execute_query(
        "SELECT stars FROM users WHERE user_id = %s", (user_id,), fetch_one=True
    )

    result = dict(pet) if pet else {}
    if user_updated:
        result['stars'] = user_updated['stars']

    return True, result, f'{rule["desc"]}成功！消耗 {rule["cost"]} 颗星星'

import jwt
import datetime
import config


def create_token(user_id):
    """
    创建JWT Token
    :param user_id: 用户ID
    :return: JWT token字符串
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=config.JWT_EXPIRES),
        'iat': datetime.datetime.utcnow()
    }
    token = jwt.encode(payload, config.JWT_SECRET, algorithm='HS256')
    return token


def verify_token(token):
    """
    验证JWT Token
    :param token: JWT token字符串
    :return: 成功返回payload字典，失败返回None
    """
    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        print("[Token] Token已过期")
        return None
    except jwt.InvalidTokenError as e:
        print(f"[Token] Token无效: {e}")
        return None

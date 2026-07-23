from flask import Blueprint
from utils.token import verify_token
from utils.response import error


def login_required(f):
    """JWT认证装饰器"""
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # 从header中获取token
        auth_header = None
        from flask import request
        auth_header = request.headers.get('Authorization', '')

        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header[7:]
        elif auth_header:
            token = auth_header

        if not token:
            return error('未提供认证Token', 401)

        payload = verify_token(token)
        if not payload:
            return error('Token无效或已过期', 401)

        # 将user_id存入request上下文
        from flask import g
        g.user_id = payload['user_id']
        return f(*args, **kwargs)

    return decorated

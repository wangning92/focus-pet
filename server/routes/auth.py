from flask import Blueprint, request, g
from services import user_service
from routes import login_required
from utils.token import create_token
from utils.response import success, error

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    email = data.get('email', '').strip()
    nickname = data.get('nickname', '专注者').strip()

    if not username or not password:
        return error('用户名和密码不能为空')
    if not email:
        return error('邮箱不能为空')
    if len(username) < 2 or len(username) > 32:
        return error('用户名长度应在2-32个字符之间')
    if len(password) < 6:
        return error('密码长度不能少于6个字符')
    if '@' not in email:
        return error('邮箱格式不正确')

    ok, user_id, message = user_service.register(username, password, email, nickname)
    if not ok:
        return error(message)

    token = create_token(user_id)
    return success({'token': token, 'user_id': user_id}, message)


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')

    ok, user, message = user_service.login(username, password)
    if not ok:
        return error(message, 401)

    token = create_token(user['user_id'])
    return success({
        'token': token,
        'user': {
            'user_id': user['user_id'],
            'username': user['username'],
            'email': user['email'],
            'nickname': user['nickname'],
            'avatar_url': user['avatar_url'],
            'stars': user['stars'],
            'total_focus_seconds': user['total_focus_seconds'],
            'sound_enabled': user['sound_enabled']
        }
    }, message)


@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """修改个人信息"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    nickname = data.get('nickname', '').strip()
    email = data.get('email', '').strip()

    ok, message = user_service.update_profile(g.user_id, nickname or None, email or None)
    if not ok:
        return error(message)

    return success(message=message)


@auth_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    user = user_service.get_user_info(g.user_id)
    if not user:
        return error('用户不存在', 404)
    return success(user)


@auth_bp.route('/avatar', methods=['POST'])
@login_required
def upload_avatar():
    """上传头像"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    avatar_url = data.get('avatar_url', '').strip()
    if not avatar_url:
        return error('头像URL不能为空')

    ok, message = user_service.upload_avatar(g.user_id, avatar_url)
    if not ok:
        return error(message)

    return success(message=message)

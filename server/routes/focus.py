from flask import Blueprint, request, g
from services import focus_service
from routes import login_required
from utils.response import success, error

focus_bp = Blueprint('focus', __name__)


@focus_bp.route('/start', methods=['POST'])
@login_required
def start_focus():
    """开始专注"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    duration = data.get('duration')
    task_id = data.get('task_id')

    if not duration or not isinstance(duration, int) or duration <= 0:
        return error('duration必须为正整数（秒）')

    ok, session, message = focus_service.start_focus(g.user_id, duration, task_id)
    if not ok:
        return error(message)

    return success(session, message)


@focus_bp.route('/pause', methods=['PUT'])
@login_required
def pause_focus():
    """暂停专注"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    session_id = data.get('session_id', '').strip()
    if not session_id:
        return error('session_id不能为空')

    ok, session, message = focus_service.pause_focus(session_id)
    if not ok:
        return error(message)

    return success(session, message)


@focus_bp.route('/reset', methods=['PUT'])
@login_required
def reset_focus():
    """重置专注"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    session_id = data.get('session_id', '').strip()
    if not session_id:
        return error('session_id不能为空')

    ok, message = focus_service.reset_focus(session_id)
    if not ok:
        return error(message)

    return success(message=message)


@focus_bp.route('/complete', methods=['POST'])
@login_required
def complete_focus():
    """完成专注"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    session_id = data.get('session_id', '').strip()
    if not session_id:
        return error('session_id不能为空')

    ok, record, message = focus_service.complete_focus(session_id)
    if not ok:
        return error(message)

    return success(record, message)


@focus_bp.route('/records', methods=['GET'])
@login_required
def get_records():
    """获取专注记录"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    records = focus_service.get_records(g.user_id, start_date, end_date)
    if records is None:
        return error('获取记录失败')

    return success(records)

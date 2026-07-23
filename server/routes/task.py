from flask import Blueprint, request, g
from services import task_service
from routes import login_required
from utils.response import success, error

task_bp = Blueprint('task', __name__)


@task_bp.route('', methods=['GET'])
@login_required
def get_tasks():
    """获取任务列表"""
    tasks = task_service.get_tasks(g.user_id)
    if tasks is None:
        return error('获取任务列表失败')

    return success(tasks)


@task_bp.route('/presets', methods=['GET'])
@login_required
def get_preset_tasks():
    """获取预设任务模板"""
    presets = task_service.get_preset_tasks()
    return success(presets)


@task_bp.route('', methods=['POST'])
@login_required
def create_task():
    """创建任务"""
    data = request.get_json()
    if not data:
        return error('请求体不能为空')

    name = data.get('name', '').strip()
    icon = data.get('icon', '⏱️').strip()

    if not name:
        return error('任务名称不能为空')
    if len(name) > 32:
        return error('任务名称不能超过32个字符')

    ok, task, message = task_service.create_task(g.user_id, name, icon)
    if not ok:
        return error(message)

    return success(task, message)


@task_bp.route('/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """删除任务"""
    ok, message = task_service.delete_task(g.user_id, task_id)
    if not ok:
        return error(message)

    return success(message=message)

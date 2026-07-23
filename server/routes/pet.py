from flask import Blueprint, request, g
from services import pet_service
from routes import login_required
from utils.response import success, error

pet_bp = Blueprint('pet', __name__)


@pet_bp.route('/status', methods=['GET'])
@login_required
def get_pet_status():
    """获取宠物状态（含衰减计算）"""
    pet = pet_service.get_pet_status(g.user_id)
    if pet is None:
        return error('获取宠物状态失败')

    return success(pet)


@pet_bp.route('/feed', methods=['POST'])
@login_required
def feed_pet():
    """喂食宠物"""
    ok, result, message = pet_service.feed_pet(g.user_id)
    if not ok:
        return error(message)

    return success(result, message)


@pet_bp.route('/clean', methods=['POST'])
@login_required
def clean_pet():
    """清洁宠物"""
    ok, result, message = pet_service.clean_pet(g.user_id)
    if not ok:
        return error(message)

    return success(result, message)


@pet_bp.route('/play', methods=['POST'])
@login_required
def play_with_pet():
    """与宠物玩耍"""
    ok, result, message = pet_service.play_with_pet(g.user_id)
    if not ok:
        return error(message)

    return success(result, message)

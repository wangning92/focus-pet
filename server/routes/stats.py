from flask import Blueprint, g
from services import stats_service
from routes import login_required
from utils.response import success, error

stats_bp = Blueprint('stats', __name__)


@stats_bp.route('/summary', methods=['GET'])
@login_required
def get_summary():
    """获取统计摘要"""
    summary = stats_service.get_summary(g.user_id)
    if summary is None:
        return error('获取统计摘要失败')

    return success(summary)


@stats_bp.route('/ranking', methods=['GET'])
@login_required
def get_ranking():
    """获取平台用户专注时长排行榜"""
    ranking = stats_service.get_ranking()
    if ranking is None:
        return error('获取排行失败')

    return success(ranking)


@stats_bp.route('/pie', methods=['GET'])
@login_required
def get_pie():
    """获取任务时长占比饼图数据"""
    data = stats_service.get_pie_data(g.user_id)
    return success(data)


@stats_bp.route('/line', methods=['GET'])
@login_required
def get_line():
    """获取专注趋势折线图数据"""
    data = stats_service.get_line_data(g.user_id)
    return success(data)

import sys
import os

# 将项目根目录加入Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import config

# ============================================================
# Flask应用工厂
# ============================================================
app = Flask(__name__)
app.config.from_object(config)
CORS(app, resources={r"/api/*": {"origins": "*"}})


# ============================================================
# 注册蓝图（统一前缀 /api）
# ============================================================
from routes.auth import auth_bp
from routes.focus import focus_bp
from routes.pet import pet_bp
from routes.task import task_bp
from routes.stats import stats_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(focus_bp, url_prefix='/api/focus')
app.register_blueprint(pet_bp, url_prefix='/api/pet')
app.register_blueprint(task_bp, url_prefix='/api/tasks')
app.register_blueprint(stats_bp, url_prefix='/api/stats')


# ============================================================
# 首页路由
# ============================================================
FRONTEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:filename>')
def frontend_file(filename):
    return send_from_directory(FRONTEND_DIR, filename)


@app.route('/api')
def api_index():
    return jsonify({
        'message': 'API is running',
        'endpoints': {
            'auth': {
                'POST /api/auth/register': '用户注册（username, password, email, nickname）',
                'POST /api/auth/login': '用户登录',
                'PUT  /api/auth/profile': '修改个人信息',
                'POST /api/auth/avatar': '上传头像',
            },
            'focus': {
                'POST /api/focus/start': '开始专注（duration, task_id?）',
                'PUT  /api/focus/pause': '暂停专注（session_id）',
                'PUT  /api/focus/reset': '重置专注（session_id）',
                'POST /api/focus/complete': '完成专注（session_id）',
                'GET  /api/focus/records': '获取专注记录（start_date, end_date）',
            },
            'pet': {
                'GET  /api/pet/status': '获取宠物状态',
                'POST /api/pet/feed': '喂食宠物',
                'POST /api/pet/clean': '清洁宠物',
                'POST /api/pet/play': '与宠物玩耍',
            },
            'task': {
                'GET    /api/tasks': '获取任务列表',
                'GET    /api/tasks/presets': '获取预设任务模板',
                'POST   /api/tasks': '创建任务',
                'DELETE /api/tasks/<id>': '删除任务',
            },
            'stats': {
                'GET /api/stats/summary': '获取统计摘要',
                'GET /api/stats/ranking': '获取平台用户排行榜',
                'GET /api/stats/pie': '获取任务时长占比饼图数据',
                'GET /api/stats/line': '获取专注趋势折线图数据',
            }
        }
    })


# ============================================================
# 初始化数据库连接池
# ============================================================
def init_app():
    """初始化应用"""
    try:
        from services.db import init_pool
        init_pool()
    except Exception as e:
        print(f"[WARNING] 数据库连接池初始化失败: {e}")
        print("[WARNING] 服务将继续运行，但数据库相关功能不可用")


# ============================================================
# 启动入口
# ============================================================
if __name__ == '__main__':
    init_app()
    print("=" * 50)
    print("  再陪它一会儿 - 后端服务启动")
    print("  访问 http://127.0.0.1:5000")
    print("  API文档 http://127.0.0.1:5000/api")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=config.DEBUG)

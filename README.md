# Focus Pet - 专注计时与宠物养成 Web 应用

一款融合专注计时与虚拟宠物养成的 Web 应用，通过游戏化激励机制提升用户专注时长。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Flask (Python) |
| 数据库 | MySQL + PyMySQL |
| 身份认证 | PyJWT (HS256) |
| 前端 | HTML5 / CSS3 / JavaScript |
| 密码加密 | BCrypt |

## 项目结构

```
focus-pet/
├── index.html              # 首页（专注计时）
├── pet.html                # 宠物养成交互
├── tasks.html              # 任务管理
├── profile.html            # 个人中心
├── analysis.html            # 数据统计与分析
├── app.html                # 应用入口
└── server/                 # 后端服务
    ├── app.py              # Flask 应用入口
    ├── config.py           # 配置文件
    ├── requirements.txt    # Python 依赖
    ├── db/
    │   └── init.sql        # 数据库初始化脚本（建表/索引/视图/存储过程）
    ├── routes/             # 路由层（Blueprint）
    │   ├── __init__.py     # JWT 认证装饰器
    │   ├── auth.py         # 认证路由（注册/登录/个人信息）
    │   ├── focus.py        # 专注计时路由
    │   ├── pet.py          # 宠物路由
    │   ├── task.py         # 任务路由
    │   └── stats.py        # 统计路由
    ├── services/           # 业务逻辑层
    │   ├── db.py           # 数据库连接管理
    │   ├── user_service.py # 用户服务
    │   ├── focus_service.py# 专注计时服务
    │   ├── pet_service.py  # 宠物服务（属性衰减/心情计算）
    │   ├── task_service.py  # 任务服务
    │   └── stats_service.py # 统计服务
    └── utils/              # 工具模块
        ├── token.py        # JWT 创建与验证
        └── response.py     # 统一响应格式
```

## 功能特性

- **专注计时器**：支持开始/暂停/重置/完成，完成后按每 30 分钟 = 1 星的规则发放奖励
- **虚拟宠物养成**：三维属性（饱食度/清洁度/心情值）随时间自动衰减，离线也能计算
- **宠物心情判定**：根据三维属性平均值自动判定为开心/平静/疲惫/生病四种状态
- **任务管理**：支持自定义任务和系统预设任务，追踪每个任务的专注时长和次数
- **数据统计**：聚合视图 + 统计服务，提供用户专注数据汇总
- **JWT 身份认证**：HS256 签名，24 小时过期，支持注册/登录/信息修改

## 数据库设计

4 张核心表：`users`、`tasks`、`focus_records`、`pets`，含外键约束和索引优化。

- 创建了 `v_user_stats` 聚合视图简化统计查询
- 编写了宠物衰减存储过程 `sp_calc_pet_decay` 和专注完成事务存储过程 `sp_complete_focus`

## 快速开始

### 1. 安装依赖

```bash
cd server
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
mysql -u root -p < db/init.sql
```

### 3. 修改配置

编辑 `server/config.py`，填入你的 MySQL 连接信息：

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '你的密码'
MYSQL_DATABASE = 'focus_pet'
```

### 4. 启动后端服务

```bash
cd server
python app.py
```

### 5. 打开前端页面

直接用浏览器打开根目录下的 `index.html` 即可。

## API 概览

后端采用 Blueprint 模块化拆分为 5 个蓝图，共 15 个 API 端点：

| 蓝图 | 前缀 | 功能 |
|------|------|------|
| auth_bp | /api/auth | 注册、登录、修改信息、上传头像 |
| focus_bp | /api/focus | 开始、暂停、重置、完成专注 |
| pet_bp | /api/pet | 查看宠物、喂食、清洁、玩耍 |
| task_bp | /api/tasks | 任务 CRUD、预设任务 |
| stats_bp | /api/stats | 专注统计、趋势数据 |

## License

MIT

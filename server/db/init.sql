-- ============================================================
-- 再陪它一会儿 - 数据库初始化脚本
-- ============================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS focus_pet DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE focus_pet;

-- 如果存在旧表则先删除（注意顺序，先删有外键依赖的表）
DROP TABLE IF EXISTS focus_records;
DROP TABLE IF EXISTS pets;
DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS users;

-- ============================================================
-- 1. 用户表
-- ============================================================
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(32) UNIQUE NOT NULL COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码(BCrypt)',
    email VARCHAR(100) UNIQUE NOT NULL COMMENT '邮箱',
    nickname VARCHAR(50) DEFAULT '专注者' COMMENT '昵称',
    avatar_url VARCHAR(255) DEFAULT '' COMMENT '头像URL',
    stars INT DEFAULT 0 COMMENT '星星数量',
    total_focus_seconds INT DEFAULT 0 COMMENT '总专注时长(秒)',
    sound_enabled TINYINT DEFAULT 1 COMMENT '音效开关',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============================================================
-- 2. 任务表
-- ============================================================
CREATE TABLE tasks (
    task_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '所属用户ID',
    task_name VARCHAR(100) NOT NULL COMMENT '任务名称',
    icon VARCHAR(16) DEFAULT '⏱️' COMMENT '任务图标',
    is_preset TINYINT DEFAULT 0 COMMENT '是否为预设任务',
    total_duration INT DEFAULT 0 COMMENT '累计专注时长(秒)',
    focus_count INT DEFAULT 0 COMMENT '专注次数',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    CONSTRAINT fk_tasks_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='任务表';

-- ============================================================
-- 3. 专注记录表
-- ============================================================
CREATE TABLE focus_records (
    record_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '所属用户ID',
    task_id INT COMMENT '关联任务ID',
    start_time DATETIME NOT NULL COMMENT '专注开始时间',
    end_time DATETIME NOT NULL COMMENT '专注结束时间',
    duration INT NOT NULL COMMENT '本次专注时长(秒)',
    stars_earned INT DEFAULT 0 COMMENT '获得星星数',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    CONSTRAINT fk_focus_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_focus_task FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='专注记录表';

-- ============================================================
-- 4. 宠物表
-- ============================================================
CREATE TABLE pets (
    pet_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL COMMENT '所属用户ID',
    name VARCHAR(16) DEFAULT '喵喵' COMMENT '宠物名称',
    level INT DEFAULT 1 COMMENT '宠物等级',
    hunger INT DEFAULT 60 COMMENT '饱食度(0-100)',
    cleanliness INT DEFAULT 60 COMMENT '清洁度(0-100)',
    happiness INT DEFAULT 60 COMMENT '心情值(0-100)',
    mood VARCHAR(20) DEFAULT '平静' COMMENT '情绪状态',
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '上次更新时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    CONSTRAINT fk_pet_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物表';

-- ============================================================
-- 索引优化
-- ============================================================
CREATE INDEX idx_focus_user ON focus_records(user_id);
CREATE INDEX idx_focus_task ON focus_records(task_id);
CREATE INDEX idx_focus_start_time ON focus_records(start_time);
CREATE INDEX idx_tasks_user ON tasks(user_id);
CREATE INDEX idx_pets_user ON pets(user_id);

-- ============================================================
-- 视图：用户统计摘要
-- ============================================================
CREATE OR REPLACE VIEW v_user_stats AS
SELECT
    u.user_id,
    u.username,
    u.nickname,
    u.stars,
    u.total_focus_seconds,
    COUNT(fr.record_id) AS total_focus_count,
    COALESCE(SUM(fr.stars_earned), 0) AS total_stars_earned,
    COALESCE(SUM(CASE WHEN DATE(fr.start_time) = CURDATE() THEN fr.duration ELSE 0 END), 0) AS today_focus_seconds,
    COALESCE(SUM(CASE WHEN DATE(fr.start_time) = CURDATE() THEN 1 ELSE 0 END), 0) AS today_focus_count
FROM users u
LEFT JOIN focus_records fr ON u.user_id = fr.user_id
GROUP BY u.user_id;

-- ============================================================
-- 存储过程：计算宠物衰减
-- ============================================================
DELIMITER //
CREATE PROCEDURE sp_calc_pet_decay(IN p_user_id INT)
BEGIN
    DECLARE minutes_diff INT;
    DECLARE decay_rounds INT;

    SELECT TIMESTAMPDIFF(MINUTE, last_updated, NOW()) INTO minutes_diff
    FROM pets WHERE user_id = p_user_id;

    IF minutes_diff >= 5 THEN
        SET decay_rounds = minutes_diff DIV 5;
        UPDATE pets
        SET
            hunger = GREATEST(0, hunger - decay_rounds * 2),
            cleanliness = GREATEST(0, cleanliness - decay_rounds * 1),
            happiness = GREATEST(0, happiness - decay_rounds * 1),
            last_updated = DATE_ADD(last_updated, INTERVAL (decay_rounds * 5) MINUTE)
        WHERE user_id = p_user_id;
    END IF;
END //
DELIMITER ;

-- ============================================================
-- 存储过程：完成专注（事务）
-- ============================================================
DELIMITER //
CREATE PROCEDURE sp_complete_focus(
    IN p_user_id INT,
    IN p_task_id INT,
    IN p_start_time DATETIME,
    IN p_end_time DATETIME,
    IN p_duration INT,
    IN p_stars_earned INT
)
BEGIN
    DECLARE v_task_exists INT;

    -- 检查任务是否属于该用户
    SELECT COUNT(*) INTO v_task_exists FROM tasks WHERE task_id = p_task_id AND user_id = p_user_id;

    -- 保存专注记录
    INSERT INTO focus_records (user_id, task_id, start_time, end_time, duration, stars_earned)
    VALUES (p_user_id, p_task_id, p_start_time, p_end_time, p_duration, p_stars_earned);

    -- 更新用户总时长和星星
    UPDATE users
    SET total_focus_seconds = total_focus_seconds + p_duration,
        stars = stars + p_stars_earned
    WHERE user_id = p_user_id;

    -- 如果任务属于该用户，则更新任务累计
    IF v_task_exists > 0 THEN
        UPDATE tasks
        SET total_duration = total_duration + p_duration,
            focus_count = focus_count + 1
        WHERE task_id = p_task_id AND user_id = p_user_id;
    END IF;
END //
DELIMITER ;

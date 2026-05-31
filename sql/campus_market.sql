-- 校园二手跳蚤市场数据库
-- 创建时间: 2026-05-31
-- 数据库: campus_market

CREATE DATABASE IF NOT EXISTS campus_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE campus_market;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    avatar VARCHAR(255) DEFAULT '/default-avatar.png',
    student_id VARCHAR(50),
    college VARCHAR(100),
    role ENUM('user', 'admin') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    status TINYINT DEFAULT 1 COMMENT '1:正常, 0:禁用'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 分类表
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    icon VARCHAR(255),
    description TEXT,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 商品表
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    original_price DECIMAL(10, 2),
    images TEXT,
    category_id INT,
    user_id INT NOT NULL,
    `condition` ENUM('new', 'like_new', 'good', 'fair', 'poor') DEFAULT 'good',
    status ENUM('pending', 'on_sale', 'sold', 'off_shelf') DEFAULT 'on_sale',
    view_count INT DEFAULT 0,
    location VARCHAR(100),
    contact_info VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FULLTEXT KEY idx_title_desc (title, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 消息表
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    product_id INT,
    content TEXT NOT NULL,
    is_read TINYINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 订单表（可选，用于记录交易）
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    product_id INT NOT NULL,
    buyer_id INT NOT NULL,
    seller_id INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(20) DEFAULT NULL,
    status ENUM('pending', 'paid', 'completed', 'cancelled') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (seller_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY idx_user_product (user_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 评价表
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    rating TINYINT NOT NULL DEFAULT 5,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入演示数据：用户
INSERT INTO users (username, password, email, phone, student_id, college, role, avatar) VALUES
('admin', 'admin123', 'admin@campus.edu', '13800000000', 'ADMIN001', '系统管理', 'admin', 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin'),
('zhangsan', '123456', 'zhangsan@campus.edu', '13800000001', '2023001', '计算机学院', 'user', 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhangsan'),
('lisi', '123456', 'lisi@campus.edu', '13800000002', '2023002', '经济管理学院', 'user', 'https://api.dicebear.com/7.x/avataaars/svg?seed=lisi'),
('wangwu', '123456', 'wangwu@campus.edu', '13800000003', '2023003', '文学院', 'user', 'https://api.dicebear.com/7.x/avataaars/svg?seed=wangwu'),
('zhaoliu', '123456', 'zhaoliu@campus.edu', '13800000004', '2023004', '理学院', 'user', 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhaoliu');

-- 插入演示数据：分类
INSERT INTO categories (name, icon, description, sort_order) VALUES
('电子产品', '📱', '手机、电脑、平板、耳机等数码产品', 1),
('书籍教材', '📚', '专业教材、考研书籍、课外读物等', 2),
('生活用品', '🏠', '宿舍用品、衣物鞋包、日常用品', 3),
('运动户外', '⚽', '运动器材、户外装备、健身用品', 4),
('美妆服饰', '👗', '服装、化妆品、配饰', 5),
('学习办公', '✏️', '文具、办公用品、学习资料', 6),
('数码配件', '🎧', '充电器、数据线、耳机、鼠标键盘', 7),
('其他物品', '📦', '其他杂项物品', 8);

-- 插入演示数据：商品
INSERT INTO products (title, description, price, original_price, images, category_id, user_id, `condition`, view_count, location, contact_info) VALUES
('95新iPhone 13 128G', '自用iPhone 13，128G蓝色，电池健康度92%，无磕碰，带原装充电器和盒子，毕业急出。', 3200.00, 5999.00, 'https://images.unsplash.com/photo-1632633173522-47456de71b76?w=800,https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800', 1, 2, 'like_new', 156, '1号宿舍楼', '微信: zhangsan_001'),
('Python编程从入门到实践', '全新未拆封，Python经典教材，适合初学者，买多了一本低价转让。', 45.00, 89.00, 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=800', 2, 3, 'new', 89, '2号宿舍楼', 'QQ: 123456789'),
('小米手环7 NFC版', '小米手环7 NFC版，成色9成新，功能正常，支持公交卡门禁卡，送原装表带2条。', 150.00, 299.00, 'https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=800', 1, 2, 'good', 234, '图书馆', '电话: 13800000001'),
('高等数学同济第七版 上下册', '高数教材上下册，有少量笔记，不影响使用，考研必备。', 30.00, 80.00, 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800', 2, 4, 'good', 456, '3号宿舍楼', '微信: wangwu123'),
('篮球 斯伯丁标准比赛用球', '斯伯丁篮球，标准7号球，打过几次，手感好，气针网兜都在。', 80.00, 169.00, 'https://images.unsplash.com/photo-1519861531473-9200262188bf?w=800', 4, 5, 'good', 178, '体育馆', '微信: zhaoliu_basketball'),
('罗技G304无线游戏鼠标', '罗技G304无线鼠标，99新，使用时间不超过1个月，包装齐全，游戏办公都适用。', 180.00, 299.00, 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=800', 7, 3, 'like_new', 321, '2号宿舍楼', 'QQ: 987654321'),
('宿舍床上书桌', '宿舍神器床上书桌，可折叠，几乎全新，因为换宿舍带不走低价出。', 35.00, 79.00, 'https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=800', 3, 4, 'like_new', 267, '3号宿舍楼', '电话: 13800000003'),
('AirPods Pro 一代', 'AirPods Pro第一代，功能完好，降噪效果好，原装充电盒，送硅胶保护套。', 550.00, 1799.00, 'https://images.unsplash.com/photo-1588423771073-b8903fbb85b5?w=800', 7, 2, 'good', 445, '1号宿舍楼', '微信: zhangsan_001'),
('瑜伽垫 加厚防滑款', 'TPE瑜伽垫，8mm加厚，防滑耐磨，用了几次就闲置了，送收纳袋。', 40.00, 99.00, 'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800', 4, 5, 'good', 123, '体育馆', '微信: zhaoliu_sport'),
('机械键盘 青轴87键', '有线机械键盘，青轴87键，RGB背光，打字手感清脆，95新。', 120.00, 249.00, 'https://images.unsplash.com/photo-1541140532154-b024d705b90a?w=800', 7, 3, 'like_new', 198, '计算机学院', 'QQ: 123456789'),
('考研英语真题全套', '考研英语一历年真题，从2000年到2024年，解析详细，考研必备。', 60.00, 128.00, 'https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?w=800', 2, 4, 'good', 567, '文学院', '微信: wangwu123'),
('滑板 双翘专业板', '双翘滑板，专业板面，适合初学者，用过几次，送护具一套。', 150.00, 320.00, 'https://images.unsplash.com/photo-1547447134-cd3f5c716030?w=800', 4, 5, 'good', 234, '操场', '微信: zhaoliu_skate'),
('Kindle Paperwhite 5', 'Kindle Paperwhite第5代，6.8寸屏幕，8G内存，成色95新，看书神器。', 700.00, 1199.00, 'https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=800', 1, 2, 'like_new', 389, '1号宿舍楼', '电话: 13800000001'),
('Nike Air Force 1 42码', '耐克空军一号，经典白色，42码，成色8新，正品支持鉴定，自穿闲置。', 260.00, 799.00, 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800', 5, 3, 'good', 456, '2号宿舍楼', 'QQ: 987654321'),
('保温杯 膳魔师500ml', '膳魔师保温杯，500ml黑色，保温效果好，几乎全新，朋友送的没用过。', 80.00, 198.00, 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=800', 3, 4, 'new', 178, '3号宿舍楼', '微信: wangwu123');

-- 插入演示数据：收藏
INSERT INTO favorites (user_id, product_id) VALUES
(3, 1), (3, 3), (4, 2), (4, 5), (5, 1), (5, 8), (2, 5), (2, 7);

-- 插入演示数据：消息
INSERT INTO messages (sender_id, receiver_id, product_id, content, is_read) VALUES
(3, 2, 1, '你好，请问iPhone 13还在吗？', 1),
(2, 3, 1, '在的，还没出', 0),
(3, 2, 1, '能小刀吗？3000自取', 0),
(4, 5, 5, '篮球能优惠点不？', 1),
(5, 4, 5, '最低70，诚心要的话', 0);

-- 插入演示数据：评价
INSERT INTO reviews (product_id, user_id, rating, content) VALUES
(1, 3, 5, '手机成色很好，卖家很诚信，沟通愉快！'),
(1, 4, 4, '整体不错，电池健康度和描述一致，就是有点小划痕，可以接受。'),
(2, 2, 5, '书是全新的，比书店便宜一半，太划算了！'),
(3, 4, 5, '手环功能正常，NFC很方便，卖家还送了表带，好评！'),
(6, 2, 4, '鼠标手感很好，续航也不错，就是包装有点旧。'),
(8, 5, 5, '降噪效果很棒！和描述一致，发货也快。'),
(5, 3, 4, '篮球手感不错，就是稍微有点旧，整体还行。'),
(13, 4, 5, '鞋子是正品，成色可以，价格也合理。');

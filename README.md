# 校园二手跳蚤市场

一个基于 Python Flask + Vue3 + MySQL 的校园二手交易平台。

## 功能特性

### 用户功能
- 用户注册/登录
- 浏览二手商品列表
- 按分类、价格、成色筛选商品
- 搜索商品
- 查看商品详情
- 收藏商品
- 发布自己的二手商品
- 个人中心管理（我的商品、个人信息）
- 消息中心（与卖家/买家沟通）

### 管理员功能
- 数据概览仪表盘
- 用户管理（启用/禁用用户）
- 商品管理（上架/下架、删除）
- 分类管理（增删改查）
- 消息查看

## 技术栈

**后端**
- Python 3.x
- Flask 3.0
- Flask-CORS
- PyMySQL
- python-dotenv

**前端**
- Vue 3
- Vue Router
- Element Plus
- Axios
- Vite

**数据库**
- MySQL 5.7+

## 项目结构

```
校园二手平台/
├── backend/                 # 后端项目
│   ├── app.py              # 主应用入口
│   ├── config.py           # 配置文件
│   ├── database.py         # 数据库连接
│   ├── requirements.txt    # Python依赖
│   └── .env                # 环境变量
├── frontend/               # 前端项目
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   ├── components/     # 公共组件
│   │   ├── api/            # API封装
│   │   ├── router/         # 路由配置
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── sql/                     # 数据库脚本
│   └── campus_market.sql
└── README.md
```

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- MySQL 5.7+

### 1. 数据库准备

确保MySQL服务已启动，然后导入数据库脚本：

```bash
# 使用MySQL命令行
mysql -u root -p111111 < sql/campus_market.sql

# 或者在MySQL客户端中执行
source e:/zhuomian/校园二手平台/sql/campus_market.sql
```

**数据库配置**（默认）:
- 主机: localhost
- 端口: 3306
- 用户名: root
- 密码: 111111
- 数据库名: campus_market

如需修改配置，请编辑 `backend/.env` 文件。

### 2. 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
# source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python app.py
```

后端服务将在 http://localhost:5000 启动

### 3. 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 http://localhost:5173 启动

## 演示账号

### 管理员账号
- 用户名: `admin`
- 密码: `admin123`

### 普通用户账号
- 用户名: `zhangsan`
- 密码: `123456`

其他测试用户:
- lisi / 123456
- wangwu / 123456
- zhaoliu / 123456

## 页面说明

| 页面 | 路径 | 说明 |
|------|------|------|
| 首页 | / | 展示分类和最新商品 |
| 登录 | /login | 用户登录 |
| 注册 | /register | 用户注册 |
| 商品列表 | /products | 筛选和搜索商品 |
| 商品详情 | /product/:id | 查看商品详情 |
| 发布商品 | /publish | 发布新商品（需登录） |
| 个人中心 | /profile | 管理我的商品和信息 |
| 我的收藏 | /favorites | 查看收藏的商品 |
| 消息中心 | /messages | 收发消息 |
| 管理后台 | /admin | 管理员入口 |

## API接口

### 认证相关
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 退出登录
- `GET /api/auth/current` - 获取当前用户

### 商品相关
- `GET /api/products` - 获取商品列表
- `GET /api/products/:id` - 获取商品详情
- `POST /api/products` - 发布商品
- `PUT /api/products/:id` - 更新商品
- `DELETE /api/products/:id` - 删除商品

### 分类相关
- `GET /api/categories` - 获取分类列表

### 用户相关
- `GET /api/user/products` - 获取我的商品
- `GET /api/user/profile` - 获取个人信息
- `PUT /api/user/profile` - 更新个人信息

### 收藏相关
- `GET /api/favorites` - 获取收藏列表
- `POST /api/favorites/:id` - 切换收藏状态
- `GET /api/favorites/:id/check` - 检查是否收藏

### 消息相关
- `GET /api/messages` - 获取消息列表
- `POST /api/messages` - 发送消息

### 管理后台
- `GET /api/admin/stats` - 获取统计数据
- `GET /api/admin/users` - 用户列表
- `PUT /api/admin/users/:id/status` - 更新用户状态
- `GET /api/admin/products` - 商品列表
- `GET /api/admin/categories` - 分类列表
- `POST /api/admin/categories` - 添加分类
- `PUT /api/admin/categories/:id` - 更新分类
- `DELETE /api/admin/categories/:id` - 删除分类
- `GET /api/admin/messages` - 消息列表

## 常见问题

### 1. 数据库连接失败
- 检查MySQL服务是否启动
- 检查backend/.env中的数据库配置是否正确
- 确认密码是否为111111

### 2. 跨域问题
- 确保后端和前端都使用localhost域名
- Vite已配置代理，前端请求会自动转发到后端

### 3. 前端依赖安装失败
- 尝试使用国内镜像: `npm config set registry https://registry.npmmirror.com`
- 删除node_modules后重新安装

## 开发说明

本项目为教学演示项目，生产环境使用时请注意：
- 密码应进行加密存储
- 添加图片上传功能
- 完善权限验证
- 添加错误处理和日志
- 使用更安全的session配置

## License

MIT

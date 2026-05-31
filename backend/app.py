from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import os
import uuid
from werkzeug.utils import secure_filename
from config import Config
from database import execute_query

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
CORS(app, supports_credentials=True, resources={r"/*": {"origins": "http://localhost:5173"}})

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def split_images(images_str):
    if not images_str:
        return []
    if '|||' in images_str:
        return [img for img in images_str.split('|||') if img]
    return [img for img in images_str.split(',') if img]

def join_images(images_list):
    return '|||'.join(images_list) if images_list else ''

CONDITION_MAP = {
    'new': '全新',
    'like_new': '99新',
    'good': '9成新',
    'fair': '8成新',
    'poor': '较旧'
}

def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return None
    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetchone=True)
    return user

@app.route('/api/health')
def health_check():
    return jsonify({'status': 'ok', 'message': 'Server is running'})

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有文件'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': '没有选择文件'})

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': '不支持的文件格式，仅支持 png/jpg/jpeg/gif/webp'})

    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    url = f"/uploads/{filename}"
    return jsonify({'success': True, 'url': url})

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    phone = data.get('phone')
    student_id = data.get('student_id')
    college = data.get('college')

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'})

    existing = execute_query("SELECT id FROM users WHERE username = %s", (username,), fetchone=True)
    if existing:
        return jsonify({'success': False, 'message': '用户名已存在'})

    avatar = f"https://api.dicebear.com/7.x/avataaars/svg?seed={username}"
    result = execute_query(
        "INSERT INTO users (username, password, email, phone, student_id, college, avatar) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (username, password, email, phone, student_id, college, avatar)
    )

    if result:
        return jsonify({'success': True, 'message': '注册成功'})
    return jsonify({'success': False, 'message': '注册失败'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'})

    user = execute_query("SELECT * FROM users WHERE username = %s", (username,), fetchone=True)
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})

    if user['password'] != password:
        return jsonify({'success': False, 'message': '密码错误'})

    if user.get('status') == 0:
        return jsonify({'success': False, 'message': '账号已被禁用'})

    session.permanent = True
    session['user_id'] = user['id']
    session['username'] = user['username']
    session['role'] = user['role']

    return jsonify({
        'success': True,
        'message': '登录成功',
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'phone': user['phone'],
            'avatar': user['avatar'],
            'student_id': user['student_id'],
            'college': user['college'],
            'role': user['role']
        }
    })

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': '退出成功'})

@app.route('/api/auth/current')
def current_user():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '未登录'}), 401
    return jsonify({
        'success': True,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'phone': user['phone'],
            'avatar': user['avatar'],
            'student_id': user['student_id'],
            'college': user['college'],
            'role': user['role']
        }
    })

@app.route('/api/categories')
def get_categories():
    categories = execute_query("SELECT * FROM categories ORDER BY sort_order", fetchall=True)
    return jsonify({'success': True, 'data': categories or []})

@app.route('/api/products')
def get_products():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 12))
    category_id = request.args.get('category_id')
    keyword = request.args.get('keyword')
    sort = request.args.get('sort', 'newest')
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    condition = request.args.get('condition')

    offset = (page - 1) * per_page
    where_clauses = ["p.status = 'on_sale'"]
    params = []

    if category_id:
        where_clauses.append("p.category_id = %s")
        params.append(category_id)
    if keyword:
        where_clauses.append("(p.title LIKE %s OR p.description LIKE %s)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    if min_price:
        where_clauses.append("p.price >= %s")
        params.append(min_price)
    if max_price:
        where_clauses.append("p.price <= %s")
        params.append(max_price)
    if condition:
        where_clauses.append("p.condition = %s")
        params.append(condition)

    where_sql = " AND ".join(where_clauses)

    order_sql = "p.created_at DESC"
    if sort == 'price_asc':
        order_sql = "p.price ASC"
    elif sort == 'price_desc':
        order_sql = "p.price DESC"
    elif sort == 'views':
        order_sql = "p.view_count DESC"

    count_sql = f"SELECT COUNT(*) as total FROM products p WHERE {where_sql}"
    total_result = execute_query(count_sql, tuple(params), fetchone=True)
    total = total_result['total'] if total_result else 0

    sql = f"""
        SELECT p.*, c.name as category_name, u.username as seller_name, u.avatar as seller_avatar
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN users u ON p.user_id = u.id
        WHERE {where_sql}
        ORDER BY {order_sql}
        LIMIT %s OFFSET %s
    """
    params.extend([per_page, offset])
    products = execute_query(sql, tuple(params), fetchall=True)

    if products:
        for p in products:
            if p['images']:
                p['images'] = split_images(p['images'])
            p['condition_text'] = CONDITION_MAP.get(p['condition'], p['condition'])

    return jsonify({
        'success': True,
        'data': products or [],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })

@app.route('/api/products/<int:product_id>')
def get_product_detail(product_id):
    execute_query("UPDATE products SET view_count = view_count + 1 WHERE id = %s", (product_id,))

    sql = """
        SELECT p.*, c.name as category_name, u.username as seller_name, 
               u.avatar as seller_avatar, u.college as seller_college, u.phone as seller_phone
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN users u ON p.user_id = u.id
        WHERE p.id = %s
    """
    product = execute_query(sql, (product_id,), fetchone=True)

    if not product:
        return jsonify({'success': False, 'message': '商品不存在'})

    if product['images']:
        product['images'] = split_images(product['images'])
    product['condition_text'] = CONDITION_MAP.get(product['condition'], product['condition'])

    return jsonify({'success': True, 'data': product})

@app.route('/api/products', methods=['POST'])
def create_product():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    data = request.json
    title = data.get('title')
    description = data.get('description', '')
    price = data.get('price')
    original_price = data.get('original_price')
    images = data.get('images', [])
    category_id = data.get('category_id')
    condition = data.get('condition', 'good')
    location = data.get('location', '')
    contact_info = data.get('contact_info', '')

    if not title or not price:
        return jsonify({'success': False, 'message': '标题和价格不能为空'})

    images_str = join_images(images)

    result = execute_query("""
        INSERT INTO products (title, description, price, original_price, images, category_id, user_id, `condition`, location, contact_info)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (title, description, price, original_price, images_str, category_id, user['id'], condition, location, contact_info))

    if result:
        return jsonify({'success': True, 'message': '发布成功'})
    return jsonify({'success': False, 'message': '发布失败'})

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    product = execute_query("SELECT * FROM products WHERE id = %s", (product_id,), fetchone=True)
    if not product:
        return jsonify({'success': False, 'message': '商品不存在'})

    if product['user_id'] != user['id'] and user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限修改'}), 403

    data = request.json
    title = data.get('title', product['title'])
    description = data.get('description', product['description'])
    price = data.get('price', product['price'])
    original_price = data.get('original_price', product['original_price'])
    images = data.get('images')
    category_id = data.get('category_id', product['category_id'])
    condition = data.get('condition', product['condition'])
    location = data.get('location', product['location'])
    contact_info = data.get('contact_info', product['contact_info'])
    status = data.get('status')

    images_str = join_images(images) if images is not None else product['images']

    update_fields = ['title=%s', 'description=%s', 'price=%s', 'original_price=%s', 'images=%s', 
                     'category_id=%s', '`condition`=%s', 'location=%s', 'contact_info=%s']
    params = [title, description, price, original_price, images_str, category_id, condition, location, contact_info]

    if status and (user['role'] == 'admin' or product['user_id'] == user['id']):
        update_fields.append('status=%s')
        params.append(status)

    params.append(product_id)
    sql = f"UPDATE products SET {', '.join(update_fields)} WHERE id = %s"

    result = execute_query(sql, tuple(params))
    if result is not None:
        return jsonify({'success': True, 'message': '更新成功'})
    return jsonify({'success': False, 'message': '更新失败'})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    product = execute_query("SELECT * FROM products WHERE id = %s", (product_id,), fetchone=True)
    if not product:
        return jsonify({'success': False, 'message': '商品不存在'})

    if product['user_id'] != user['id'] and user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限删除'}), 403

    result = execute_query("DELETE FROM products WHERE id = %s", (product_id,))
    if result:
        return jsonify({'success': True, 'message': '删除成功'})
    return jsonify({'success': False, 'message': '删除失败'})

@app.route('/api/user/products')
def get_user_products():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    status = request.args.get('status')
    where_sql = "p.user_id = %s"
    params = [user['id']]

    if status:
        where_sql += " AND p.status = %s"
        params.append(status)

    sql = f"""
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE {where_sql}
        ORDER BY p.created_at DESC
    """
    products = execute_query(sql, tuple(params), fetchall=True)

    if products:
        for p in products:
            if p['images']:
                p['images'] = split_images(p['images'])
            p['condition_text'] = CONDITION_MAP.get(p['condition'], p['condition'])

    return jsonify({'success': True, 'data': products or []})

@app.route('/api/favorites')
def get_favorites():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    sql = """
        SELECT f.*, p.title, p.price, p.images, p.status, u.username as seller_name
        FROM favorites f
        JOIN products p ON f.product_id = p.id
        JOIN users u ON p.user_id = u.id
        WHERE f.user_id = %s
        ORDER BY f.created_at DESC
    """
    favorites = execute_query(sql, (user['id'],), fetchall=True)

    if favorites:
        for f in favorites:
            if f['images']:
                f['images'] = split_images(f['images'])

    return jsonify({'success': True, 'data': favorites or []})

@app.route('/api/favorites/<int:product_id>', methods=['POST'])
def toggle_favorite(product_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    existing = execute_query("SELECT id FROM favorites WHERE user_id = %s AND product_id = %s", 
                            (user['id'], product_id), fetchone=True)

    if existing:
        execute_query("DELETE FROM favorites WHERE id = %s", (existing['id'],))
        return jsonify({'success': True, 'is_favorite': False, 'message': '已取消收藏'})
    else:
        execute_query("INSERT INTO favorites (user_id, product_id) VALUES (%s, %s)", 
                     (user['id'], product_id))
        return jsonify({'success': True, 'is_favorite': True, 'message': '收藏成功'})

@app.route('/api/favorites/<int:product_id>/check')
def check_favorite(product_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': True, 'is_favorite': False})

    existing = execute_query("SELECT id FROM favorites WHERE user_id = %s AND product_id = %s", 
                            (user['id'], product_id), fetchone=True)
    return jsonify({'success': True, 'is_favorite': bool(existing)})

@app.route('/api/messages')
def get_messages():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    other_id = request.args.get('other_id')
    if not other_id:
        sql = """
            SELECT m.*, 
                CASE WHEN m.sender_id = %s THEN u2.username ELSE u1.username END as other_name,
                CASE WHEN m.sender_id = %s THEN u2.avatar ELSE u1.avatar END as other_avatar,
                p.title as product_title
            FROM messages m
            LEFT JOIN users u1 ON m.sender_id = u1.id
            LEFT JOIN users u2 ON m.receiver_id = u2.id
            LEFT JOIN products p ON m.product_id = p.id
            WHERE m.sender_id = %s OR m.receiver_id = %s
            ORDER BY m.created_at DESC
        """
        messages = execute_query(sql, (user['id'], user['id'], user['id'], user['id']), fetchall=True)

        conversations = {}
        for msg in messages:
            other_id = msg['receiver_id'] if msg['sender_id'] == user['id'] else msg['sender_id']
            if other_id not in conversations:
                conversations[other_id] = {
                    'other_id': other_id,
                    'other_name': msg['other_name'],
                    'other_avatar': msg['other_avatar'],
                    'last_message': msg['content'],
                    'last_time': msg['created_at'],
                    'unread': 0
                }
            if msg['receiver_id'] == user['id'] and not msg['is_read']:
                conversations[other_id]['unread'] += 1

        return jsonify({'success': True, 'data': list(conversations.values())})

    sql = """
        SELECT m.*, u1.username as sender_name, u1.avatar as sender_avatar
        FROM messages m
        LEFT JOIN users u1 ON m.sender_id = u1.id
        WHERE (m.sender_id = %s AND m.receiver_id = %s) OR (m.sender_id = %s AND m.receiver_id = %s)
        ORDER BY m.created_at ASC
    """
    messages = execute_query(sql, (user['id'], other_id, other_id, user['id']), fetchall=True)

    execute_query("UPDATE messages SET is_read = 1 WHERE sender_id = %s AND receiver_id = %s", 
                 (other_id, user['id']))

    return jsonify({'success': True, 'data': messages or []})

@app.route('/api/messages', methods=['POST'])
def send_message():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    data = request.json
    receiver_id = data.get('receiver_id')
    content = data.get('content')
    product_id = data.get('product_id')

    if not receiver_id or not content:
        return jsonify({'success': False, 'message': '接收者和内容不能为空'})

    result = execute_query(
        "INSERT INTO messages (sender_id, receiver_id, product_id, content) VALUES (%s, %s, %s, %s)",
        (user['id'], receiver_id, product_id, content)
    )

    if result:
        return jsonify({'success': True, 'message': '发送成功'})
    return jsonify({'success': False, 'message': '发送失败'})

@app.route('/api/products/<int:product_id>/reviews')
def get_product_reviews(product_id):
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    offset = (page - 1) * per_page

    count_sql = "SELECT COUNT(*) as total FROM reviews WHERE product_id = %s"
    total_result = execute_query(count_sql, (product_id,), fetchone=True)
    total = total_result['total'] if total_result else 0

    avg_sql = "SELECT ROUND(AVG(rating), 1) as avg_rating FROM reviews WHERE product_id = %s"
    avg_result = execute_query(avg_sql, (product_id,), fetchone=True)
    avg_rating = avg_result['avg_rating'] if avg_result and avg_result['avg_rating'] else 0

    sql = """
        SELECT r.*, u.username, u.avatar, u.college
        FROM reviews r
        LEFT JOIN users u ON r.user_id = u.id
        WHERE r.product_id = %s
        ORDER BY r.created_at DESC
        LIMIT %s OFFSET %s
    """
    reviews = execute_query(sql, (product_id, per_page, offset), fetchall=True)

    return jsonify({
        'success': True,
        'data': reviews or [],
        'total': total,
        'avg_rating': float(avg_rating),
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })

@app.route('/api/products/<int:product_id>/reviews', methods=['POST'])
def create_review(product_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    product = execute_query("SELECT * FROM products WHERE id = %s", (product_id,), fetchone=True)
    if not product:
        return jsonify({'success': False, 'message': '商品不存在'})

    data = request.json
    rating = data.get('rating', 5)
    content = data.get('content', '').strip()

    if not content:
        return jsonify({'success': False, 'message': '评价内容不能为空'})

    if rating < 1 or rating > 5:
        return jsonify({'success': False, 'message': '评分必须在1-5之间'})

    existing = execute_query(
        "SELECT id FROM reviews WHERE product_id = %s AND user_id = %s",
        (product_id, user['id']), fetchone=True
    )
    if existing:
        return jsonify({'success': False, 'message': '您已评价过该商品'})

    result = execute_query(
        "INSERT INTO reviews (product_id, user_id, rating, content) VALUES (%s, %s, %s, %s)",
        (product_id, user['id'], rating, content)
    )

    if result:
        return jsonify({'success': True, 'message': '评价成功'})
    return jsonify({'success': False, 'message': '评价失败'})

@app.route('/api/orders', methods=['POST'])
def create_order():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    data = request.json
    product_id = data.get('product_id')
    payment_method = data.get('payment_method', 'wechat')

    if not product_id:
        return jsonify({'success': False, 'message': '商品ID不能为空'})

    product = execute_query("SELECT * FROM products WHERE id = %s", (product_id,), fetchone=True)
    if not product:
        return jsonify({'success': False, 'message': '商品不存在'})

    if product['status'] != 'on_sale':
        return jsonify({'success': False, 'message': '商品已下架或已售出'})

    if product['user_id'] == user['id']:
        return jsonify({'success': False, 'message': '不能购买自己的商品'})

    existing = execute_query(
        "SELECT id FROM orders WHERE product_id = %s AND buyer_id = %s AND status IN ('pending','paid')",
        (product_id, user['id']), fetchone=True
    )
    if existing:
        return jsonify({'success': False, 'message': '您已有该商品的待支付订单'})

    order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"

    result = execute_query(
        "INSERT INTO orders (order_no, product_id, buyer_id, seller_id, price, payment_method) VALUES (%s, %s, %s, %s, %s, %s)",
        (order_no, product_id, user['id'], product['user_id'], product['price'], payment_method)
    )

    if result:
        order = execute_query("SELECT * FROM orders WHERE order_no = %s", (order_no,), fetchone=True)
        return jsonify({'success': True, 'message': '订单创建成功', 'data': order})
    return jsonify({'success': False, 'message': '创建订单失败'})

@app.route('/api/orders/<int:order_id>')
def get_order(order_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    sql = """
        SELECT o.*, p.title as product_title, p.images as product_images, p.description as product_description,
               u1.username as buyer_name, u1.avatar as buyer_avatar,
               u2.username as seller_name, u2.avatar as seller_avatar, u2.phone as seller_phone, u2.college as seller_college
        FROM orders o
        LEFT JOIN products p ON o.product_id = p.id
        LEFT JOIN users u1 ON o.buyer_id = u1.id
        LEFT JOIN users u2 ON o.seller_id = u2.id
        WHERE o.id = %s
    """
    order = execute_query(sql, (order_id,), fetchone=True)
    if not order:
        return jsonify({'success': False, 'message': '订单不存在'})

    if order['buyer_id'] != user['id'] and order['seller_id'] != user['id'] and user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限查看'}), 403

    if order['product_images']:
        order['product_images'] = split_images(order['product_images'])

    return jsonify({'success': True, 'data': order})

@app.route('/api/orders/<int:order_id>/pay', methods=['POST'])
def simulate_pay(order_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    order = execute_query("SELECT * FROM orders WHERE id = %s", (order_id,), fetchone=True)
    if not order:
        return jsonify({'success': False, 'message': '订单不存在'})

    if order['buyer_id'] != user['id']:
        return jsonify({'success': False, 'message': '无权限操作'}), 403

    if order['status'] != 'pending':
        return jsonify({'success': False, 'message': f'订单状态为{order["status"]}，无法支付'})

    execute_query("UPDATE orders SET status = 'paid' WHERE id = %s", (order_id,))
    execute_query("UPDATE products SET status = 'sold' WHERE id = %s", (order['product_id'],))

    return jsonify({'success': True, 'message': '支付成功'})

@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    order = execute_query("SELECT * FROM orders WHERE id = %s", (order_id,), fetchone=True)
    if not order:
        return jsonify({'success': False, 'message': '订单不存在'})

    if order['buyer_id'] != user['id'] and order['seller_id'] != user['id']:
        return jsonify({'success': False, 'message': '无权限操作'}), 403

    if order['status'] not in ('pending', 'paid'):
        return jsonify({'success': False, 'message': '订单状态无法取消'})

    execute_query("UPDATE orders SET status = 'cancelled' WHERE id = %s", (order_id,))

    if order['status'] == 'paid':
        execute_query("UPDATE products SET status = 'on_sale' WHERE id = %s", (order['product_id'],))

    return jsonify({'success': True, 'message': '订单已取消'})

@app.route('/api/orders/<int:order_id>/confirm', methods=['POST'])
def confirm_order(order_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    order = execute_query("SELECT * FROM orders WHERE id = %s", (order_id,), fetchone=True)
    if not order:
        return jsonify({'success': False, 'message': '订单不存在'})

    if order['seller_id'] != user['id']:
        return jsonify({'success': False, 'message': '只有卖家可以确认收货'}), 403

    if order['status'] != 'paid':
        return jsonify({'success': False, 'message': '订单状态无法确认'})

    execute_query("UPDATE orders SET status = 'completed' WHERE id = %s", (order_id,))

    return jsonify({'success': True, 'message': '已确认收货'})

@app.route('/api/user/orders')
def get_user_orders():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    role = request.args.get('role', 'buyer')
    status = request.args.get('status')

    if role == 'seller':
        where_sql = "o.seller_id = %s"
    else:
        where_sql = "o.buyer_id = %s"
    params = [user['id']]

    if status:
        where_sql += " AND o.status = %s"
        params.append(status)

    sql = f"""
        SELECT o.*, p.title as product_title, p.images as product_images,
               u1.username as buyer_name, u1.avatar as buyer_avatar,
               u2.username as seller_name, u2.avatar as seller_avatar
        FROM orders o
        LEFT JOIN products p ON o.product_id = p.id
        LEFT JOIN users u1 ON o.buyer_id = u1.id
        LEFT JOIN users u2 ON o.seller_id = u2.id
        WHERE {where_sql}
        ORDER BY o.created_at DESC
    """
    orders = execute_query(sql, tuple(params), fetchall=True)

    for o in orders or []:
        if o.get('product_images'):
            o['product_images'] = split_images(o['product_images'])

    return jsonify({'success': True, 'data': orders or []})

@app.route('/api/user/profile', methods=['GET'])
def get_profile():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401
    return jsonify({
        'success': True,
        'data': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'phone': user['phone'],
            'avatar': user['avatar'],
            'student_id': user['student_id'],
            'college': user['college'],
            'role': user['role'],
            'created_at': user['created_at']
        }
    })

@app.route('/api/user/profile', methods=['PUT'])
def update_profile():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    data = request.json
    email = data.get('email', user['email'])
    phone = data.get('phone', user['phone'])
    college = data.get('college', user['college'])

    result = execute_query(
        "UPDATE users SET email = %s, phone = %s, college = %s WHERE id = %s",
        (email, phone, college, user['id'])
    )

    if result is not None:
        return jsonify({'success': True, 'message': '更新成功'})
    return jsonify({'success': False, 'message': '更新失败'})

@app.route('/api/admin/stats')
def admin_stats():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    user_count = execute_query("SELECT COUNT(*) as count FROM users", fetchone=True)
    product_count = execute_query("SELECT COUNT(*) as count FROM products", fetchone=True)
    category_count = execute_query("SELECT COUNT(*) as count FROM categories", fetchone=True)
    message_count = execute_query("SELECT COUNT(*) as count FROM messages", fetchone=True)
    today_products = execute_query("SELECT COUNT(*) as count FROM products WHERE DATE(created_at) = CURDATE()", fetchone=True)
    today_users = execute_query("SELECT COUNT(*) as count FROM users WHERE DATE(created_at) = CURDATE()", fetchone=True)

    return jsonify({
        'success': True,
        'data': {
            'user_count': user_count['count'] if user_count else 0,
            'product_count': product_count['count'] if product_count else 0,
            'category_count': category_count['count'] if category_count else 0,
            'message_count': message_count['count'] if message_count else 0,
            'today_products': today_products['count'] if today_products else 0,
            'today_users': today_users['count'] if today_users else 0
        }
    })

@app.route('/api/admin/users')
def admin_users():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    keyword = request.args.get('keyword', '')
    offset = (page - 1) * per_page

    where_sql = "1=1"
    params = []
    if keyword:
        where_sql = "(username LIKE %s OR email LIKE %s OR student_id LIKE %s)"
        params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])

    count_sql = f"SELECT COUNT(*) as total FROM users WHERE {where_sql}"
    total_result = execute_query(count_sql, tuple(params), fetchone=True)
    total = total_result['total'] if total_result else 0

    sql = f"SELECT * FROM users WHERE {where_sql} ORDER BY created_at DESC LIMIT %s OFFSET %s"
    params.extend([per_page, offset])
    users = execute_query(sql, tuple(params), fetchall=True)

    for u in users or []:
        u.pop('password', None)

    return jsonify({
        'success': True,
        'data': users or [],
        'total': total,
        'page': page,
        'per_page': per_page
    })

@app.route('/api/admin/users/<int:user_id>/status', methods=['PUT'])
def admin_user_status(user_id):
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    if user_id == user['id']:
        return jsonify({'success': False, 'message': '不能禁用自己'})

    data = request.json
    status = data.get('status', 1)

    result = execute_query("UPDATE users SET status = %s WHERE id = %s", (status, user_id))
    if result is not None:
        return jsonify({'success': True, 'message': '更新成功'})
    return jsonify({'success': False, 'message': '更新失败'})

@app.route('/api/admin/products')
def admin_products():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    keyword = request.args.get('keyword', '')
    status = request.args.get('status', '')
    offset = (page - 1) * per_page

    where_sql = "1=1"
    params = []
    if keyword:
        where_sql = "(p.title LIKE %s OR u.username LIKE %s)"
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    if status:
        where_sql += " AND p.status = %s"
        params.append(status)

    count_sql = f"""
        SELECT COUNT(*) as total FROM products p
        LEFT JOIN users u ON p.user_id = u.id
        WHERE {where_sql}
    """
    total_result = execute_query(count_sql, tuple(params), fetchone=True)
    total = total_result['total'] if total_result else 0

    sql = f"""
        SELECT p.*, u.username as seller_name, c.name as category_name
        FROM products p
        LEFT JOIN users u ON p.user_id = u.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE {where_sql}
        ORDER BY p.created_at DESC
        LIMIT %s OFFSET %s
    """
    params.extend([per_page, offset])
    products = execute_query(sql, tuple(params), fetchall=True)

    return jsonify({
        'success': True,
        'data': products or [],
        'total': total,
        'page': page,
        'per_page': per_page
    })

@app.route('/api/admin/categories', methods=['GET'])
def admin_categories():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    categories = execute_query("SELECT * FROM categories ORDER BY sort_order", fetchall=True)
    return jsonify({'success': True, 'data': categories or []})

@app.route('/api/admin/categories', methods=['POST'])
def admin_create_category():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    data = request.json
    name = data.get('name')
    icon = data.get('icon', '')
    description = data.get('description', '')
    sort_order = data.get('sort_order', 0)

    if not name:
        return jsonify({'success': False, 'message': '分类名称不能为空'})

    result = execute_query(
        "INSERT INTO categories (name, icon, description, sort_order) VALUES (%s, %s, %s, %s)",
        (name, icon, description, sort_order)
    )

    if result:
        return jsonify({'success': True, 'message': '创建成功'})
    return jsonify({'success': False, 'message': '创建失败'})

@app.route('/api/admin/categories/<int:category_id>', methods=['PUT'])
def admin_update_category(category_id):
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    data = request.json
    name = data.get('name')
    icon = data.get('icon')
    description = data.get('description')
    sort_order = data.get('sort_order')

    result = execute_query(
        "UPDATE categories SET name = COALESCE(%s, name), icon = COALESCE(%s, icon), description = COALESCE(%s, description), sort_order = COALESCE(%s, sort_order) WHERE id = %s",
        (name, icon, description, sort_order, category_id)
    )

    if result is not None:
        return jsonify({'success': True, 'message': '更新成功'})
    return jsonify({'success': False, 'message': '更新失败'})

@app.route('/api/admin/categories/<int:category_id>', methods=['DELETE'])
def admin_delete_category(category_id):
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    result = execute_query("DELETE FROM categories WHERE id = %s", (category_id,))
    if result:
        return jsonify({'success': True, 'message': '删除成功'})
    return jsonify({'success': False, 'message': '删除失败'})

@app.route('/api/admin/messages')
def admin_messages():
    user = get_current_user()
    if not user or user['role'] != 'admin':
        return jsonify({'success': False, 'message': '无权限'}), 403

    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    offset = (page - 1) * per_page

    count_sql = "SELECT COUNT(*) as total FROM messages"
    total_result = execute_query(count_sql, fetchone=True)
    total = total_result['total'] if total_result else 0

    sql = """
        SELECT m.*, u1.username as sender_name, u2.username as receiver_name, p.title as product_title
        FROM messages m
        LEFT JOIN users u1 ON m.sender_id = u1.id
        LEFT JOIN users u2 ON m.receiver_id = u2.id
        LEFT JOIN products p ON m.product_id = p.id
        ORDER BY m.created_at DESC
        LIMIT %s OFFSET %s
    """
    messages = execute_query(sql, (per_page, offset), fetchall=True)

    return jsonify({
        'success': True,
        'data': messages or [],
        'total': total,
        'page': page,
        'per_page': per_page
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

# app.py
import mimetypes
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, send_from_directory
from flask_cors import CORS
import os

from login import login_required, LoginHandler

mimetypes.add_type('application/wasm', '.wasm')
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('text/javascript', '.mjs')


SECRET_KEY = "your-secret-key-change-this"

# 初始化Flask应用
app = Flask(__name__, static_folder='static')

app.config['SECRET_KEY'] = SECRET_KEY
CORS(app)

# 定义静态资源目录路径（确保与项目目录结构一致）
ROOT_DIR = os.path.dirname(__file__)
STATIC_DIR = os.path.join(ROOT_DIR, 'static')
MODELS_DIR = os.path.join(STATIC_DIR, 'models')


@app.route('/')
def index():
    """首页"""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'GET':
        return send_from_directory(STATIC_DIR, 'login.html')
    
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    # 简化登录验证（演示用）
    if username and password:
        session['username'] = username
        session['logged_in'] = True
        return jsonify({
            'success': True,
            'username': username,
            'message': '登录成功'
        })
    else:
        return jsonify({
            'success': False,
            'message': '用户名和密码不能为空'
        }), 401


# 托管根路径：访问http://localhost:5000 直接返回前端首页index.html
@app.route('/viewer')
@login_required
def viewer():
    return send_from_directory(STATIC_DIR, 'index.html')

# 托管模型文件：确保浏览器能正常访问PLY文件
@app.route('/models/<filename>')
def serve_model(filename):
    return send_from_directory(MODELS_DIR, filename)


# 添加模型列表路由
@app.route('/models/')
def list_models():
    try:
        model_files = [f for f in os.listdir(MODELS_DIR) if f.lower().endswith(('.ply', '.ply.gz', '.splat'))]
        # 返回 HTML 格式的列表，与前端解析方式匹配
        html_content = '<!DOCTYPE html><html><body>'
        for filename in model_files:
            html_content += f'<a href="/models/{filename}">{filename}</a><br>'
        html_content += '</body></html>'
        return html_content
    except FileNotFoundError:
        return '<!DOCTYPE html><html><body></body></html>'
# 通用静态资源托管（兜底，确保CSS/JS等资源可访问）
@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(STATIC_DIR, filename)

# 启动服务器
if __name__ == '__main__':
    print("=" * 50)
    print("Flask PLY 3D可视化服务器已启动！")
    print(f"访问地址：http://localhost:8000")
    print(f"请确保PLY模型文件已放置在：{MODELS_DIR}")
    print("操作说明：鼠标左键旋转 | 滚轮缩放 | 右键平移")
    print("=" * 50)
    # 启动Flask服务，debug=True便于开发调试（生产环境可改为False）
    app.run(host='0.0.0.0', port=8000, debug=True)
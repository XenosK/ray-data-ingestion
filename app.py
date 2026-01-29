import os
import secrets
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from ray.job_submission import JobSubmissionClient

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # 用于 session 加密

# 配置
UPLOAD_FOLDER = './rayjob'
ALLOWED_EXTENSIONS = {'py', 'txt', 'sh'}
RAY_CLUSTER_URL = os.getenv('RAY_CLUSTER_URL', 'http://127.0.0.1:8265')

# 简单的用户配置（实际应用中应该使用数据库）
USERS = {
    'admin': 'admin123',  # 用户名: 密码
    'user': 'user123'
}

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """首页，重定向到登录或主页面"""
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in USERS and USERS[username] == password:
            session['username'] = username
            flash('登录成功！', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('用户名或密码错误！', 'error')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """登出"""
    session.pop('username', None)
    flash('已成功登出！', 'success')
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    """主页面 - 显示上传和提交功能"""
    if 'username' not in session:
        flash('请先登录！', 'error')
        return redirect(url_for('login'))
    
    # 列出 rayjob 目录中的文件
    files = []
    if os.path.exists(UPLOAD_FOLDER):
        files = [f for f in os.listdir(UPLOAD_FOLDER) 
                if os.path.isfile(os.path.join(UPLOAD_FOLDER, f))]
    
    return render_template('dashboard.html', username=session['username'], files=files)


@app.route('/upload', methods=['POST'])
def upload_file():
    """上传脚本文件"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录！'}), 401
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有选择文件！'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'success': False, 'message': '文件名为空！'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        return jsonify({'success': True, 'message': f'文件 {filename} 上传成功！', 'filename': filename})
    else:
        return jsonify({'success': False, 'message': '不支持的文件类型！只支持 .py, .txt, .sh 文件'}), 400


@app.route('/submit', methods=['POST'])
def submit_job():
    """提交 Ray Job"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录！'}), 401
    
    data = request.get_json()
    script_name = data.get('script_name', 'script.py')
    entrypoint = data.get('entrypoint', f'python {script_name}')
    
    # 检查文件是否存在
    script_path = os.path.join(UPLOAD_FOLDER, script_name)
    if not os.path.exists(script_path):
        return jsonify({'success': False, 'message': f'文件 {script_name} 不存在！'}), 404
    
    try:
        # 创建 Ray Job Submission Client
        client = JobSubmissionClient(RAY_CLUSTER_URL)
        
        # 提交作业
        job_id = client.submit_job(
            entrypoint=entrypoint,
            runtime_env={"working_dir": "./rayjob"}
        )
        
        return jsonify({
            'success': True,
            'message': f'作业提交成功！',
            'job_id': job_id,
            'script_name': script_name,
            'entrypoint': entrypoint
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'提交失败：{str(e)}'}), 500


@app.route('/jobs', methods=['GET'])
def list_jobs():
    """列出所有作业状态"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录！'}), 401
    
    try:
        client = JobSubmissionClient(RAY_CLUSTER_URL)
        jobs = client.list_jobs()
        
        jobs_info = []
        for job_id in jobs:
            job_status = client.get_job_status(job_id)
            jobs_info.append({
                'job_id': job_id,
                'status': job_status.status,
                'message': job_status.message
            })
        
        return jsonify({'success': True, 'jobs': jobs_info})
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取作业列表失败：{str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


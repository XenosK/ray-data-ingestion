# Ray Job 管理平台

基于 Flask 和 Jinja2 的 Ray Job 提交和管理 Web 应用。

## 功能特性

- 🔐 用户登录认证
- 📤 上传脚本文件到 rayjob 目录
- 🚀 提交 Ray Job 作业
- 📋 查看已上传的文件列表

## 安装依赖

使用 uv 安装依赖：

```bash
uv sync
```

## 配置

### 环境变量

- `RAY_CLUSTER_URL`: Ray 集群地址（默认: `http://127.0.0.1:8265`）

### 默认用户账号

- 用户名: `admin` / 密码: `admin123`
- 用户名: `user` / 密码: `user123`

可以在 `app.py` 中的 `USERS` 字典修改用户凭据。

## 运行应用

```bash
python app.py
```

应用将在 `http://0.0.0.0:5000` 启动。

## 使用说明

1. 访问 `http://localhost:5000`，使用默认账号登录
2. 在"上传脚本文件"部分选择并上传 Python 脚本文件
3. 在"提交作业"部分选择已上传的脚本文件
4. 可以自定义执行命令（默认为 `python <文件名>`）
5. 点击"提交作业"按钮提交到 Ray 集群

## 项目结构

```
python313/
├── app.py                 # Flask 应用主文件
├── submit_script.py       # 原始提交脚本示例
├── rayjob/               # 脚本文件存储目录
│   └── script.py
├── templates/            # Jinja2 模板目录
│   ├── base.html        # 基础模板
│   ├── login.html       # 登录页面
│   └── dashboard.html   # 主控制台页面
└── pyproject.toml       # 项目依赖配置
```

## API 端点

- `GET /` - 首页（重定向到登录或控制台）
- `GET /login` - 登录页面
- `POST /login` - 处理登录请求
- `GET /logout` - 登出
- `GET /dashboard` - 主控制台页面
- `POST /upload` - 上传文件接口
- `POST /submit` - 提交作业接口
- `GET /jobs` - 获取作业列表接口


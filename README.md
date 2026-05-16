# 校园点餐系统后端

基于 FastAPI 的后端服务，提供 RESTful API 和管理后台。

## 环境要求

- Python >= 3.12
- Poetry（依赖管理工具）
- MySQL 数据库

## 安装依赖

### 使用 Poetry（推荐）

```bash
# 安装 Poetry（如果还没有安装）
pip install poetry

# 安装项目依赖
poetry install
```

### 使用 pip

```bash
pip install -r requirements.txt
```

## 配置环境变量

创建 `.env` 文件，配置数据库连接：

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/database_name
DEBUG=True
JWT_SECRET=your-secret-key-here
```

## 启动服务

### Windows

```bash
# 方式1：使用启动脚本
start.bat

# 方式2：直接使用 uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Linux/Mac

```bash
# 方式1：使用启动脚本
chmod +x start.sh
./start.sh

# 方式2：直接使用 uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 使用 Poetry

```bash
poetry run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 访问地址

- API 文档（Swagger）：http://localhost:8000/docs
- API 文档（ReDoc）：http://localhost:8000/redoc
- 管理后台登录：http://localhost:8000/admin/login.html
- 健康检查：http://localhost:8000/health

## 默认账号

- 管理员用户名：`admin`
- 管理员密码：`123456`

## 项目结构

```
study_andr_backend/
├── api/              # API 路由
│   └── v1/
│       └── endpoints/  # API 端点
├── core/             # 核心配置
│   ├── config.py     # 配置管理
│   ├── database.py   # 数据库连接
│   └── security.py   # 安全相关（JWT、密码加密）
├── crud/             # 数据库操作
├── models/           # 数据库模型
├── schemas/          # Pydantic 模型
├── templates/        # HTML 模板（管理后台）
├── main.py           # 应用入口
└── pyproject.toml    # 项目配置
```

## API 接口

### 认证接口
- `POST /api/v1/auth/user/register` - 用户注册
- `POST /api/v1/auth/user/login` - 用户登录
- `POST /api/v1/auth/merchant/register` - 商家注册
- `POST /api/v1/auth/merchant/login` - 商家登录

### 商品接口
- `GET /api/v1/commodity/list` - 商品列表
- `GET /api/v1/commodity/detail/{id}` - 商品详情
- `GET /api/v1/commodity/search` - 搜索商品

### 购物车接口
- `GET /api/v1/cart/list` - 购物车列表
- `POST /api/v1/cart/add` - 添加商品
- `POST /api/v1/cart/update/{id}` - 更新数量
- `DELETE /api/v1/cart/delete/{id}` - 删除商品

### 订单接口
- `POST /api/v1/order/create` - 创建订单
- `POST /api/v1/order/pay` - 支付订单
- `GET /api/v1/order/list` - 订单列表
- `GET /api/v1/order/detail/{id}` - 订单详情

### 管理后台接口
- `GET /api/v1/admin/merchant/list` - 商家列表
- `POST /api/v1/admin/merchant/approve/{id}` - 审核通过
- `POST /api/v1/admin/merchant/reject/{id}` - 拒绝/锁定
- `GET /api/v1/admin/user/list` - 用户列表
- `GET /api/v1/admin/order/list` - 订单列表
- `GET /api/v1/admin/stats` - 统计数据

更多接口请查看 Swagger 文档：http://localhost:8000/docs

## 开发说明

### 数据库初始化

应用启动时会自动创建数据库表结构。

### 代码热重载

使用 `--reload` 参数启动时，代码修改会自动重载。

### 生产环境部署

生产环境建议使用以下命令：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

或使用 Gunicorn：

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 常见问题

### 1. 数据库连接失败

检查 `.env` 文件中的 `DATABASE_URL` 配置是否正确。

### 2. 端口被占用

修改启动命令中的 `--port` 参数，使用其他端口。

### 3. 依赖安装失败

确保 Python 版本 >= 3.12，并使用 Poetry 或 pip 安装依赖。

## 许可证

MIT License


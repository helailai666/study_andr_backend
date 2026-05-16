# 管理后台使用说明

## Layui CDN

管理后台使用 Layui 框架，已配置为使用在线 CDN，无需下载安装。

使用的 CDN 地址：
- CSS: https://unpkg.com/layui@2.8.18/dist/css/layui.css
- JS: https://unpkg.com/layui@2.8.18/dist/layui.js

## 访问管理后台

1. 启动服务后，访问：`http://localhost:8000/admin/login.html`
2. 使用默认管理员账号登录：
   - 用户名：admin
   - 密码：123456

## 功能模块

### 1. 数据看板 (`/admin/dashboard.html`)
- 总商家数、总用户数、总订单数、总营业额
- 今日订单、今日营业额
- 待审核商家数量

### 2. 商家管理 (`/admin/merchant.html`)
- 查看商家列表
- 审核商家（通过/拒绝）
- 锁定/解锁商家
- 按状态筛选

### 3. 用户管理 (`/admin/user.html`)
- 查看用户列表
- 查看用户状态

### 4. 订单管理 (`/admin/order.html`)
- 查看所有订单
- 查看订单状态
- 按订单号搜索

### 5. 商品管理 (`/admin/commodity.html`)
- 查看所有商品
- 按商家ID筛选

## API 接口

管理后台使用的 API 接口：

- `GET /api/v1/admin/merchant/list` - 获取商家列表
- `POST /api/v1/admin/merchant/approve/{id}` - 审核通过商家
- `POST /api/v1/admin/merchant/reject/{id}` - 拒绝/锁定商家
- `GET /api/v1/admin/user/list` - 获取用户列表
- `GET /api/v1/admin/order/list` - 获取订单列表
- `GET /api/v1/admin/stats` - 获取统计数据

## 注意事项

1. 管理后台需要登录认证，token 存储在 localStorage 中
2. 如果 token 过期或无效，会自动跳转到登录页
3. 所有 API 请求需要在 header 中携带 token：`Authorization: Bearer {token}`


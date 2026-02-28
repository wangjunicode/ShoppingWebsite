# 购物网站需求文档

## 1. 项目概述

### 1.1 项目目标

构建一个功能完整的通用电商购物网站，提供商品浏览、购物车管理、订单处理等核心电商功能，支持消费者购物和管理员后台管理。

### 1.2 用户角色

| 角色 | 说明 |
|------|------|
| 消费者 | 浏览商品、加入购物车、下单支付、查看订单 |
| 管理员 | 管理商品、分类、订单，查看统计数据 |

### 1.3 技术选型

| 层级 | 技术方案 | 说明 |
|------|----------|------|
| 前端 | Vue 3 + Vite + Pinia | 现代响应式框架，符合项目规范 |
| UI 组件 | Element Plus | 成熟的 Vue 3 UI 库 |
| 后端 | Python FastAPI | 轻量高性能，适合中小型项目 |
| 数据库 | SQLite | 轻量级，无需额外部署 |
| 网关 | Nginx | 统一入口，端口 8081 |

---

## 2. 功能模块设计

### 2.1 用户认证模块

#### 2.1.1 用户注册

- 注册字段：用户名、邮箱、密码、确认密码
- 密码要求：最少 8 位，包含字母和数字
- 邮箱唯一性校验
- 注册成功后自动登录

#### 2.1.2 用户登录

- 支持用户名或邮箱登录
- JWT Token 认证机制
- Token 有效期 7 天，支持自动续期
- 登录失败次数限制（5 次锁定 15 分钟）

#### 2.1.3 用户信息管理

- 查看/修改个人资料（昵称、头像、收货地址）
- 修改密码
- 收货地址管理（增删改查，设置默认地址）

### 2.2 商品分类模块

#### 2.2.1 分类结构

- 支持两级分类（一级分类 → 二级分类）
- 分类字段：名称、图标、排序权重、启用状态
- 首页展示热门分类

#### 2.2.2 分类浏览

- 左侧分类导航栏
- 点击分类显示该分类下所有商品
- 支持分类筛选和排序

### 2.3 商品模块

#### 2.3.1 商品列表

- 分页展示（每页 20 条）
- 支持多种排序：价格升/降序、销量、上架时间
- 支持关键词搜索
- 支持按分类、价格区间筛选
- 商品卡片展示：主图、名称、价格、销量

#### 2.3.2 商品详情

- 商品轮播图（最多 5 张）
- 商品信息：名称、价格、原价、库存、销量、描述
- 商品规格选择（如颜色、尺寸）
- 数量选择器
- 加入购物车 / 立即购买按钮
- 商品详情富文本展示

### 2.4 购物车模块

#### 2.4.1 购物车功能

- 添加商品到购物车（合并同规格商品）
- 修改商品数量（库存校验）
- 删除单个/批量商品
- 全选/取消全选
- 实时计算选中商品总价
- 购物车商品数量角标

#### 2.4.2 数据持久化

- 登录用户：数据存储在服务端
- 未登录用户：数据存储在 localStorage
- 登录时合并本地购物车到服务端

### 2.5 订单模块

#### 2.5.1 订单创建

- 从购物车结算或商品详情页直接购买
- 选择/新增收货地址
- 订单确认页展示商品清单、运费、总价
- 提交订单生成订单号

#### 2.5.2 订单状态流转

```
待支付 → 待发货 → 待收货 → 已完成
   ↓         ↓         ↓
 已取消    已取消    已取消
```

| 状态 | 说明 | 可执行操作 |
|------|------|------------|
| 待支付 | 订单已创建，等待支付 | 支付、取消 |
| 待发货 | 已支付，等待商家发货 | 取消（需退款） |
| 待收货 | 已发货，等待买家确认 | 确认收货 |
| 已完成 | 交易完成 | 查看详情 |
| 已取消 | 订单已取消 | 查看详情 |

#### 2.5.3 订单查询

- 订单列表（分页、按状态筛选）
- 订单详情（商品信息、收货信息、支付信息、物流信息）

### 2.6 支付模块（模拟）

#### 2.6.1 模拟支付流程

1. 用户点击"去支付"
2. 跳转模拟支付页面，展示订单金额
3. 用户点击"确认支付"
4. 模拟支付处理（延迟 1-2 秒）
5. 返回支付结果，更新订单状态

#### 2.6.2 支付状态

- 支付成功：订单状态变更为"待发货"
- 支付失败：提示失败原因，可重新支付
- 支付超时：订单 30 分钟未支付自动取消

### 2.7 后台管理模块

#### 2.7.1 仪表盘

- 今日订单数/销售额
- 本周/本月销售趋势图
- 待处理订单提醒
- 库存预警（库存 < 10）

#### 2.7.2 商品管理

| 功能 | 说明 |
|------|------|
| 商品列表 | 分页展示，支持搜索、筛选 |
| 新增商品 | 填写商品信息、上传图片、设置规格 |
| 编辑商品 | 修改商品信息 |
| 上架/下架 | 控制商品可见性 |
| 删除商品 | 软删除，保留历史订单关联 |

#### 2.7.3 分类管理

- 一级/二级分类的增删改查
- 分类排序调整
- 分类启用/禁用

#### 2.7.4 订单管理

| 功能 | 说明 |
|------|------|
| 订单列表 | 按状态/时间/关键词筛选 |
| 订单详情 | 查看完整订单信息 |
| 发货操作 | 填写物流单号，状态变更为待收货 |
| 取消订单 | 管理员取消并标记退款 |

#### 2.7.5 用户管理

- 用户列表查看
- 禁用/启用用户账号

---

## 3. 系统架构

### 3.1 整体架构图

```mermaid
graph TB
    subgraph Client
        A[浏览器]
    end
    
    subgraph Nginx Gateway
        B[Nginx :8081]
    end
    
    subgraph Frontend
        C[Vue 3 App :3000]
    end
    
    subgraph Backend
        D[FastAPI :3080]
    end
    
    subgraph Storage
        E[SQLite]
        F[文件存储 data/uploads]
    end
    
    A -->|HTTP| B
    B -->|/| C
    B -->|/api| D
    D --> E
    D --> F
```

### 3.2 目录结构

```
workspace/
├── .vedas/
│   ├── setup.sh
│   ├── cleanup.sh
│   ├── start.sh
│   ├── stop.sh
│   ├── nginx.conf
│   └── config.yaml
├── frontend/
│   ├── src/
│   │   ├── api/              # API 请求封装
│   │   ├── assets/           # 静态资源
│   │   ├── components/       # 公共组件
│   │   ├── router/           # 路由配置
│   │   ├── stores/           # Pinia 状态管理
│   │   ├── views/            # 页面组件
│   │   │   ├── home/         # 首页
│   │   │   ├── product/      # 商品相关
│   │   │   ├── cart/         # 购物车
│   │   │   ├── order/        # 订单相关
│   │   │   ├── user/         # 用户中心
│   │   │   └── admin/        # 后台管理
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── Dockerfile
├── backend/
│   ├── src/
│   │   ├── api/              # API 路由
│   │   │   ├── auth.py       # 认证接口
│   │   │   ├── product.py    # 商品接口
│   │   │   ├── cart.py       # 购物车接口
│   │   │   ├── order.py      # 订单接口
│   │   │   └── admin.py      # 后台接口
│   │   ├── models/           # 数据模型
│   │   ├── schemas/          # Pydantic 模型
│   │   ├── services/         # 业务逻辑
│   │   ├── utils/            # 工具函数
│   │   ├── database.py       # 数据库连接
│   │   └── main.py           # 应用入口
│   ├── requirements.txt
│   └── Dockerfile
├── data/
│   ├── db/                   # SQLite 数据库文件
│   └── uploads/              # 上传文件
├── logs/
├── plans/
│   └── shopping-website.md
└── .gitignore
```

---

## 4. 数据库设计

### 4.1 ER 图

```mermaid
erDiagram
    User ||--o{ Address : has
    User ||--o{ Cart : has
    User ||--o{ Order : places
    
    Category ||--o{ Category : parent
    Category ||--o{ Product : contains
    
    Product ||--o{ ProductImage : has
    Product ||--o{ ProductSpec : has
    Product ||--o{ CartItem : in
    Product ||--o{ OrderItem : in
    
    Cart ||--o{ CartItem : contains
    Order ||--o{ OrderItem : contains
    Order ||--o| Address : ships_to
    
    User {
        int id PK
        string username
        string email
        string password_hash
        string nickname
        string avatar
        string role
        boolean is_active
        datetime created_at
    }
    
    Address {
        int id PK
        int user_id FK
        string name
        string phone
        string province
        string city
        string district
        string detail
        boolean is_default
    }
    
    Category {
        int id PK
        int parent_id FK
        string name
        string icon
        int sort_order
        boolean is_active
    }
    
    Product {
        int id PK
        int category_id FK
        string name
        decimal price
        decimal original_price
        int stock
        int sales
        string description
        string detail_html
        boolean is_on_sale
        datetime created_at
    }
    
    ProductImage {
        int id PK
        int product_id FK
        string url
        int sort_order
    }
    
    ProductSpec {
        int id PK
        int product_id FK
        string name
        string value
        decimal price_adjustment
        int stock
    }
    
    Cart {
        int id PK
        int user_id FK
        datetime updated_at
    }
    
    CartItem {
        int id PK
        int cart_id FK
        int product_id FK
        int spec_id FK
        int quantity
    }
    
    Order {
        int id PK
        string order_no
        int user_id FK
        int address_id FK
        decimal total_amount
        decimal freight
        string status
        string payment_no
        datetime paid_at
        string shipping_no
        datetime shipped_at
        datetime completed_at
        datetime created_at
    }
    
    OrderItem {
        int id PK
        int order_id FK
        int product_id FK
        int spec_id FK
        string product_name
        string spec_name
        decimal price
        int quantity
        string product_image
    }
```

### 4.2 数据表详细设计

#### users 用户表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 主键 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| nickname | VARCHAR(50) | | 昵称 |
| avatar | VARCHAR(255) | | 头像 URL |
| role | VARCHAR(20) | DEFAULT 'user' | 角色：user/admin |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

#### categories 分类表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 主键 |
| parent_id | INTEGER | FK, NULL | 父分类 ID |
| name | VARCHAR(50) | NOT NULL | 分类名称 |
| icon | VARCHAR(255) | | 图标 URL |
| sort_order | INTEGER | DEFAULT 0 | 排序权重 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用 |

#### products 商品表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 主键 |
| category_id | INTEGER | FK, NOT NULL | 分类 ID |
| name | VARCHAR(200) | NOT NULL | 商品名称 |
| price | DECIMAL(10,2) | NOT NULL | 售价 |
| original_price | DECIMAL(10,2) | | 原价 |
| stock | INTEGER | DEFAULT 0 | 库存 |
| sales | INTEGER | DEFAULT 0 | 销量 |
| description | VARCHAR(500) | | 简介 |
| detail_html | TEXT | | 详情 HTML |
| is_on_sale | BOOLEAN | DEFAULT TRUE | 是否上架 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

#### orders 订单表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 主键 |
| order_no | VARCHAR(32) | UNIQUE, NOT NULL | 订单编号 |
| user_id | INTEGER | FK, NOT NULL | 用户 ID |
| address_snapshot | TEXT | NOT NULL | 收货地址快照 JSON |
| total_amount | DECIMAL(10,2) | NOT NULL | 订单总额 |
| freight | DECIMAL(10,2) | DEFAULT 0 | 运费 |
| status | VARCHAR(20) | NOT NULL | 订单状态 |
| payment_no | VARCHAR(64) | | 支付流水号 |
| paid_at | DATETIME | | 支付时间 |
| shipping_no | VARCHAR(64) | | 物流单号 |
| shipped_at | DATETIME | | 发货时间 |
| completed_at | DATETIME | | 完成时间 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

---

## 5. API 接口设计

### 5.1 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/auth/register | 用户注册 | 否 |
| POST | /api/auth/login | 用户登录 | 否 |
| GET | /api/auth/profile | 获取当前用户信息 | 是 |
| PUT | /api/auth/profile | 更新用户信息 | 是 |
| PUT | /api/auth/password | 修改密码 | 是 |

### 5.2 商品接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/categories | 获取分类列表 | 否 |
| GET | /api/products | 获取商品列表 | 否 |
| GET | /api/products/{id} | 获取商品详情 | 否 |
| GET | /api/products/search | 搜索商品 | 否 |

### 5.3 购物车接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/cart | 获取购物车 | 是 |
| POST | /api/cart/items | 添加商品到购物车 | 是 |
| PUT | /api/cart/items/{id} | 更新购物车商品数量 | 是 |
| DELETE | /api/cart/items/{id} | 删除购物车商品 | 是 |
| POST | /api/cart/merge | 合并本地购物车 | 是 |

### 5.4 订单接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/orders | 创建订单 | 是 |
| GET | /api/orders | 获取订单列表 | 是 |
| GET | /api/orders/{id} | 获取订单详情 | 是 |
| POST | /api/orders/{id}/pay | 模拟支付 | 是 |
| POST | /api/orders/{id}/cancel | 取消订单 | 是 |
| POST | /api/orders/{id}/confirm | 确认收货 | 是 |

### 5.5 地址接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/addresses | 获取地址列表 | 是 |
| POST | /api/addresses | 新增地址 | 是 |
| PUT | /api/addresses/{id} | 更新地址 | 是 |
| DELETE | /api/addresses/{id} | 删除地址 | 是 |
| PUT | /api/addresses/{id}/default | 设为默认地址 | 是 |

### 5.6 后台管理接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/admin/dashboard | 仪表盘数据 | 管理员 |
| GET | /api/admin/products | 商品列表（含下架） | 管理员 |
| POST | /api/admin/products | 新增商品 | 管理员 |
| PUT | /api/admin/products/{id} | 更新商品 | 管理员 |
| DELETE | /api/admin/products/{id} | 删除商品 | 管理员 |
| PUT | /api/admin/products/{id}/status | 上架/下架 | 管理员 |
| GET | /api/admin/categories | 分类列表 | 管理员 |
| POST | /api/admin/categories | 新增分类 | 管理员 |
| PUT | /api/admin/categories/{id} | 更新分类 | 管理员 |
| DELETE | /api/admin/categories/{id} | 删除分类 | 管理员 |
| GET | /api/admin/orders | 订单列表 | 管理员 |
| PUT | /api/admin/orders/{id}/ship | 发货 | 管理员 |
| GET | /api/admin/users | 用户列表 | 管理员 |
| PUT | /api/admin/users/{id}/status | 禁用/启用用户 | 管理员 |
| POST | /api/admin/upload | 上传图片 | 管理员 |

---

## 6. 页面设计

### 6.1 前台页面

| 页面 | 路由 | 说明 |
|------|------|------|
| 首页 | / | 轮播图、热门分类、推荐商品 |
| 商品列表 | /products | 分类筛选、搜索、排序 |
| 商品详情 | /products/:id | 商品信息、规格选择、加购/购买 |
| 购物车 | /cart | 购物车商品列表、结算 |
| 订单确认 | /checkout | 选择地址、确认订单信息 |
| 支付页面 | /pay/:orderId | 模拟支付界面 |
| 支付结果 | /pay/result | 支付成功/失败提示 |
| 用户中心 | /user | 个人信息、订单、地址管理 |
| 我的订单 | /user/orders | 订单列表、筛选 |
| 订单详情 | /user/orders/:id | 订单完整信息 |
| 地址管理 | /user/addresses | 地址增删改 |
| 登录 | /login | 登录表单 |
| 注册 | /register | 注册表单 |

### 6.2 后台页面

| 页面 | 路由 | 说明 |
|------|------|------|
| 仪表盘 | /admin | 数据概览 |
| 商品管理 | /admin/products | 商品列表、搜索、筛选 |
| 商品编辑 | /admin/products/edit/:id | 商品表单 |
| 分类管理 | /admin/categories | 分类树形列表 |
| 订单管理 | /admin/orders | 订单列表、发货操作 |
| 用户管理 | /admin/users | 用户列表、状态管理 |

---

## 7. 安全设计

### 7.1 认证与授权

- JWT Token 认证，Token 存储在 localStorage
- 请求头携带 `Authorization: Bearer <token>`
- 后台接口校验用户角色为 admin
- Token 过期返回 401，前端跳转登录页

### 7.2 数据安全

- 密码使用 bcrypt 哈希存储
- SQL 使用 ORM 参数化查询，防止注入
- 用户输入进行 XSS 过滤
- 文件上传校验类型和大小

### 7.3 接口安全

- 敏感操作（删除、支付）需二次确认
- 订单金额后端计算，不信任前端传值
- 库存扣减使用数据库事务，防止超卖
- 接口限流（登录接口 5 次/分钟）

---

## 8. 配置文件

### 8.1 .vedas/config.yaml

```yaml
app:
  name: "Shopping Website"
  debug: false

server:
  frontend_port: 3000
  backend_port: 3080
  nginx_port: 8081

database:
  path: "data/db/shop.db"

jwt:
  expire_days: 7

upload:
  max_size_mb: 5
  allowed_types:
    - image/jpeg
    - image/png
    - image/gif
    - image/webp

order:
  payment_timeout_minutes: 30
  auto_confirm_days: 7
```

---

## 9. 资源需求

### 9.1 初始化数据

项目启动后需要预置以下数据：

- 默认管理员账号（admin/admin123）
- 示例商品分类（电子产品、服装、食品等）
- 示例商品数据（用于演示）

### 9.2 图形资源

| 资源名称 | 规格 | 用途 | 优先级 |
|----------|------|------|--------|
| 网站 Logo | 200x50 PNG | 导航栏展示 | 高 |
| 默认商品图 | 400x400 PNG | 商品无图时显示 | 高 |
| 首页轮播图 | 1200x400 JPG | 首页展示 | 中 |
| 分类图标 | 64x64 PNG | 分类展示 | 低 |

### 9.3 资源获取建议

- **商品图片**：使用 placeholder 服务（如 picsum.photos）或 AI 生成
- **图标**：使用 Element Plus 内置图标或 iconify
- **Logo**：使用文字 Logo 或简单 SVG

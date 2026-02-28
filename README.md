Shopping Website - 购物网站
一个功能完整的电商购物网站，基于 Vue 3 + FastAPI 构建。

技术栈
前端
Vue 3 + Composition API
Vite 构建工具
Pinia 状态管理
Element Plus UI 组件库
Vue Router 路由
后端
Python FastAPI
SQLAlchemy ORM
SQLite 数据库
JWT 身份认证
bcrypt 密码加密
功能模块
✅ 用户认证（注册/登录）
✅ 商品分类浏览
✅ 商品详情展示
✅ 购物车管理
✅ 订单生成与支付
✅ 地址管理
✅ 后台管理系统
项目结构
├── backend/                # 后端代码
│   ├── src/
│   │   ├── api/           # API 路由
│   │   ├── models/        # 数据库模型
│   │   ├── schemas/       # Pydantic 模式
│   │   ├── utils/         # 工具函数
│   │   ├── config.py      # 配置
│   │   ├── database.py    # 数据库连接
│   │   └── main.py        # 入口
│   └── requirements.txt
│
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API 请求
│   │   ├── views/         # 页面组件
│   │   ├── layouts/       # 布局组件
│   │   ├── stores/        # 状态管理
│   │   └── router/        # 路由配置
│   └── package.json
│
└── plans/                  # 项目文档
快速开始
后端启动
cd backend
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
前端启动
cd frontend
npm install
npm run dev
默认管理员账号
用户名: admin
密码: admin123
License
MIT

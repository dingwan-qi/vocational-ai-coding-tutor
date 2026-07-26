# 学生端与公共前端模块（成员四）

## 技术栈

- React 18 + TypeScript + Vite 5
- Tailwind CSS 3（杂志/编辑风格：深海军蓝 #1A1A2E + 暖金色 #D4A853）
- React Router v6 (HashRouter)
- Zustand 状态管理
- Axios HTTP 客户端
- Monaco Editor (@monaco-editor/react) — 在线代码编辑器
- Recharts — 数据可视化图表
- CloudBase — 后端服务（认证 + 云函数 + 静态托管）

## 模块结构

```
frontend/
├── src/
│   ├── components/
│   │   ├── common/        # 16个公共UI组件
│   │   ├── layout/        # 6个布局组件
│   │   └── student/       # 10个学生业务组件
│   ├── pages/             # 13个页面
│   │   ├── Login/         # 登录
│   │   ├── Register/      # 注册
│   │   ├── Dashboard/     # 学生仪表板
│   │   ├── Courses/       # 课程列表/详情
│   │   ├── Tasks/         # 任务列表/详情
│   │   ├── Editor/        # Monaco 代码编辑器
│   │   ├── SubmissionResult/ # 提交结果+AI诊断
│   │   ├── AIAssistant/   # AI助教对话
│   │   ├── Profile/       # 学习画像
│   │   ├── ErrorBook/     # 错题本
│   │   └── Resources/     # 资源中心
│   ├── services/          # API服务层（Axios封装+8个业务模块）
│   ├── stores/            # Zustand状态管理
│   ├── router/            # 路由配置+权限守卫
│   ├── types/             # TypeScript类型定义
│   ├── constants/         # 常量
│   ├── hooks/             # 自定义Hooks
│   └── utils/             # 工具函数
├── cloudfunctions/        # Mock云函数（14个）
├── cloudbaserc.json       # CloudBase配置
└── 配置文件 (vite/ts/tailwind/postcss)
```

## 本地运行

```bash
cd frontend
npm install
npm run dev
```

开发服务器：http://localhost:3000

## 构建部署

```bash
npm run build
# 产物在 dist/ 目录，部署到 CloudBase 静态托管
```

## API 规范

- 统一响应：`{ code, message, data, timestamp }`
- 字段命名：camelCase
- 前端仅调用成员三的业务后端，不直接访问测评/AI服务

## 任务类型

algorithm | database | frontend | backend | project

## 测评状态

PENDING | RUNNING | ACCEPTED | PARTIAL_ACCEPTED | WRONG_ANSWER | COMPILE_ERROR | RUNTIME_ERROR | TIME_LIMIT_EXCEEDED | MEMORY_LIMIT_EXCEEDED | SYSTEM_ERROR

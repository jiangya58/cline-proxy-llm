# vue3-big-event-admin

## 简介
Gitee 是 OSCHINA 推出的基于 Git 的代码托管平台（同时支持 SVN）。专为开发者提供稳定、高效、安全的云端软件开发协作平台。无论是个人、团队，或是企业，都能够用 Gitee 实现代码托管、项目管理、协作开发。企业项目请参考 [Gitee 企业项目页面](https://gitee.com/enterprises)。

## 软件架构
### 技术栈
- **前端框架**：Vue 3.5.29
- **状态管理**：Pinia 3.0.4
- **路由管理**：Vue Router 5.0.3
- **UI 组件库**：Element Plus 2.13.3
- **构建工具**：Vite 7.3.1
- **代码规范**：ESLint 10.0.2 + Oxlint 1.50.0
- **依赖管理**：npm 8.0.4

### 项目结构
```
src/
├── api/              # API 接口定义
├── assets/           # 静态资源（如 SCSS 样式）
├── components/       # 可复用组件
├── stores/           # Pinia 状态管理
├── views/            # 页面组件
│   ├── article/      # 文章管理相关页面
│   ├── layout/       # 布局容器
│   ├── user/         # 用户管理相关页面
│   └── login/        # 登录页面
├── router/           # 路由配置
├── main.js           # 应用入口
└── App.vue           # 根组件
```

### 路由配置
- **路由模式**：`createWebHistory`（地址栏不带 `#`）
- **登录拦截**：
  - 无 Token 时访问非登录页自动跳转至 `/login`
  - 登录页路由配置：`{ path: '/login', component: () => import('@/views/login/LoginPage.vue') }`
- **布局容器**：`LayoutContainer.vue` 作为多层路由的父级

## 安装教程
1. 克隆仓库：`git clone https://github.com/jiangya-66/vue3-big-event-admin.git`
2. 安装依赖：`npm install`
3. 启动开发服务：`npm run dev`

## 使用说明
1. 登录页面：`/login`
2. 文章管理：`/article/manage`（需登录）
3. 用户管理：`/user/avatar`、`/user/password`、`/user/profile`

## 参与贡献
1. Fork 本仓库
2. 新建 `Feat_xxx` 分支
3. 提交代码
4. 新建 Pull Request

## 特技
1. 多语言支持：通过 `Readme_XXX.md` 文件实现语言切换
2. Gitee 官方资源：
   - 博客：[blog.gitee.com](https://blog.gitee.com)
   - 优秀开源项目：[Gitee 探索](https://gitee.com/explore)
   - 最有价值开源项目：[GVP](https://gitee.com/gvp)
3. 封面人物：[Gitee 会员风采](https://gitee.com/gitee-stars/)

## 配置说明
- **Vite 配置**：`vite.config.js` 中通过 `import.meta.env.BASE_URL` 动态设置基础路径
- **代码规范**：`lint-staged` 配置对 `.{js,ts,vue}` 文件进行 ESLint 校验
- **环境变量**：通过 `import.meta.env` 获取 Vite 配置的 `BASE_URL`

## 文件完整性验证
- 已确认所有关键文件（`package.json`、`vite.config.js`、`src/main.js`、`src/router/index.js`）内容完整
- 路由配置已覆盖登录拦截逻辑和多层路由结构
- 技术栈依赖版本与 `package.json` 中声明一致
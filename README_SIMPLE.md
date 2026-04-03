# Cline-DeepSeek 代理服务（OpenAI Compatible 模式）

在 Cline 和 DeepSeek 模型之间充当透明代理，实现标准 OpenAI API 协议，记录所有请求和响应。

## 工作原理

```
Cline  →  本代理 (localhost:8000/v1)  →  DeepSeek API
           └─ 记录所有请求和响应到 proxy_logs.jsonl
```

代理完整实现 OpenAI Compatible 协议，包括流式响应和函数调用（tool_calls），Cline 只需将 API Base URL 指向本代理即可。

## 快速开始

### 1. 安装依赖

```bash
# 创建工程目录
uv init cline-proxy-llm
cd cline-proxy-llm

# 创建虚拟环境并激活
uv venv
.venv\Scripts\activate

#安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入 DeepSeek API 密钥：

```env
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 启动代理

```bash
python main_simple.py
```

服务启动后输出：
```
启动代理服务: http://0.0.0.0:8000
Cline 配置: Base URL = http://localhost:8000/v1
```

## 配置 Cline

在 VS Code 中打开 Cline 设置（侧边栏齿轮图标），按如下填写：

| 设置项 | 值 |
|---|---|
| API Provider | **OpenAI Compatible** |
| Base URL | `http://localhost:8000/v1` |
| API Key | 任意非空字符串（如 `proxy`） |
| Model | `deepseek-chat` 或 `deepseek-reasoner` |

> **注意**：API Key 填任意非空字符串即可，实际鉴权由代理使用 `.env` 中的 `DEEPSEEK_API_KEY` 完成。

填写完毕后点击 **"Verify"** 或 **"Save"**，Cline 会调用 `/v1/models` 验证连接。连接成功后即可正常使用。

## API 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/v1/models` | 返回可用模型列表 |
| POST | `/v1/chat/completions` | 对话补全，支持流式（stream=true）和函数调用（tools） |
| GET | `/health` | 服务健康检查 |
| GET | `/` | 服务信息 |

## 环境变量

复制 `.env.example` 为 `.env` 并按需修改：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `DEEPSEEK_API_KEY` | — | **必填**，DeepSeek API 密钥 |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | DeepSeek API 地址 |
| `DEEPSEEK_MODEL` | `deepseek-chat` | 默认模型（Cline 可覆盖） |
| `DEEPSEEK_MAX_TOKENS` | `8192` | 默认最大 token 数 |
| `DEEPSEEK_TEMPERATURE` | `0.7` | 默认温度（Cline 可覆盖） |
| `PORT` | `8000` | 代理监听端口 |
| `HOST` | `0.0.0.0` | 代理监听地址 |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `LOG_FILE` | `proxy_logs.jsonl` | 日志文件路径 |

## 日志格式

所有请求和响应以 JSONL 格式记录到 `proxy_logs.jsonl`：

**请求日志**（`type: "request"`）：
```json
{
  "timestamp": "2024-01-01T12:00:00.000000",
  "type": "request",
  "data": {
    "direction": "cline -> proxy -> deepseek",
    "model": "deepseek-chat",
    "messages_count": 3,
    "stream": true,
    "messages": [...]
  }
}
```

**响应日志**（`type: "response"`）：
```json
{
  "timestamp": "2024-01-01T12:00:01.500000",
  "type": "response",
  "data": {
    "direction": "deepseek -> proxy -> cline",
    "model": "deepseek-chat",
    "stream": true,
    "elapsed_s": 1.5,
    "usage": {"prompt_tokens": 100, "completion_tokens": 200, "total_tokens": 300},
    "content_preview": "..."
  }
}
```

## 支持的 DeepSeek 模型

| 模型 ID | 说明 |
|---|---|
| `deepseek-chat` | DeepSeek-V3，通用对话模型（128K 上下文），支持函数调用 |
| `deepseek-reasoner` | DeepSeek-R1，思考推理模型（128K 上下文） |

## 故障排除

**问题：Cline 提示 "API Key invalid" 或连接失败**
- 确认代理服务正在运行：访问 `http://localhost:8000/health`
- 确认 Cline 的 Base URL 末尾有 `/v1`（`http://localhost:8000/v1`）

**问题：端口被占用**
```bash
# 查看占用进程（Windows）
netstat -ano | findstr :8000
# 改用其他端口
PORT=8001 python main_simple.py
```

**问题：DeepSeek 返回 401**
- 检查 `.env` 中的 `DEEPSEEK_API_KEY` 是否正确

**问题：Cline 工具调用（函数调用）失败**
- 确认使用 `deepseek-chat` 模型（支持 tool_calls），`deepseek-reasoner` 不支持函数调用

## 许可证

MIT License

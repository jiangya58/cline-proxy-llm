"""
Cline-DeepSeek 代理服务 - OpenAI Compatible 模式
实现标准 OpenAI API 协议，作为 Cline 和 DeepSeek 之间的透明代理
"""

import json
import logging
import os
import time
import asyncio
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import uvicorn
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Cline-DeepSeek 代理服务",
    description="OpenAI Compatible 代理：在 Cline 和 DeepSeek 之间透明转发，记录所有请求和响应",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LOG_FILE = os.getenv("LOG_FILE", "proxy_logs.jsonl")


def get_deepseek_client() -> Optional[AsyncOpenAI]:
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    if not api_key or api_key == "your-deepseek-api-key-here":
        logger.warning("DEEPSEEK_API_KEY 未配置")
        return None
    return AsyncOpenAI(api_key=api_key, base_url=base_url)


deepseek_client = get_deepseek_client()


def log_to_file(data: Dict[str, Any], log_type: str = "info"):
    try:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": log_type,
            "data": data
        }
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.error(f"写日志失败: {e}")


# ──────────────────────────────────────────────
# OpenAI Compatible 端点
# ──────────────────────────────────────────────

@app.get("/v1/models")
async def list_models():
    """返回可用模型列表（Cline 会调用此接口验证连接）"""
    models = [
        {
            "id": "deepseek-chat",
            "object": "model",
            "created": 1677610602,
            "owned_by": "deepseek",
        },
        {
            "id": "deepseek-reasoner",
            "object": "model",
            "created": 1677610602,
            "owned_by": "deepseek",
        },
    ]
    return {"object": "list", "data": models}


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    """
    OpenAI Compatible /v1/chat/completions 端点
    - 支持流式（stream=true）和非流式请求
    - 透明转发给 DeepSeek，记录所有请求和响应
    """
    if not deepseek_client:
        raise HTTPException(status_code=500, detail="DEEPSEEK_API_KEY 未配置")

    body = await request.json()

    # 记录请求
    log_to_file({
        "direction": "cline -> proxy -> deepseek",
        "model": body.get("model"),
        "messages_count": len(body.get("messages", [])),
        "stream": body.get("stream", False),
        "messages": body.get("messages", []),
    }, "request")

    model = body.get("model", os.getenv("DEEPSEEK_MODEL", "deepseek-chat"))
    messages = body.get("messages", [])
    stream = body.get("stream", False)
    temperature = body.get("temperature", float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7")))
    max_tokens = body.get("max_tokens", int(os.getenv("DEEPSEEK_MAX_TOKENS", "8192")))

    # 可选参数直传
    extra_kwargs: Dict[str, Any] = {}
    for key in ("top_p", "frequency_penalty", "presence_penalty", "stop", "n",
                "tools", "tool_choice", "response_format", "seed", "logprobs"):
        if key in body:
            extra_kwargs[key] = body[key]

    start_time = time.time()

    if stream:
        return StreamingResponse(
            _stream_response(model, messages, temperature, max_tokens, extra_kwargs, start_time),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )
    else:
        return await _non_stream_response(model, messages, temperature, max_tokens, extra_kwargs, start_time)


async def _non_stream_response(model, messages, temperature, max_tokens, extra_kwargs, start_time):
    """非流式响应：转发给 DeepSeek 并返回"""
    try:
        response = await deepseek_client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
            **extra_kwargs,
        )
        elapsed = time.time() - start_time
        result = response.model_dump()

        log_to_file({
            "direction": "deepseek -> proxy -> cline",
            "model": model,
            "elapsed_s": round(elapsed, 3),
            "usage": result.get("usage"),
            "content": result.get("choices", [{}])[0].get("message", {}).get("content", "")[:500],
        }, "response")

        logger.info(f"[non-stream] model={model} elapsed={elapsed:.3f}s tokens={result.get('usage', {}).get('total_tokens')}")
        return JSONResponse(content=result)

    except Exception as e:
        logger.error(f"DeepSeek 调用失败: {e}")
        raise HTTPException(status_code=502, detail=str(e))


async def _stream_response(model, messages, temperature, max_tokens, extra_kwargs, start_time):
    """流式响应：将 DeepSeek SSE 块逐块转发给 Cline"""
    collected_content = []
    usage_info = None

    try:
        stream = await deepseek_client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **extra_kwargs,
        )

        async for chunk in stream:
            chunk_dict = chunk.model_dump()

            # 收集内容用于日志（包括 tool_calls）
            delta = chunk_dict.get("choices", [{}])[0].get("delta", {})
            if delta.get("content"):
                collected_content.append(delta["content"])
            elif delta.get("tool_calls"):
                collected_content.append("[tool_call]")

            # 捕获 usage（部分模型在最后一块返回）
            if chunk_dict.get("usage"):
                usage_info = chunk_dict["usage"]

            yield f"data: {json.dumps(chunk_dict, ensure_ascii=False)}\n\n"

            # 让事件循环有机会处理其他任务
            await asyncio.sleep(0)

        yield "data: [DONE]\n\n"

    except Exception as e:
        logger.error(f"DeepSeek 流式调用失败: {e}")
        error_chunk = {
            "error": {"message": str(e), "type": "proxy_error"}
        }
        yield f"data: {json.dumps(error_chunk)}\n\n"
        yield "data: [DONE]\n\n"
        return

    elapsed = time.time() - start_time
    log_to_file({
        "direction": "deepseek -> proxy -> cline",
        "model": model,
        "stream": True,
        "elapsed_s": round(elapsed, 3),
        "usage": usage_info,
        "content_preview": "".join(collected_content)[:500],
    }, "response")
    logger.info(f"[stream] model={model} elapsed={elapsed:.3f}s")


# ──────────────────────────────────────────────
# 辅助端点
# ──────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service": "Cline-DeepSeek OpenAI Compatible 代理",
        "version": "2.0.0",
        "deepseek_configured": deepseek_client is not None,
        "openai_compatible_endpoints": {
            "GET /v1/models": "模型列表",
            "POST /v1/chat/completions": "对话补全（支持流式）",
        },
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "deepseek": "connected" if deepseek_client else "not_configured",
    }


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"启动代理服务: http://{host}:{port}")
    logger.info(f"Cline 配置: Base URL = http://localhost:{port}/v1")
    uvicorn.run("main_simple:app", host=host, port=port, reload=True, log_level="info")

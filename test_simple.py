#!/usr/bin/env python3
"""
测试简化版Cline-DeepSeek代理服务
"""

import asyncio
import json
import os
import sys
import httpx
from datetime import datetime
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

BASE_URL = "http://localhost:8000"

async def test_health():
    """测试健康检查端点"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/health")
            print(f"健康检查: 状态码 {response.status_code}")
            data = response.json()
            print(f"服务状态: {data.get('status')}")
            print(f"DeepSeek状态: {data.get('deepseek')}")
            return response.status_code == 200
        except Exception as e:
            print(f"健康检查失败: {e}")
            return False

async def test_root():
    """测试根端点"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/")
            print(f"\n根端点: 状态码 {response.status_code}")
            data = response.json()
            print(f"服务: {data.get('service')}")
            print(f"版本: {data.get('version')}")
            print(f"DeepSeek状态: {data.get('deepseek_status')}")
            return True
        except Exception as e:
            print(f"根端点测试失败: {e}")
            return False

async def test_from_cline():
    """测试从Cline接收指令"""
    async with httpx.AsyncClient() as client:
        try:
            request_data = {
                "instruction": "请用中文回答：Python中的列表推导式是什么？请简要解释。",
                "metadata": {
                    "source": "test-script",
                    "language": "python",
                    "priority": "medium",
                    "test": True
                }
            }
            
            print(f"\n发送Cline指令到DeepSeek模型...")
            print(f"指令: {request_data['instruction'][:50]}...")
            
            response = await client.post(
                f"{BASE_URL}/proxy/from-cline",
                json=request_data,
                timeout=60.0  # 增加超时时间，因为需要调用外部API
            )
            
            print(f"状态码: {response.status_code}")
            result = response.json()
            
            if response.status_code == 200:
                print(f"状态: {result.get('status')}")
                print(f"消息: {result.get('message')}")
                
                if result.get('data'):
                    model_response = result['data'].get('model_response', {})
                    response_text = model_response.get('response', '')
                    metadata = model_response.get('metadata', {})
                    
                    if response_text:
                        print(f"DeepSeek响应: {response_text[:100]}...")
                    
                    if metadata:
                        print(f"处理时间: {metadata.get('processing_time')}s")
                        print(f"使用令牌: {metadata.get('tokens_used')}")
                        print(f"模型: {metadata.get('model')}")
                
                return True
            else:
                print(f"错误: {result}")
                # 检查是否是API密钥问题
                if "DeepSeek客户端未初始化" in str(result):
                    print("\n提示: DeepSeek API密钥未配置")
                    print("请设置DEEPSEEK_API_KEY环境变量或编辑.env文件")
                return False
                
        except httpx.TimeoutException:
            print("请求超时，可能是DeepSeek API响应较慢或网络问题")
            return False
        except Exception as e:
            print(f"从Cline测试失败: {e}")
            return False

async def test_to_cline():
    """测试发送模型响应到Cline"""
    async with httpx.AsyncClient() as client:
        try:
            response_data = {
                "response": "代码分析完成。发现以下潜在性能问题：1. 循环中的字符串拼接，2. 未使用生成器表达式，3. 重复的数据库查询。建议使用列表推导式和缓存优化。",
                "metadata": {
                    "model": "deepseek-chat",
                    "processing_time": 2.3,
                    "tokens_used": 245,
                    "temperature": 0.7
                }
            }
            
            print(f"\n发送模型响应到Cline...")
            response = await client.post(
                f"{BASE_URL}/proxy/to-cline",
                json=response_data,
                timeout=30.0
            )
            
            print(f"状态码: {response.status_code}")
            result = response.json()
            
            if response.status_code == 200:
                print(f"状态: {result.get('status')}")
                print(f"消息: {result.get('message')}")
                return True
            else:
                print(f"错误: {result}")
                return False
                
        except Exception as e:
            print(f"到Cline测试失败: {e}")
            return False

async def check_logs():
    """检查日志文件"""
    log_file = os.getenv("LOG_FILE", "proxy_logs.jsonl")
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            print(f"\n日志文件 '{log_file}' 中有 {len(lines)} 条记录")
            
            if lines:
                print("最新5条日志记录:")
                for i, line in enumerate(lines[-5:], 1):
                    try:
                        log_entry = json.loads(line.strip())
                        log_type = log_entry.get('type', 'unknown')
                        timestamp = log_entry.get('timestamp', '')
                        data = log_entry.get('data', {})
                        
                        print(f"{i}. [{log_type}] {timestamp}")
                        
                        if 'instruction' in data:
                            source = data.get('source', 'unknown')
                            print(f"   来源: {source}, 指令: {data['instruction'][:50]}...")
                        elif 'response' in data:
                            source = data.get('source', 'unknown')
                            print(f"   来源: {source}, 响应: {data['response'][:50]}...")
                        elif 'method' in data:
                            print(f"   {data['method']} {data['url']} - {data.get('status_code', 'N/A')}")
                    except:
                        print(f"{i}. 无法解析的日志行")
    except FileNotFoundError:
        print(f"日志文件 '{log_file}' 不存在")
    except Exception as e:
        print(f"检查日志失败: {e}")

async def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("开始测试简化版Cline-DeepSeek代理服务")
    print("=" * 60)
    
    # 检查DeepSeek API密钥
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key or api_key == "your-deepseek-api-key-here":
        print("警告: DeepSeek API密钥未配置")
        print("测试将运行，但DeepSeek API调用会失败")
        print("请设置DEEPSEEK_API_KEY环境变量或编辑.env文件")
        print("=" * 60)
    
    # 等待服务启动
    print("等待服务启动...")
    await asyncio.sleep(2)
    
    tests = [
        ("健康检查", test_health),
        ("根端点", test_root),
        ("从Cline接收指令", test_from_cline),
        ("发送模型响应到Cline", test_to_cline),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*40}")
        print(f"测试: {test_name}")
        print(f"{'='*40}")
        
        try:
            success = await test_func()
            results.append((test_name, success))
            status = "✓ 通过" if success else "✗ 失败"
            print(f"结果: {status}")
        except Exception as e:
            print(f"测试异常: {e}")
            results.append((test_name, False))
    
    # 检查日志
    await check_logs()
    
    # 汇总结果
    print(f"\n{'='*60}")
    print("测试结果汇总")
    print(f"{'='*60}")
    
    passed = 0
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    total = len(results)
    print(f"\n通过: {passed}/{total}")
    
    # 提供建议
    if passed == total:
        print("\n所有测试通过！服务运行正常。")
        return 0
    else:
        print("\n部分测试失败")
        
        # 检查常见问题
        if not api_key or api_key == "your-deepseek-api-key-here":
            print("\n建议:")
            print("1. 获取DeepSeek API密钥: https://platform.deepseek.com/")
            print("2. 复制 .env.example 为 .env")
            print("3. 在 .env 文件中设置 DEEPSEEK_API_KEY=your-actual-key")
        
        return 1

if __name__ == "__main__":
    # 检查服务是否在运行
    import time
    
    print("注意：请确保服务正在运行 (python main_simple.py)")
    print("将在5秒后开始测试...")
    time.sleep(5)
    
    # 运行测试
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
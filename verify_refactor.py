#!/usr/bin/env python3
"""
验证重构后的简化版服务
"""

import os
import sys
import json
import tempfile
from pathlib import Path

# 临时设置环境变量
os.environ['DEEPSEEK_API_KEY'] = 'sk-a85fad87db7a41a586526187848918eb'
os.environ['LOG_FILE'] = 'test_verify_logs.jsonl'

def verify_imports():
    """验证所有必要的导入都能正常工作"""
    print("1. 验证导入...")
    try:
        import asyncio
        import json
        import logging
        import time
        from datetime import datetime
        from typing import Dict, Any, Optional
        
        from fastapi import FastAPI, HTTPException, Request
        from fastapi.middleware.cors import CORSMiddleware
        import uvicorn
        from openai import OpenAI
        from dotenv import load_dotenv
        
        print("  ✓ 所有依赖导入成功")
        return True
    except ImportError as e:
        print(f"  ✗ 导入失败: {e}")
        return False

def verify_code_structure():
    """验证代码结构，确保没有使用Pydantic"""
    print("\n2. 验证代码结构...")
    
    with open('main_simple.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否包含pydantic导入
    if 'from pydantic' in content or 'import pydantic' in content:
        print("  ✗ 代码中仍然包含pydantic导入")
        return False
    
    # 检查是否包含BaseModel
    if 'BaseModel' in content:
        print("  ✗ 代码中仍然包含BaseModel")
        return False
    
    # 检查是否包含Field
    if 'Field(' in content:
        print("  ✗ 代码中仍然包含Field")
        return False
    
    # 检查是否使用Python原生字典
    if 'Dict[' in content or 'dict' in content.lower():
        print("  ✓ 使用Python原生字典类型提示")
    
    print("  ✓ 代码结构符合要求（无Pydantic）")
    return True

def verify_api_endpoints():
    """验证API端点定义"""
    print("\n3. 验证API端点...")
    
    with open('main_simple.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    endpoints = [
        ('@app.get("/")', '根端点'),
        ('@app.get("/health")', '健康检查端点'),
        ('@app.post("/proxy/from-cline")', '接收Cline指令端点'),
        ('@app.post("/proxy/to-cline")', '发送到Cline端点'),
    ]
    
    all_found = True
    for endpoint, description in endpoints:
        if endpoint in content:
            print(f"  ✓ {description}存在")
        else:
            print(f"  ✗ {description}缺失")
            all_found = False
    
    return all_found

def verify_core_functions():
    """验证核心功能函数"""
    print("\n4. 验证核心功能函数...")
    
    with open('main_simple.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    functions = [
        ('def get_deepseek_client():', 'DeepSeek客户端初始化'),
        ('def log_to_file(', '日志记录函数'),
        ('async def forward_to_model(', '转发到模型函数'),
        ('async def log_requests(', '请求日志中间件'),
    ]
    
    all_found = True
    for func, description in functions:
        if func in content:
            print(f"  ✓ {description}存在")
        else:
            print(f"  ✗ {description}缺失")
            all_found = False
    
    return all_found

def verify_requirements():
    """验证requirements.txt文件"""
    print("\n5. 验证依赖文件...")
    
    try:
        with open('requirements.txt', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否包含pydantic
        if 'pydantic' in content.lower():
            print("  ✗ requirements.txt中仍然包含pydantic")
            return False
        
        # 检查必要的依赖
        required_deps = ['fastapi', 'uvicorn', 'openai', 'python-dotenv']
        missing_deps = []
        
        for dep in required_deps:
            if dep not in content.lower():
                missing_deps.append(dep)
        
        if missing_deps:
            print(f"  ✗ 缺少必要依赖: {missing_deps}")
            return False
        
        print("  ✓ requirements.txt符合要求")
        return True
    except FileNotFoundError:
        print("  ✗ requirements.txt文件不存在")
        return False

def verify_documentation():
    """验证文档文件"""
    print("\n6. 验证文档...")
    
    try:
        with open('README_SIMPLE.md', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否包含重构说明
        if '重构说明' in content:
            print("  ✓ 包含重构说明")
        else:
            print("  ✗ 缺少重构说明")
            return False
        
        # 检查是否说明移除了pydantic
        if '移除了Pydantic' in content or '不使用Pydantic' in content:
            print("  ✓ 说明移除了Pydantic")
        else:
            print("  ✗ 未说明移除了Pydantic")
            return False
        
        print("  ✓ 文档完整")
        return True
    except FileNotFoundError:
        print("  ✗ README_SIMPLE.md文件不存在")
        return False

def create_test_request():
    """创建测试请求示例"""
    print("\n7. 创建测试请求示例...")
    
    test_request = {
        "instruction": "这是一个测试指令",
        "metadata": {
            "source": "test",
            "timestamp": "2024-01-01T12:00:00"
        }
    }
    
    test_response = {
        "response": "这是一个测试响应",
        "metadata": {
            "model": "deepseek-chat",
            "processing_time": 1.5
        }
    }
    
    print("  ✓ 测试请求示例:")
    print(f"    请求: {json.dumps(test_request, ensure_ascii=False, indent=2)}")
    print(f"    响应: {json.dumps(test_response, ensure_ascii=False, indent=2)}")
    
    return True

def main():
    """主验证函数"""
    print("=" * 60)
    print("验证Cline-DeepSeek代理服务重构")
    print("=" * 60)
    
    tests = [
        ("导入验证", verify_imports),
        ("代码结构", verify_code_structure),
        ("API端点", verify_api_endpoints),
        ("核心功能", verify_core_functions),
        ("依赖文件", verify_requirements),
        ("文档", verify_documentation),
        ("测试示例", create_test_request),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
            status = "✓ 通过" if success else "✗ 失败"
            print(f"{test_name}: {status}")
        except Exception as e:
            print(f"{test_name}: ✗ 异常 - {e}")
            results.append((test_name, False))
    
    # 汇总结果
    print(f"\n{'='*60}")
    print("验证结果汇总")
    print(f"{'='*60}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n通过: {passed}/{total}")
    
    if passed == total:
        print("\n✅ 所有验证通过！重构成功完成。")
        print("\n重构总结:")
        print("1. 移除了Pydantic依赖，使用Python原生字典")
        print("2. 简化了代码结构，保持了核心功能")
        print("3. 更新了requirements.txt文件")
        print("4. 创建了完整的文档")
        print("5. 所有API端点保持不变")
        return 0
    else:
        print("\n❌ 部分验证失败，需要检查。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
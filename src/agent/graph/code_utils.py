# -*- coding: utf-8 -*-
from pydantic import BaseModel
from typing import Any, Dict, List, Union
import requests
import json


def execution_to_llm(execution, exclude_error=False):
    execution = json.loads(execution)

    # 创建LLM友好的文本摘要
    content_parts = []

    # 添加错误信息
    if execution['stdout']:
        content_parts.append(f"Stdout:\n {execution['stdout']}")

    if execution['error'] and not exclude_error:
        # 多步执行之间无需传递error只传递stdout
        content_parts.append(f"Error:\n {execution['error']}")
        content_parts.append(f"TraceBack:\n {execution['traceback']}")

    if execution['stderr'] and not exclude_error:
        # 多步执行之间无需传递stderr只传递stdout
        content_parts.append(f"Stderr:\n {execution['stderr']}")

    # 合并所有内容
    content = "\n\n".join(content_parts) or "Code executed successfully with no output"
    return content

# -*- coding: utf-8 -*-
import os
import asyncio
from tests.test_code import test_code1, test_code2
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

# 使用Transport的原因为为了制定server.py脚本的路径
transport = StdioTransport(
    command="python",
    args=["-m", "src.mcp_servers.e2b_high_level.server"],
    env={"LOG_LEVEL": "DEBUG"}
)
session = Client(transport)


async def run():
    async with session:
        # List available prompts
        prompts = await session.list_prompts()
        print(f"Available prompts: {[p.name for p in prompts]}")

        # List available resources:静态resource
        resources = await session.list_resources()
        print(f"Available resources: {[r.uri for r in resources]}")

        # List available resource templates：动态resource
        templates = await session.list_resource_templates()
        print(f"Available templates: {[r.uriTemplate for r in templates]}")

        # List available tools
        tools = await session.list_tools()
        print(tools)
        print(f"Available tools: {[t.name for t in tools]}")

        # 初始化沙箱
        result = await session.call_tool("initialize_sandbox", arguments={"timeout": 1000})
        print(f"Tool result: {result.content[0].text}")
        # 实际上session_id应该由模型基于上文，在下一步execute code的工具调用中推理得到
        session_id = result.content[0].text.split(':')[1].strip()
        # 上传文件

        current_dir = os.path.dirname(os.path.abspath(__file__))
        result = await session.call_tool("upload_file",
                                         arguments={"session_id": session_id,
                                                    "file_list": [os.path.join(current_dir, 'tests',
                                                                               'fund_information.csv')]})
        print(f"Tool result: {result.content[0].text}")

        # 执行2步代码: 对于结构化输出，call_tool内部会根据tool的output schema，自动进行model validate解析
        result = await session.call_tool("execute_code",
                                         arguments={"session_id": session_id, "code": test_code1})
        print(f"Execute Code: {result.structured_content}")

        result = await session.call_tool("execute_code",
                                         arguments={"session_id": session_id, "code": test_code2})
        print(f"Execute Code: {result.structured_content}")

        # 直接获取notebook文件内容 - 使用application/octet-stream
        notebook_resource = await session.read_resource(f'file://notebook/{session_id}.ipynb')
        with open( f'notebook_{session_id}.ipynb', 'w',encoding='UTF-8') as f:
            f.write(notebook_resource[0].text)

        # 关闭沙箱
        result = await session.call_tool("close_sandbox", arguments={"session_id": session_id})
        print(f"Tool result: {result.content[0].text}")
    return result, notebook_resource


if __name__ == '__main__':
    result, notebook = asyncio.run(run())

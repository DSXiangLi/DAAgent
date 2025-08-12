# -*- coding: utf-8 -*-

import asyncio
import os
import json
from pydantic import AnyUrl
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.shared.context import RequestContext
from tests.test_code import test_code1, test_code2

# Create server parameters for stdio connection
server_params = StdioServerParameters(
    command="python",  # Using python
    args=["-m", "src.mcp_servers.e2b_low_level.server"],  # We're already in snippets dir
)


async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # # List available prompts
            # prompts = await session.list_prompts()
            # print(f"Available prompts: {[p.name for p in prompts.prompts]}")
            #
            # # List available resources
            # resources = await session.list_resources()
            # print(f"Available resources: {[r.uri for r in resources.resources]}")

            # List available tools
            tools = await session.list_tools()
            print(f"Available tools: {tools.tools}")

            # 初始化沙箱
            result = await session.call_tool("initialize_sandbox", arguments={"timeout": 1000})
            print(f"Tool result: {result.content[0].text}")
            # # 实际上session_id应该由模型基于上文，在下一步execute code的工具调用中推理得到
            session_id = result.content[0].text.split(':')[1].strip()
            print(session_id)
            # # 上传文件
            import os
            current_dir = os.path.dirname(os.path.abspath(__file__))
            result = await session.call_tool("upload_file",
                                             arguments={"session_id": session_id,
                                                        "file_list":[os.path.join(current_dir, 'tests',
                                                                                  'fund_information.csv')]})
            print(f"Tool result: {result.content[0].text}")

            # 执行2步代码: 对于结构化输出，call_tool内部会根据tool的output schema，自动进行model validate解析
            result = await session.call_tool("execute_code",
                                             arguments={"session_id": session_id, "code": test_code1})

            result_text = json.loads(result.content[0].text)
            print(result_text)
            result_structured = result.structuredContent
            print(f"Execute Code: {result_structured}")

            result = await session.call_tool("execute_code",
                                             arguments={"session_id": session_id, "code": test_code2})
            result_structured = result.structuredContent

            print(f"Execute Code: {result_structured}")
            # # 关闭沙箱
            result = await session.call_tool("close_sandbox", arguments={"session_id": session_id})
            print(f"Tool result: {result.content[0].text}")
    return result_structured

if __name__ == '__main__':
    result = asyncio.run(run())

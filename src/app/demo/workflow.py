# -*- coding: utf-8 -*-

import os
import pandas as pd
from src.agent.graph.builder import build_graph
from src.agent.graph.nodes import mcp_client
from src.agent.utils.logger import logger


font_code = """import os
import matplotlib as mpl
import matplotlib.font_manager as fm

# 1. 注册微软雅黑
font_path = os.path.join(os.getcwd(), 'SimHei.ttf')  # 拼接字体文件完整路径
fm.fontManager.addfont(font_path)
"""

library_code = """%pip install pandas numpy scipy seaborn matplotlib plotly jieba wordcloud nltk gensim scikit-learn"""


async def run_graph(query, local_csv_file):
    """初始化沙箱因为是固定行为，完全没有必要使用智能体自主完成"""
    tools = await mcp_client.get_tools()
    init_tool = [i for i in tools if i.name == 'initialize_sandbox'][0]
    upload_tool = [i for i in tools if i.name == 'upload_file'][0]
    code_tool = [i for i in tools if i.name == 'execute_code'][0]
    # 初始化沙箱
    init_result = await init_tool.ainvoke({'time_out': 600000})
    logger.info(init_result)
    session_id = init_result.split(':')[1].strip()
    # 把用户提供的文件上传到沙箱
    upload_result1 = await upload_tool.ainvoke({'session_id': session_id,
                                                'file_list': [local_csv_file]})
    logger.info(upload_result1)
    # 预处理中文字体问题，和常见包的预装, 这些都可以打到sandbox镜像里面
    upload_result2 = await upload_tool.ainvoke({'session_id': session_id,
                                                'file_list': ['./src/agent/utils/SimHei.ttf']})
    logger.info(upload_result2)
    exec_result = await code_tool.ainvoke({"session_id": session_id,
                                           "code": font_code})
    logger.info(exec_result)
    exec_result = await code_tool.ainvoke({"session_id": session_id,
                                           "code": library_code})
    logger.info(exec_result)

    data = pd.read_csv(local_csv_file)
    initial_state = {
        "query": query,
        "data": data,
        "file_name": local_csv_file,
        "observations": [init_result, upload_result1, upload_result2],
        "session_id": session_id
    }
    config = {
        "recursion_limit": 100
    }
    graph = await build_graph()
    async for event in graph.astream(initial_state, stream_mode=["custom", "message"], config=config):
        logger.info(event[1])
        print('-' * 50)

    return initial_state


if __name__ == '__main__':
    import asyncio

    file = './tests/files/ws_zh_001.csv'

    state = asyncio.run(
        run_graph('"分析2020年至2024年中国与美国电影市场中票房排名前五的电影，研究其导演、类型及票房表现的差异与趋势。"',
                  file))

# -*- coding: utf-8 -*-
import logging
import uuid
import os
import json
import traceback
from datetime import datetime
from mcp.server.fastmcp import FastMCP
from e2b_code_interpreter import Sandbox
from pydantic import Field, BaseModel
from typing import List, Dict
from dotenv import load_dotenv
from typing import TypedDict
from src.mcp_servers.e2b_high_level.jupyter_utils import parse_nb, update_notebook_data

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("e2b-sandbox")

# Init Server
mcp = FastMCP("code-sandbox")
## 这里存在状态问题

Active_Sandboxes = {}
Execution_DB = {}
load_dotenv()  # 读取env文件中的E2B API Key


@mcp.tool()
async def initialize_sandbox(timeout: int = Field(description='沙箱最大运行市场，单位为秒', default=1000)):
    """创建一个新的沙箱环境用于代码执行
    :return: str: 返回初始化日志包含启动沙箱id
    """
    global Active_Sandboxes
    session_id = str(uuid.uuid4())
    try:
        sandbox = Sandbox(api_key=os.getenv("E2B_API_KEY"), timeout=timeout)
        Active_Sandboxes[session_id] = sandbox
        # Initialize database record for this session
        Execution_DB[session_id] = {
            'created_at': datetime.now().isoformat(),
            'executions': []
        }
    except Exception as e:
        msg = f'Failed to initialize sandbox: {str(e)}'
        logger.warning(e)
        return msg
    msg = f"Sandbox initialized successfully with session ID: {session_id}"
    logger.info(msg)
    return msg


@mcp.tool()
async def close_sandbox(session_id: str = Field(description='需要关闭的沙箱id')) -> str:
    """所有代码运行完毕之后，关闭已有的沙箱环境
    :return: 执行日志
    """
    global Active_Sandboxes, Execution_DB
    if session_id in Active_Sandboxes:
        sandbox = Active_Sandboxes[session_id]
        try:
            sandbox.kill()
            # Remove from active sandboxes
            del Active_Sandboxes[session_id]
            # Remove from database
            if session_id in Execution_DB:
                del Execution_DB[session_id]
                logger.info(f"Removed session {session_id} from database")
        except Exception as e:
            msg = f'Failed to close sandbox with session ID: {session_id}, {str(e)}'
            logger.warning(e)
            return msg
        msg = f"Sandbox close successfully with session ID: {session_id}"
        logger.info(msg)
        return msg
    else:
        msg = f"Sandbox failed to stop session ID: {session_id} not found."
        logger.warning(msg)
        return msg


class CodeOutput(TypedDict):
    stdout: str
    stderr: str
    error: str
    traceback: str


@mcp.tool()
async def execute_code(session_id: str = Field(description='需要运行代码的目标沙箱id'),
                       code: str = Field(description='The python code to execute to do further analysis or calculation.')) -> CodeOutput:
    """Use this to execute python code and do data analysis or calculation
    """
    global Active_Sandboxes, Execution_DB
    if session_id not in Active_Sandboxes:
        msg = f'Sandbox with session ID : {session_id} not found'
        data = {'error': msg}
    else:
        try:
            sandbox = Active_Sandboxes[session_id]
            # sandbox会在server内提供流式的内容输出

            execution = sandbox.run_code(
                code,
                on_stdout=lambda data: logger.info(data),
                on_stderr=lambda data: logger.info(data),
                on_error=lambda data: logger.info(data),
                timeout=10000,
                request_timeout=10000
            )

            data = CodeOutput(
                stdout='\n'.join(execution.logs.stdout),
                stderr='\n'.join(execution.logs.stderr),
                error=execution.error.name + '\n' + execution.error.value if execution.error else '',
                traceback=execution.error.traceback if execution.error else '',
            )
            # Store execution record in database
            execution_record = {
                'timestamp': datetime.now().isoformat(),
                'code': code,
                'output': execution  # 存储沙箱原始结果即可
            }
            Execution_DB[session_id]['executions'].append(execution_record)
            print(data)
        except Exception as e:
            error_msg = f"Code execution failed: {str(e)}"
            traceback_str = traceback.format_exc()
            logger.warning(f"Execution error: {error_msg}\n{traceback_str}")
            data = CodeOutput(
                error=error_msg,
                traceback=traceback_str,
                stdout='',
                stderr=''
            )
            execution_record = {
                'timestamp': datetime.now().isoformat(),
                'code': code,
                'output': None
            }
            Execution_DB[session_id]['executions'].append(execution_record)
    return data


@mcp.tool()
async def upload_file(session_id: str = Field(description='待上传文件的目标沙箱id'),
                      file_list: List = Field(
                          description='上传文件列表，每个都是本地文件的绝对路径')
                      ) -> str:
    """上传本地文件到当前正在执行的沙箱中
    :return: 执行日志
    """
    global Active_Sandboxes
    logger.info(Active_Sandboxes)
    if session_id not in Active_Sandboxes:
        msg = f'Sandbox with session ID : {session_id} not found'
        logger.warning(msg)
        return msg
    else:
        sandbox = Active_Sandboxes[session_id]
    return_msg = ''
    for file in file_list:
        try:
            with open(file, 'rb') as f:
                file = file.split('/')[-1]
                sandbox.files.write(file, f.read(),)
            msg = f"Uploading {file.split('/')[-1]} success"
            logger.info(msg)
        except Exception as e:
            msg = f'Uploading {file} failed:' + str(e)
            logger.warning(msg, exc_info=True)
        return_msg += msg + '\n'
    return return_msg


@mcp.resource("file://notebook/{session_id}.ipynb",
              mime_type='application/json')
async def get_execution_history(session_id: str) -> str:
    """获取指定session的所有代码和代码执行历史记录，以Jupyter Meta Data形式返回
    """
    global Execution_DB
    cell_list = []
    code_counter = 0
    if session_id in Execution_DB:
        session_data = Execution_DB[session_id]
        executions = session_data.get('executions', [])
        for execution_record in executions:
            cell_list.append({
                "cell_type": "code",
                "execution_count": code_counter,
                "metadata": {},
                "source": execution_record['code'],
                "outputs": parse_nb(execution_record["output"])
            })
            code_counter += 1
        notebook = update_notebook_data(cell_list)
        # 返回notebook的JSON内容作为bytes，这样客户端会接收到真正的ipynb文件内容
        return json.dumps(notebook,ensure_ascii=False)
    else:
        raise ValueError(f'Sandbox with session ID : {session_id} not found')


if __name__ == '__main__':
    mcp.run(transport='streamable-http')

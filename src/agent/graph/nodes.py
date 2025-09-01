# -*- coding: utf-8 -*-
import os
from langgraph.graph import StateGraph
from langgraph.types import Command, RetryPolicy, CachePolicy, StreamWriter
from langchain_deepseek import ChatDeepSeek
from langchain_core.runnables import RunnableConfig
from dotenv import load_dotenv
from src.agent.prompts.template import get_prompt_template
from src.agent.graph.states import Plan, Status, StepStatus, CodeState
from src.agent.graph.config import Configuration
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.tools import tool
from src.agent.graph.code_utils import execution_to_llm
from typing import TypedDict, List, Literal, Dict
from langchain_core.messages import ToolMessage, AIMessage

load_dotenv()

mcp_config = {
    "python": {
        "url": "http://127.0.0.1:8000/mcp",
        "transport": "streamable_http"
    }
}
mcp_client = MultiServerMCPClient(mcp_config)


def clear_and_append(existing: list, update: list):
    if len(update) > 0 and update[0] == "CLEAR":
        if len(update) == 1:
            return []
        return update[1:]
    return (existing or []) + update


async def plan(state: CodeState, config: RunnableConfig, writer: StreamWriter):
    """
    创建数据分析计划
    """
    configurable = Configuration.from_runnable_config(config)
    llm = ChatDeepSeek(
        api_key=os.environ['LLM_APIKEY'],
        api_base=os.environ['LLM_URL'],
        model=configurable.plan_model
    )

    prompt = get_prompt_template(name="plan", input_vars={"table": state['data'].head(30).to_markdown()})

    messages = [{"role": "system", "content": prompt},
                {"role": "user", "content": state["query"]}]

    output = llm.with_structured_output(Plan, method='json_mode').invoke(messages)
    writer(f'创建数据分析计划：{output.task}\n' + '\n'.join(output.steps))
    steps = [StepStatus(description=i, observation='', status=Status.waiting) for i in output.steps]

    return {"task": output.task, "steps": steps}


async def publisher(state: CodeState, writer: StreamWriter) -> Command[Literal["__end__", "coding"]]:
    """
    分发数据分析任务，判断任务完成状态
    """
    steps = state['steps']
    # 每次进入都尝试获取最新的ipynb
    tools = await mcp_client.get_tools()
    stop_tool = [i for i in tools if i.name == 'close_sandbox'][0]
    # 所有任务都执行则判断完成
    if all([i['status'] != Status.waiting for i in steps]):
        writer('所有步骤执行完毕！')
        return Command(goto='__end__')

    # 找到下一个待执行的任务,清空历史code message和observations并开始执行
    for step in steps:
        if step['status'] == Status.waiting:
            step['status'] = Status.in_progress
            writer(f'执行步骤-{step["description"]}')
            break

    return Command(goto='coding', update={"steps": steps,
                                          # 清空step内传递信息
                                          "code_messages": ["CLEAR"],
                                          "step_observations": ["CLEAR"],
                                          "step_observations_clean": ["CLEAR"],
                                          "code_round": 0,
                                          # 多步step信息累计
                                          "observations": state["step_observations_clean"]})


@tool
async def task_finish():
    """判断当前IN-PROGRESS编程任务已经完成则调用此工具"""


async def coding(state: CodeState, config: RunnableConfig, writer: StreamWriter) -> Command[
    Literal["publisher", "coding"]]:
    """模型写代码:进入write + execute循环模式"""
    configurable = Configuration.from_runnable_config(config)
    # 超过单轮最大coding次数则判断为失败退出
    if configurable.max_code_loops < state["code_round"]:
        writer('超过单step最大执行次数退出')
        for step in state["steps"]:
            if step['status'] == Status.in_progress:
                step['status'] = Status.fail
        return Command(goto='publisher', update={"steps": state['steps']})
    prompt = get_prompt_template('code', input_vars={'steps': state['steps'],
                                                     "observations": state['observations']})
    llm = ChatDeepSeek(
        api_key=os.environ['LLM_APIKEY'],
        api_base=os.environ['LLM_URL'],
        model=configurable.code_model
    )
    if not state["code_messages"]:
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": "请开始数据分析"}
        ]
    else:
        messages = state["code_messages"]
    tools = await mcp_client.get_tools()
    code_tool = [i for i in tools if i.name == 'execute_code'][0]
    message = await llm.bind_tools([code_tool, task_finish], tool_choice='required', strict=True).ainvoke(messages)
    writer(f'Thinking: {message.content}')
    if len(message.tool_calls) > 0:
        for tool_call in message.tool_calls:
            if tool_call.get("name", "") not in ["execute_code", "task_finish"]:
                # 出现模型推理错误判断为失败返回Publisher，也可以增加重试，这种情况发生暂时为发生过
                writer('模型调用工具异常，出现非定义工具调用退出当前Step')
                steps = state["steps"]
                for step in steps:
                    if step['status'] == Status.in_progress:
                        step['status'] = Status.fail
                        writer(f"{step['description']} failed execution")
                        break
                return Command(goto='publisher', update={"steps": state['steps']})
            elif tool_call.get("name") == 'execute_code':
                writer('Execute Code Tool calling')
                code = tool_call.get("args", {"code": ""})["code"]
                writer(f'Code:\n{code}')

                execution = await code_tool.ainvoke(tool_call.get("args", {}))
                observation = execution_to_llm(execution)
                print(f"Execution\n:{observation}")

                observation_without_error = execution_to_llm(execution, exclude_error=True)
                # TODO：因为存在工具调用失败，因此这里使用user而非ToolMessage
                if state["code_round"] == 0:
                    messages += [AIMessage(content=message.content, tool_calls=[tool_call]),
                                 ToolMessage(content=observation, tool_call_id=tool_call.get("id"))]
                else:
                    messages = [AIMessage(content=message.content, tool_calls=[tool_call]),
                                ToolMessage(content=observation, tool_call_id=tool_call.get("id"))]
                return Command(goto='coding',
                               update={
                                   "code_round": state["code_round"] + 1,
                                   "code_messages": messages,
                                   "step_observations": [observation],
                                   "step_observations_clean": [observation_without_error]  # 覆盖式写入
                               })
            else:
                writer('Finish Task Tool calling')
                steps = state["steps"]
                for step in steps:
                    if step['status'] == Status.in_progress:
                        step['status'] = Status.finish
                        writer(f"{step['description']} finish execution")
                        break
                return Command(goto='publisher', update={"steps": state['steps']})
    else:
        writer('模型调用工具异常出现无工具调用情形，退出当前Step')
        steps = state["steps"]
        for step in steps:
            if step['status'] == Status.in_progress:
                step['status'] = Status.fail
                writer(f"{step['description']} failed execution")
                break
        return Command(goto='publisher', update={"steps": state['steps']})

# -*- coding: utf-8 -*-
import operator
from pydantic import BaseModel, Field
from typing import List
import pandas as pd
from typing import TypedDict, List, Literal, Dict, Any
from typing_extensions import Annotated
from enum import Enum


def clear_and_append(existing: list, update: list):
    if update[0] == "CLEAR":
        # 清空当前消息之前的全部消息
        if len(update) == 1:
            return []
        return update[1:]
    return (existing or []) + update


class Plan(BaseModel):
    reasoning: str = Field(description='step by step的分析')
    task: str = Field(description='分析任务名称')
    steps: List[str] = Field(description='拆解的分析步骤')


class Status(str, Enum):
    waiting = 'WAITING'
    finish = 'FINISH'
    fail = 'FAIL'
    in_progress = 'IN-PROGRESS'


class StepStatus(TypedDict):
    description: str
    observation: str
    status: Status


class CodeState(TypedDict):
    # 用户输入
    query: str
    data: pd.DataFrame
    session_id: str  # 初始化的沙箱id
    # coding任务规划
    steps: List[StepStatus]
    # coding单step消息传递
    code_messages: Annotated[list, clear_and_append]
    step_observations: Annotated[list, clear_and_append]  # 一个step内累计observation
    step_observations_clean: Annotated[list, clear_and_append]  # 一个step内最新observation
    code_round: int
    # coding多个step之间的观测传递
    observations: Annotated[list, operator.add]  # 整个task内累计有效observation在多步之间传递

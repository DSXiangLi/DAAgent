# -*- coding: utf-8 -*-
"""
    默认推理模型配置你可以使用环境变量提供新参数
"""
import os
from pydantic import BaseModel, Field
from typing import Any, Optional
from langchain_core.runnables import RunnableConfig


class Configuration(BaseModel):
    """The configuration for the agent."""
    plan_model: str = Field(
        default="deepseek-v3-250324",
    )

    code_model: str = Field(
        default="deepseek-v3-250324",

    )

    html_model: str = Field(
        default="deepseek-r1-250528",

    )

    max_code_loops: int = Field(
        default=5,  # 同一个step只能执行5轮
        metadata={"description": "The maximum number of research loops to perform."},
    )

    checkpoint_ns: str = Field(description='node_id')

    @classmethod
    def from_runnable_config(
            cls, config: Optional[RunnableConfig] = None
    ) -> "Configuration":
        """Create a Configuration instance from a RunnableConfig."""
        configurable = (
            config["configurable"] if config and "configurable" in config else {}
        )

        # 使用环境变量overwrite当前default值
        raw_values: dict[str, Any] = {
            name: os.environ.get(name.upper(), configurable.get(name))
            for name in cls.model_fields.keys()
        }

        # Filter out None values
        values = {k: v for k, v in raw_values.items() if v is not None}
        values['checkpoint_ns'] = config['metadata']['langgraph_checkpoint_ns']
        return cls(**values)

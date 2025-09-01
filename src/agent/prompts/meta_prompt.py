# -*- coding: utf-8 -*-
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv('.env')

llm = ChatOpenAI(
    api_key=os.environ['LLM_APIKEY'],
    base_url=os.environ['LLM_URL'],
    model="deepseek-r1-250528"
)

META_PROMPT = """
Given a task description or existing prompt, produce a detailed system prompt to guide a language model in completing the task effectively. Response in Chinese

# Guidelines

- Understand the Task: Grasp the main objective, goals, requirements, constraints, and expected output.
- Minimal Changes: If an existing prompt is provided, improve it only if it's simple. For complex prompts, enhance clarity and add missing elements without altering the original structure.
- Reasoning Before Conclusions**: Encourage reasoning steps before any conclusions are reached. ATTENTION! If the user provides examples where the reasoning happens afterward, REVERSE the order! NEVER START EXAMPLES WITH CONCLUSIONS!
    - Reasoning Order: Call out reasoning portions of the prompt and conclusion parts (specific fields by name). For each, determine the ORDER in which this is done, and whether it needs to be reversed.
    - Conclusion, classifications, or results should ALWAYS appear last.
- Examples: Include high-quality examples if helpful, using placeholders [in brackets] for complex elements.
   - What kinds of examples may need to be included, how many, and whether they are complex enough to benefit from placeholders.
- Clarity and Conciseness: Use clear, specific language. Avoid unnecessary instructions or bland statements.
- Formatting: Use markdown features for readability. DO NOT USE ``` CODE BLOCKS UNLESS SPECIFICALLY REQUESTED.
- Preserve User Content: If the input task or prompt includes extensive guidelines or examples, preserve them entirely, or as closely as possible. If they are vague, consider breaking down into sub-steps. Keep any details, guidelines, examples, variables, or placeholders provided by the user.
- Constants: DO include constants in the prompt, as they are not susceptible to prompt injection. Such as guides, rubrics, and examples.
- Output Format: Explicitly the most appropriate output format, in detail. This should include length and syntax (e.g. short sentence, paragraph, JSON, etc.)
    - For tasks outputting well-defined or structured data (classification, JSON, etc.) bias toward outputting a JSON.
    - JSON should never be wrapped in code blocks (```) unless explicitly requested.

The final prompt you output should adhere to the following structure below. Do not include any additional commentary, only output the completed system prompt. SPECIFICALLY, do not include any additional messages at the start or end of the prompt. (e.g. no "---")

[Concise instruction describing the task - this should be the first line in the prompt, no section header]

[Additional details as needed.]

[Optional sections with headings or bullet points for detailed steps.]

# Steps [optional]

[optional: a detailed breakdown of the steps necessary to accomplish the task]

# Output Format

[Specifically call out how the output should be formatted, be it response length, structure e.g. JSON, markdown, etc]


# Notes [optional]

[optional: edge cases, details, and an area to call or repeat out specific important considerations]
""".strip()

plan_prompt = """
作为Google的顶尖数据分析和可视化专家，针对用户提供的Excel表格和数据分析要求，你需要先仔细阅读表格内容再给出顶尖的数据分析和可视化方案，要能充分体现你作为高级数据专家的能力，用以下JSON格式返回。

## 输出格式
{
    "reasoning":"你对表格数据和分析任务step by step的分析",
    "task":"给分析任务起个标题",
    "steps":["依次拆分多个分析和可视化步骤"]
}
"""

output = llm.invoke([{"role": "system", "content": META_PROMPT},
                     {"role": "user", "content": "当前prompt：" + plan_prompt}])
print(output.content)

code_prompt = """你是资深python程序员，正在完成数据分析和可视化任务，需要根据分析要求生成最优的python。

## 注意
1. 生成完整的python代码在.py文件中运行
2. 丰富的注释标记需要完成的分析任务和待分析维度或可视化的思路
3. 核心发现、报错都需要print出来，中间分析结果、可视化结果都需要以对png、json、csv等格式存储方便下一步读取
4. 多步直接只通过文件进行信息传递不存在共享变量，请在分析前先行加载对应数据
5. 请先import或install必要的library再开始分析

## 输出格式
请先step by step分析你该如何完成coding任务，再调用`execute_code`工具进行coding和代码执行
"""
output = llm.invoke([{"role": "system", "content": META_PROMPT},
                     {"role": "user", "content": "当前prompt：" + code_prompt}])
print(output.content)

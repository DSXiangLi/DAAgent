# DAAgent - 基于LangGraph和MCP的智能数据分析代理

| Logo                                       | Description                                                                                                                         |
|--------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| <img src="./asset/logo.png" width="500px"> | DAAgent是一个智能数据分析Agent，它结合了LangGraph和MCP的工具调用机制，能够自动化地执行数据分析任务、生成代码、执行代码并以Jupyter Notebook形式提供多步执行的代码和可视化结果。系统提供安全的沙箱环境，适用于各类数据分析场景。 |


## 项目结构
```
├── src/
│   ├── agent/          # 智能体核心逻辑
│   │   ├── graph/      # Langgraph 工作流定义
│   │   ├── prompts/    # 提示词模板
│   │   └── utils/      # 工具函数
│   ├── app/            # 应用示例
│   │   └── demo/       # 演示工作流
│   └── mcp_servers/    # 沙箱服务器实现
├── tests/              # 测试文件和示例数据
└── .env.example        # 环境配置示例
```

## 💡 核心功能

### 1. 智能分析计划生成
系统能够根据用户提供的数据自动生成详细的数据分析计划，包括数据探索、统计分析和可视化方案。通过精心设计的提示词模板，引导LLM生成结构化的分析思路。

### 2. 安全代码执行
采用E2B Code Interpreter提供的安全沙箱环境，能够安全地执行生成的Python代码，防止恶意代码执行和系统资源滥用。支持代码执行结果的捕获与解析。

### 3. 强大的可视化能力
支持生成各类数据可视化图表，包括柱状图、折线图、散点图等，帮助用户直观理解数据特征和分析结果。

### 4. 分析记录导出
能够将完整的分析过程和结果导出为Notebook格式，便于用户后续查看、修改和分享。

## 🛠️技术栈
- **Langchain/Langgraph**: 用于构建智能代理的状态图和工作流编排
- **E2B Code Interpreter**: 提供安全的代码执行沙箱环境
- **FastMCP/MCP**: 实现工具调用机制
- **DeepSeek等LLM模型**: 提供自然语言处理和代码生成能力
- **Python**: 主要开发语言

## 🚀 快速开始
### 环境要求
- Python 3.10+ 环境
- E2B API Key (用于沙箱服务)
- LLM API Key (支持 DeepSeek 等模型)

### 安装步骤

1. 克隆项目仓库
   ```bash
   git clone https://github.com/yourusername/DAAgent.git
   cd DAAgent
   ```
2. 安装依赖包
   ```bash
   pip install -r requirements.txt
   ```
3. 配置环境变量(参考.env.example)
   ```bash
   cp .env.example .env
   ```
4. 启动MCP服务器
   ```bash
   python -m src.mcp_servers.server
   ```
5. 运行演示应用
   ```bash
   python -m src.app.demo
   ```

## 工作流程

1. **初始化**: 创建安全沙箱环境，预安装必要的Python库
2. **数据上传**: 用户上传需要分析的数据文件
3. **计划生成**: 基于数据内容生成详细的分析计划
4. **代码执行**: 在沙箱中执行生成的分析代码
5. **结果处理**: 收集代码执行结果和可视化图表
6. **报告生成**: 生成完整的分析报告

-------
Tips：README系AI生成，如有错漏请提issue~
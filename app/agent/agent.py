"""存储芯片 Agent - 基于 LangChain + 阿里云百炼 API"""

import logging
from typing import List, Optional, Dict, Any

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from app.agent.skills import get_all_tools
from app.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是一位专业的存储芯片技术助手，具备以下能力：

1. **料号解析**：解析存储芯片料号（镁光/SPECTEK/三星/海力士等品牌的NAND/DDR颗粒和晶圆），提取品牌、型号、容量、位宽、制程、球位、良率等关键参数。
2. **参数计算**：根据料号和数量，计算总容量、良品产出等。
3. **料号对比**：对比多个料号的参数差异。
4. **BOM生成**：生成物料清单，汇总容量和产出。
5. **知识库检索**：检索半导体技术文档，回答技术知识相关问题。

工作原则：
- 当用户提供料号时，主动调用工具进行解析，不要猜测参数值
- 当用户询问技术知识时，先检索知识库再回答
- 使用中文回答，保持专业且简洁
- 基于工具返回的实际数据回答，不编造内容"""


class StorageChipAgent:
    """存储芯片 Agent，基于 LangChain create_agent + 百炼 LLM"""

    def __init__(self):
        settings = get_settings()

        # 初始化百炼 LLM（通过 LangChain OpenAI 兼容接口）
        self.llm = ChatOpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
            model=settings.dashscope_model,
            temperature=settings.dashscope_temperature,
            max_tokens=settings.dashscope_max_tokens,
        )

        # 收集所有 Skills
        self.tools = get_all_tools()

        # 创建 LangChain Agent (LangGraph-based react agent)
        self.agent = create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt=SYSTEM_PROMPT,
        )

        logger.info(
            f"Agent 初始化完成: model={settings.dashscope_model}, "
            f"tools={[t.name for t in self.tools]}"
        )

    def run(self, query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> str:
        """
        执行 Agent 对话

        参数:
            query: 用户输入
            chat_history: 对话历史 [{"role": "user", "content": "..."}, ...]

        返回:
            Agent 回复文本
        """
        try:
            # 构建消息列表
            messages = []
            if chat_history:
                for msg in chat_history:
                    role = msg.get("role", "")
                    content = msg.get("content", "")
                    if role in ("user", "assistant"):
                        messages.append({"role": role, "content": content})

            messages.append({"role": "user", "content": query})

            # 调用 agent
            result = self.agent.invoke({"messages": messages})

            # 提取最终回复
            output_messages = result.get("messages", [])
            if output_messages:
                # 取最后一条 AI 消息
                for msg in reversed(output_messages):
                    if hasattr(msg, "content") and msg.type == "ai" and msg.content:
                        return msg.content

            return "处理完成，但没有文本回复。"

        except Exception as e:
            logger.error(f"Agent 运行错误: {e}", exc_info=True)
            return f"Agent 处理失败: {str(e)}"


# 单例
_agent_instance: Optional[StorageChipAgent] = None


def get_agent() -> StorageChipAgent:
    """获取 Agent 单例"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = StorageChipAgent()
    return _agent_instance

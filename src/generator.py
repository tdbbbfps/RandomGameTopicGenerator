import random
import time
from langchain.chat_models import init_chat_model, BaseChatModel
from langchain_core.exceptions import LangChainException
from schemas import GameTopicResponse, ElementsResponse
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

rule_prompts = [
    """
    創意等級：0（設計安全）

    規則補充：
    - 遊戲設計要素必須對應「常見且可立即實作的遊戲系統」
    - 禁止隱喻、敘事、情緒或世界觀導向的描述
    - 僅聚焦於玩家行為、規則或數值層面的設計
    """,
    """
    創意等級：1（輕度創意）

    規則補充：
    - 允許跨系統組合的設計要素（例如移動 + 風險）
    - 可使用輕度抽象詞彙，但需能明確轉化為規則
    - 仍需避免純敘事或世界觀名詞
    """,
    """
    創意等級：2（高創意）

    規則補充：
    - 允許抽象、隱喻型的遊戲設計要素
    - 不要求為現有遊戲常見系統
    - 重點是能啟發新玩法結構，而非立即可實作
    """,
    """
    創意等級：3（天馬行空／實驗性）

    規則補充：
    - 允許反直覺、矛盾或實驗性的設計概念
    - 可使用心理、時間、認知或系統自指的描述
    - 不要求可實作，只需能打破既有玩法想像
    """
]

class ChatModel:
    def __init__(self, config) -> None:
        self.config = config

    def get_model(self) -> BaseChatModel:
        """Get chat model."""
        try:
            return init_chat_model(
                model=self.config.get("model_name", "gemini-2.5-flash-lite"),
                model_provider=self.config.get("model_provider", "google_genai")
            )
        except LangChainException as e:
            logger.error(f"Failed to initialize model: {str(e)}")
            raise ValueError(f"Failed to initialize model: {str(e)}")

def generate_elements(chat_model : ChatModel, genres: list) -> list:
    """Ask llm to generate a list of elements. Genres are selected already."""
    model = chat_model.get_model()
    config = chat_model.config
    structured_llm = model.with_structured_output(ElementsResponse)
    prompt = f"""
        請根據以下遊戲組合提供 {config['elements_to_generate']} 個「遊戲設計要素」。
        遊戲組合：{"+".join(genres)}

        說明：
        - 遊戲設計要素是可轉化為玩法規則、系統機制或玩家決策壓力的設計切入點
        - 不可直接重複或同義於遊戲核心玩法本身
        - 避免僅為描述性或類型標籤的詞彙

        務必遵守以下規則：
        1. 每個要素需能對應一個明確的系統或規則方向
        2. 避免過於籠統的形容詞（如好玩、刺激、動作、快節奏、挑戰）
        3. 每個遊戲設計要素請使用 2～6 個字。
        {rule_prompts[config["creativity_level"]]}
        """
    try:
        response = structured_llm.invoke(prompt)
        logger.info("Successful to generate elements.")
        return response.model_dump()
    except LangChainException as e:
        logger.error(f"Failed to generate elements: {str(e)}")
        raise ValueError(f"Failed to generate elements: {str(e)}")

def generate_topic(chat_model : ChatModel) -> dict:
    """Generate a random game topic(genres and elements)."""
    model = chat_model.get_model()
    config = chat_model.config
    structured_llm = model.with_structured_output(GameTopicResponse)
    prompt = f"""
        請你從以下列表中隨機選取 {config['genres_to_generate']} 個「遊戲核心玩法」：
        {config['genres']}

        接著請提供 {config['elements_to_generate']} 個「遊戲設計要素」。

        說明：
        - 遊戲設計要素是可轉化為玩法規則、系統機制或玩家決策壓力的設計切入點
        - 不可直接重複或同義於遊戲核心玩法本身
        - 避免僅為描述性或類型標籤的詞彙

        務必遵守以下規則：
        1. 每個要素需能對應一個明確的系統或規則方向
        2. 避免過於籠統的形容詞（如好玩、刺激、動作、快節奏、挑戰）
        3. 每個要素請使用 2～6 個字，偏向具體設計語意
        {rule_prompts[config["creativity_level"]]}
        """
    try:
        response = structured_llm.invoke(prompt)
        logger.info("Successful to generate topic.")
        return response.model_dump()
    except LangChainException as e:
        logger.error(f"Failed to generate topic: {str(e)}")
        raise ValueError(f"Failed to generate topic: {str(e)}")

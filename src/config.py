import json
import os
import logging
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "data" / "config.json"
logger = logging.getLogger(__name__)

def load_config() -> dict:
    """Load configuration. If not found, create a default config file."""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            config = json.loads(file.read())
            logger.info(f"Loaded configuration from {CONFIG_PATH}")
            return config
    except FileNotFoundError:
        with open(CONFIG_PATH, "w", encoding="utf-8") as file:
            default_config = {
                "provider_map": {
                    "google_genai" : {
                        "label" : "Google GenAI",
                        "api_key_name" : "GOOGLE_API_KEY",
                        "models" : [
                            "gemini-2.5-flash-lite",
                            "gemini-2.5-flash"
                        ]
                    }
                },
                "model_provider": "google_genai",
                "model_name": "gemini-2.5-flash",
                "elements_to_generate": 4,
                "genres_to_generate": 2,
                "creativity_level": 0,
                "genres": [
                    "平台跳躍遊戲", "類銀河戰士惡魔城", "橫向卷軸/清版動作遊戲", "雙搖桿射擊","彈幕射擊","競速遊戲","潛行遊戲","節奏遊戲","地牢/迷宮探索","角色扮演","卡牌構築","即時戰略","戰棋/回合制戰鬥遊戲","經營模擬","塔防遊戲","放置遊戲","益智遊戲","類倖存者遊戲","Roguelike/Roguelite","模擬遊戲"
                ]
            }
            json.dump(default_config, file, ensure_ascii=False, indent=4)
            logger.info(f"Created default configuration file at {CONFIG_PATH}")
            return default_config
        raise FileNotFoundError(f"Configuration file not found at {CONFIG_PATH}")
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        raise Exception(f"Error loading configuration: {e}")

def edit_config(config : dict) -> bool:
    """Edit configuration."""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as file:
            json.dump(config, file, ensure_ascii=False, indent=4)
            logger.info(f"Configuration file updated at {CONFIG_PATH}")
            return True
    except FileNotFoundError:
        logger.error(f"Configuration file not found at {CONFIG_PATH}")
        raise FileNotFoundError(f"Configuration file not found at {CONFIG_PATH}")
    except Exception as e:
        logger.error(f"Error editing configuration: {e}")
        raise Exception(f"Error editing configuration: {e}")
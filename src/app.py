import streamlit as st
import os
import time
import sys
from dotenv import load_dotenv, set_key, find_dotenv
import pyperclip
from generator import ChatModel, generate_topic, generate_elements
from config import load_config, edit_config
import logging

load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s -  [%(name)s]- %(message)s", stream=sys.stdout)

@st.cache_data
def get_cached_config():
    return load_config()

def initialize_session_state():
    """Initialize session state."""
    defaults = {
        "generating" : False,
        "result" : None,
        "generation_mode" : "topic",
        "last_error": None
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def start_generation():
        """Start generating andom game genres and elements."""
        logger.info("Starting topic generation.")
        st.session_state.generating = True
        st.session_state.result = None
        st.session_state.generation_mode = "topic"

def start_elements_generation():
    """Start generating elements only."""
    logger.info("Starting elements regeneration.")
    st.session_state.generating = True
    st.session_state.generation_mode = "elements"

def copy_result():
    """Copy result to clipboard."""
    if not st.session_state.result:
        return
    result_to_copy = f"遊戲玩法：{','.join(st.session_state.result['genres'])} 元素：{','.join(st.session_state.result['elements'])}"
    pyperclip.copy(result_to_copy)
    logger.info("Result copied to clipboard")

@st.dialog("編輯模型設定")
def manage_providers_dialog(config):
    """Manage model providers' infomation(provider, api key name, models)."""
    provider_map = config.get("provider_map", {})
    
    tab1, tab2 = st.tabs(["編輯現有", "新增供應商"])
    
    with tab1:
        if not provider_map:
            st.info("目前無供應商設定")
        else:
            provider_keys = list(provider_map.keys())
            current_p = config.get("model_provider")
            idx = provider_keys.index(current_p) if current_p in provider_keys else 0
            
            selected_key = st.selectbox("選擇要編輯的供應商", provider_keys, index=idx, key="edit_provider_select")
            
            if selected_key:
                provider_data = provider_map[selected_key]
                new_label = st.text_input("顯示名稱", value=provider_data.get("label", ""))
                new_api_key_name = st.text_input("API金鑰環境變數名稱", value=provider_data.get("api_key_name", ""), help="請輸入API金鑰在環境變數中的名稱，名稱請遵循模型供應商的規範。")
                models = provider_data.get("models", [])
                models_text = st.text_area("模型列表", value="\n".join(models), height=100, help="一行輸入一個模型名稱。如：\nmodel-1\nmodel-2\model-3")
                
                st.caption(f"設定 {new_api_key_name} 的值")
                current_api_val = os.getenv(new_api_key_name, "") if new_api_key_name else ""
                new_api_val = st.text_input("API Key", value=current_api_val, type="password")
                
                col1, col2 = st.columns(2)
                if col1.button("儲存變更", type="primary", use_container_width=True):
                    logger.info(f"Updated provider: {selected_key}")
                    provider_data["label"] = new_label
                    provider_data["api_key_name"] = new_api_key_name
                    provider_data["models"] = [m.strip() for m in models_text.split("\n") if m.strip()]
                    
                    if new_api_key_name:
                        env_file = find_dotenv() or ".env"
                        set_key(env_file, new_api_key_name, new_api_val)
                        os.environ[new_api_key_name] = new_api_val
                    
                    edit_config(config)
                    get_cached_config.clear()
                    st.rerun()
                
                if col2.button("刪除供應商", type="secondary", use_container_width=True):
                    logger.info(f"Deleted provider: {selected_key}")
                    del provider_map[selected_key]
                    if config.get("model_provider") == selected_key:
                         config["model_provider"] = list(provider_map.keys())[0] if provider_map else ""
                    edit_config(config)
                    get_cached_config.clear()
                    st.rerun()
    # Add new provider tab
    with tab2:
        new_id = st.text_input("模型供應商", key="new_id")
        new_lbl = st.text_input("顯示名稱", key="new_lbl")
        new_key_name = st.text_input("API Key環境變數名稱", key="new_key_name", help="請輸入API金鑰在環境變數中的名稱，名稱請遵循模型供應商的規範。")
        new_models_txt = st.text_area("模型列表", key="new_models_txt", help="一行輸入一個模型名稱。如：\nmodel-1\nmodel-2\model-3")
        
        if st.button("新增", type="primary"):
            if new_id and new_lbl and new_key_name and new_models_txt:
                logger.info(f"Added new provider: {new_id}")
                provider_map[new_id] = {"label": new_lbl, "api_key_name": new_key_name, "models": [m.strip() for m in new_models_txt.split("\n") if m.strip()]}
                edit_config(config)
                get_cached_config.clear()
                st.rerun()

def main():
    # Initialize app
    st.set_page_config(page_title="隨機遊戲主題與元素生成器", page_icon="")
    st.title("隨機遊戲主題與元素生成器")
    initialize_session_state()
    
    # Load latest config and create chat model
    config = get_cached_config()
    chat_model = ChatModel(config=config)

    # Setting sidebar.
    with st.sidebar:
        st.header("參數設定")
        # Model settings
        provider_map = config.get("provider_map", {})
        current_provider = config.get("model_provider", "google_genai")
        if current_provider not in provider_map and provider_map:
            current_provider = list(provider_map.keys())[0]
        provider_keys = list(provider_map.keys())
        selected_provider = st.selectbox("模型供應者", provider_keys, index=provider_keys.index(current_provider) if current_provider in provider_keys else 0, format_func=lambda x: provider_map[x]["label"])
        available_models = provider_map[selected_provider]["models"]
        current_model_config = config.get("model_name", available_models[0])
        model_index = 0
        if current_model_config in available_models:
            model_index = available_models.index(current_model_config)
        selected_model = st.selectbox("模型名稱", available_models, index=model_index)
        
        if st.button("編輯模型設定", use_container_width=True):
            manage_providers_dialog(config)

        # Generation settings
        genres_to_generate = st.number_input("生成核心玩法數量", min_value=1, max_value=len(config["genres"]), value=config.get("genres_to_generate", 2))
        elements_to_generate = st.number_input("生成要素數量", min_value=1, value=config.get("elements_to_generate", 4))
        creativity_level = st.slider("創意程度", min_value=0, max_value=3, value=config.get("creativity_level", 0))
        current_genres = config.get("genres", [])
        with st.expander(f"編輯遊戲核心玩法"):
            genres_text = st.text_area(
                "遊戲核心玩法",
                value="\n".join(current_genres),
                height=240,
                help="一行輸入一個遊戲類型。"
            )
        
        new_genres = [genre.strip() for genre in genres_text.split("\n") if genre.strip()]
        if not new_genres:
            st.error("請至少輸入一個遊戲類型。")

        has_changes = (
            selected_provider != config.get("model_provider") or
            selected_model != config.get("model_name") or
            genres_to_generate != config.get("genres_to_generate") or
            elements_to_generate != config.get("elements_to_generate") or
            creativity_level != config.get("creativity_level") or
            new_genres != current_genres
        )

        save_config_button = st.button("儲存設定", type="primary", disabled=not has_changes)

        if save_config_button:
            config["model_provider"] = selected_provider
            config["model_name"] = selected_model
            config["genres_to_generate"] = genres_to_generate
            config["elements_to_generate"] = elements_to_generate
            config["creativity_level"] = creativity_level
            config["genres"] = new_genres
            edit_config(config)
            get_cached_config.clear()
            logger.info(f"Configuration edited - Model: {selected_model} ({selected_provider}), Genres: {genres_to_generate}, Elements: {elements_to_generate}, Creativity: {creativity_level}")
            st.success("設定已儲存")
            st.rerun()
    # Main scene
    

    st.markdown("隨機生成不同的遊戲組合，並根據組合提供隨機的遊戲設計要素建議。")
    
    # 顯示上一次執行發生的錯誤（如果有的話）
    if st.session_state.last_error:
        st.error(st.session_state.last_error)
        st.session_state.last_error = None

    st.button(
        "生成隨機遊戲主題與要素", 
        type="primary",
        use_container_width=True,
        disabled=st.session_state.generating,
        on_click=start_generation
    )
    # Generation's result UI.
    if st.session_state.result:
        result = st.session_state.result
        st.divider()
        st.subheader("核心玩法：")
        st.info("+".join(result["genres"]))
        st.divider()
        st.subheader("要素：")
        elements = result.get("elements", [])
        cols = st.columns(min(len(elements), 4))
        for i, keyword in enumerate(elements):
            with cols[i % 4]:
                st.success(f"{i + 1}. {keyword}")
        button_col1, button_col2, button_col3 = st.columns([1, 1, 1])
        with button_col1:
            st.button("重新生成要素", type="primary", on_click=start_elements_generation, disabled=st.session_state.generating, use_container_width=True)
        with button_col2:
            st.button("複製結果", type="primary", on_click=copy_result, disabled=st.session_state.generating, use_container_width=True)
        with button_col3:
            st.button("清除結果", type="primary", on_click=lambda: [st.session_state.update(result=None), logger.info("Result cleared")], disabled=st.session_state.generating, use_container_width=True)

    if st.session_state.generating:
        with st.spinner("生成中..."):
            start_time = time.time()
            try:
                # Generate game elements only.
                if st.session_state.generation_mode == "elements":
                    if st.session_state.result and "genres" in st.session_state.result:
                        logger.info(f"Regenerating elements for genres: {st.session_state.result['genres']}")
                        elements_data = generate_elements(chat_model, st.session_state.result["genres"])
                        st.session_state.result["elements"] = elements_data["elements"]
                        logger.info(f"Elements regeneration completed in {time.time() - start_time:.2f}s")
                    else:
                        raise Exception("無法取得目前的遊戲玩法")
                # Generate both game play topic and elements.
                else:
                    logger.info("Generating new topic and elements")
                    st.session_state.result = generate_topic(chat_model)
                    logger.info(f"Topic generation completed in {time.time() - start_time:.2f}s")
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"Generation failed after {duration:.2f}s: {str(e)}")
                # 將錯誤存入 state，以便在 rerun 後顯示，並移除 raise 以避免中斷 rerun 流程
                st.session_state.last_error = f"生成失敗: {str(e)}"
            finally:
                st.session_state.generating = False
                st.rerun()

if __name__ == "__main__":
    main()
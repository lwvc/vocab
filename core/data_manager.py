import json
import os
import streamlit as st

from config.settings import VOCAB_FILE, GROUP_TIPS_FILE, PROGRESS_FILE


@st.cache_data
def load_vocab_data():
    """
    讀取單字資料庫。
    格式：{ "字首/字尾名稱": { "單字": {"meaning": "中文", "examples": "例句"} } }
    新增一個字首/字尾群組，只要在 vocab_data.json 裡多加一個 key 即可，
    不需要修改任何程式碼。
    """
    if not os.path.exists(VOCAB_FILE):
        st.error(f"找不到 {VOCAB_FILE} 檔案！請確認檔案存在於同一目錄下。")
        return {}
    try:
        with open(VOCAB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        st.error(f"{VOCAB_FILE} 格式錯誤，請檢查 JSON 語法：{e}")
        return {}


@st.cache_data
def load_group_tips():
    """
    讀取每個字首/字尾群組的說明提示（選填檔案）。
    格式：{ "字首/字尾名稱": {"tip": "說明文字", "color": "#選填色碼"} }
    沒有這個檔案，或某個群組沒有設定 tip，程式仍會正常運作，只是不顯示提示。
    """
    if not os.path.exists(GROUP_TIPS_FILE):
        return {}
    try:
        with open(GROUP_TIPS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_progress(progress_data):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress_data, f, ensure_ascii=False, indent=4)


def init_session_state():
    default_states = {
        "progress": load_progress(),
        "test_active": False,
        "test_results": None,
        "test_questions": [],
        "last_clicked": None,
        "test_type": None,
        "test_q_index": 0,
        "test_answers": {},
        "answered_current": False,
        "review_words": [],
        "review_index": 0,
        "review_show_answer": False,
        "autoplay": False,
    }
    for key, val in default_states.items():
        if key not in st.session_state:
            st.session_state[key] = val

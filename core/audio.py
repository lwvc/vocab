import base64
from io import BytesIO

import streamlit as st
from gtts import gTTS


@st.cache_data(show_spinner=False)
def get_audio_b64(text: str, lang: str = "en"):
    """
    產生語音並轉成 base64。
    加上 st.cache_data：同樣的文字/語言只會呼叫一次 gTTS，
    避免每次 rerun 都重新打 TTS API（原本的 bug：沒有快取，會一直重打）。
    網路異常時回傳 None，呼叫端要檢查並顯示警告，而不是讓整頁當掉。
    """
    try:
        tts = gTTS(text=text, lang=lang)
        fp = BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return base64.b64encode(fp.read()).decode()
    except Exception:
        return None


def generate_audio_html(text: str, autoplay: bool = True, lang: str = "en", element_id: str = None):
    """回傳一段 <audio> HTML；若語音產生失敗，回傳提示文字而不是讓程式出錯。"""
    b64 = get_audio_b64(text, lang)
    if b64 is None:
        return "⚠️ 語音載入失敗，請檢查網路連線"
    auto_str = "autoplay" if autoplay else ""
    audio_id = element_id or f"audio_{lang}_{text}"
    return (
        f'<audio id="{audio_id}" controls {auto_str} '
        f'style="height: 40px; width: 100%;" '
        f'src="data:audio/mp3;base64,{b64}"></audio>'
    )

import random
import base64
import streamlit as st

from config.settings import (
    AUTOPLAY_GAP_AFTER_ENGLISH,
    AUTOPLAY_GAP_BETWEEN_REPEATS,
    AUTOPLAY_GAP_BEFORE_NEXT,
    AUTOPLAY_REPEAT_COUNT,
)
from core.audio import generate_audio_html
from core.keyboard import bind_review_keyboard_controls

def render_review_tab(vocab_data: dict):
    st.subheader("🗂️ 翻轉字卡複習")

    all_groups = list(vocab_data.keys())
    col_filter1, col_filter2 = st.columns(2)
    with col_filter1:
        rev_groups = st.multiselect("過濾字首/字尾：", all_groups, default=all_groups, key="rev_group")
    with col_filter2:
        rev_status = st.multiselect(
            "過濾熟悉程度：", ["熟記", "不太熟", "沒印象", "未標記"], default=["不太熟", "沒印象"], key="rev_status"
        )

    st.session_state.autoplay = st.checkbox(
        "▶️ 啟用自動播放模式（自動翻牌，並依序讀英文與中文）",
        value=st.session_state.autoplay,
    )

    if st.button("生成複習字卡", type="primary"):
        _generate_review_deck(vocab_data, rev_groups, rev_status)

    bind_review_keyboard_controls()

    if not st.session_state.review_words:
        st.info("👆 選擇範圍後點擊「生成複習字卡」開始複習。")
        return

    _render_flashcard()

def _generate_review_deck(vocab_data, rev_groups, rev_status):
    review_list = []
    for group in rev_groups:
        for word, data in vocab_data[group].items():
            status = st.session_state.progress.get(word, "未標記")
            if status in rev_status:
                review_list.append({"word": word, "data": data, "group": group})

    random.shuffle(review_list)
    st.session_state.review_words = review_list
    st.session_state.review_index = 0
    # 如果開啟自動播放，第一張卡片就直接進入兩面顯示的狀態
    st.session_state.review_show_answer = st.session_state.autoplay

    if not review_list:
        st.warning("⚠️ 沒有符合篩選條件的單字！")
    st.rerun()

def _render_flashcard():
    total_words = len(st.session_state.review_words)
    idx = st.session_state.review_index
    current_card = st.session_state.review_words[idx]
    word = current_card["word"]
    data = current_card["data"]

    st.markdown(f"**進度：{idx + 1} / {total_words}**")
    st.progress((idx + 1) / total_words)

    st.markdown(
        f"""
        <div class="flashcard-box">
            <h1 class="flashcard-word">{word}</h1>
        </div>
        <br>
        """,
        unsafe_allow_html=True,
    )

    # --- 顯示實體的英文播放器 (讓使用者隨時可手動點擊) ---
    st.markdown("🔊 **英文發音**")
    st.markdown(generate_audio_html(word, autoplay=False, lang="en", element_id=f"audio_eng_{idx}"), unsafe_allow_html=True)

    if st.session_state.autoplay:
        st.session_state.review_show_answer = True

    if not st.session_state.review_show_answer:
        if st.button("🔄 點擊顯示中文與例句 (或按空白鍵)", use_container_width=True):
            st.session_state.review_show_answer = True
            st.rerun()
        return

    # --- 翻牌後，顯示答案與實體的中文播放器 ---
    st.markdown("---")
    st.success(f"**中文意思**：{data.get('meaning', '')}")
    
    st.markdown("🔊 **中文發音**")
    st.markdown(generate_audio_html(data.get('meaning', ''), autoplay=False, lang="zh-tw", element_id=f"audio_chi_{idx}"), unsafe_allow_html=True)
    
    st.info(f"**例句**：\n\n{data.get('examples', '（無例句）')}")

    col_next1, col_next2 = st.columns(2)
    if col_next1.button("⬆️ 上一個", use_container_width=True, disabled=(idx == 0)):
        st.session_state.review_index -= 1
        st.session_state.review_show_answer = st.session_state.autoplay
        st.rerun()
    if col_next2.button("下一個 ⬇️", use_container_width=True, disabled=(idx == total_words - 1)):
        st.session_state.review_index += 1
        st.session_state.review_show_answer = st.session_state.autoplay
        st.rerun()

    if st.session_state.autoplay:
        _inject_autoplay_script(idx)

def _inject_autoplay_script(idx: int):
    # 確保同一張卡片的腳本不會因為頁面重整而重複觸發
    js_code = f"""
    if (window.currentAutoplayId !== '{idx}') {{
        window.currentAutoplayId = '{idx}';
        (async function() {{
            const sleep = ms => new Promise(r => setTimeout(r, ms));
            await sleep(300); // 確保 audio 元素已載入
            
            const engAudio = document.getElementById('audio_eng_{idx}');
            const chiAudio = document.getElementById('audio_chi_{idx}');
            
            if (!engAudio || !chiAudio) return;
            
            const playAudio = async (audioObj) => {{
                return new Promise((resolve) => {{
                    audioObj.onended = resolve;
                    audioObj.onerror = resolve;
                    const p = audioObj.play();
                    if (p !== undefined) {{
                        p.catch(e => resolve());
                    }} else {{
                        resolve();
                    }}
                }});
            }};

            for (let i = 0; i < {AUTOPLAY_REPEAT_COUNT}; i++) {{
                await playAudio(engAudio);
                await sleep({AUTOPLAY_GAP_AFTER_ENGLISH * 1000});
                await playAudio(chiAudio);
                if (i < {AUTOPLAY_REPEAT_COUNT} - 1) await sleep({AUTOPLAY_GAP_BETWEEN_REPEATS * 1000});
            }}

            await sleep({AUTOPLAY_GAP_BEFORE_NEXT * 1000});
            
            let btns = Array.from(document.querySelectorAll('button'));
            let nextBtn = btns.find(b => b.textContent && b.textContent.includes('下一個'));
            if (nextBtn && !nextBtn.disabled) nextBtn.click();
        }})();
    }}
    """
    b64_js = base64.b64encode(js_code.encode("utf-8")).decode("utf-8")
    st.markdown(
        f'<img src="dummy.jpg" onerror="try {{ const s = document.createElement(\'script\'); s.text = decodeURIComponent(escape(atob(\'{b64_js}\'))); document.body.appendChild(s); }} catch(e) {{}}" style="display:none;">',
        unsafe_allow_html=True
    )
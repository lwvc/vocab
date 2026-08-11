import random
import re
import time

import streamlit as st

from config.theme import PRIMARY_COLOR
from config.settings import STATUS_OPTIONS_WITH_UNMARKED
from core.audio import generate_audio_html
from core.data_manager import save_progress


def render_testing_tab(vocab_data: dict):
    st.subheader("📝 驗收測驗專區")

    if not st.session_state.test_active and st.session_state.test_results is None:
        _render_test_setup(vocab_data)
    elif st.session_state.test_active:
        if st.session_state.test_type == "fill":
            _render_fill_test()
        else:
            _render_meaning_test()
    elif st.session_state.test_results is not None:
        _render_test_results()


def _render_test_setup(vocab_data):
    all_themes = list(vocab_data.keys())
    
    col_t, col_g = st.columns(2)
    with col_t:
        # 第一層：選擇測驗的主題範圍
        selected_themes = st.multiselect("1. 選擇主題範圍：", all_themes, default=all_themes)
        
    # 根據勾選的主題，組合出第二層的字首選單
    available_groups = []
    for t in selected_themes:
        available_groups.extend(list(vocab_data[t].keys()))
        
    with col_g:
        selected_groups = st.multiselect("2. 選擇測驗字首字尾：", available_groups, default=available_groups)
        
    selected_statuses = st.multiselect(
        "3. 選擇熟練度篩選：", STATUS_OPTIONS_WITH_UNMARKED, default=["沒印象", "未標記"]
    )
    test_type = st.radio("4. 選擇測驗模式：", ["📝 填空測驗", "🎧 聽力與字義測驗"])

    if st.button("🚀 開始測驗", type="primary"):
        questions = _build_questions(vocab_data, selected_themes, selected_groups, selected_statuses, test_type)
        if questions:
            random.shuffle(questions)
            st.session_state.test_questions = questions
            st.session_state.test_type = "fill" if "填空" in test_type else "meaning"
            st.session_state.test_q_index = 0
            st.session_state.test_answers = {}
            
            # 初始化測驗狀態變數
            st.session_state.test_q_start_time = time.time()
            st.session_state.answered_current = False
            st.session_state.user_selected_opt = None
            
            st.session_state.test_active = True
            st.rerun()
        else:
            st.warning("⚠️ 沒有符合篩選條件的單字！")


def _build_questions(vocab_data, selected_themes, selected_groups, selected_statuses, test_type):
    questions = []
    # 遍歷主題與字首以建立題庫
    for theme in selected_themes:
        for group in selected_groups:
            # 確保該字首屬於當前遍歷的主題內
            if group in vocab_data[theme]:
                group_words = vocab_data[theme][group]
                for word, word_data in group_words.items():
                    if st.session_state.progress.get(word, "未標記") not in selected_statuses:
                        continue

                    if "填空測驗" in test_type:
                        questions.append(_build_fill_question(word, word_data))
                    else:
                        meaning_q = _build_meaning_question(word, word_data, group_words)
                        if meaning_q:
                            questions.append(meaning_q)
    return questions


def _build_fill_question(word, word_data):
    examples = word_data.get("examples", "")
    parts = examples.split("\n")
    eng_sent = parts[0] if len(parts) > 0 else examples
    chi_sent = parts[1] if len(parts) > 1 else ""

    whole_word_pattern = re.compile(r"\b" + re.escape(word) + r"\w*", re.IGNORECASE)
    if whole_word_pattern.search(eng_sent):
        masked_sent = whole_word_pattern.sub("________", eng_sent)
    else:
        stem = word[:4] if len(word) >= 4 else word
        masked_sent = re.compile(re.escape(stem) + r"\w*", re.IGNORECASE).sub("________", eng_sent)

    return {"word": word, "type": "fill", "eng": masked_sent, "chi": chi_sent}


def _build_meaning_question(word, word_data, group_words):
    other_words = [w for w in group_words.keys() if w != word]
    if not other_words:
        return None
    distractors = random.sample(other_words, min(4, len(other_words)))
    options = [word_data.get("meaning", "")] + [group_words[dw].get("meaning", "") for dw in distractors]
    random.shuffle(options)
    return {"word": word, "type": "meaning", "options": options, "answer": word_data.get("meaning", "")}


def _render_fill_test():
    if st.button("🚫 放棄交卷"):
        st.session_state.test_active = False
        st.session_state.test_results = None
        st.rerun()

    with st.form("test_form_fill"):
        user_answers = {}
        for i, q in enumerate(st.session_state.test_questions):
            st.markdown(f"**Q{i + 1}. {q['eng']}**")
            if q["chi"]:
                st.caption(q["chi"])
            user_answers[q["word"]] = st.text_input("✍️ 填寫：", key=f"q_{i}")
            st.divider()

        if st.form_submit_button("✅ 送出批改"):
            results = {}
            for q in st.session_state.test_questions:
                is_correct = user_answers.get(q["word"], "").strip().lower() == q["word"].lower()
                results[q["word"]] = is_correct
                if not is_correct:
                    st.session_state.progress[q["word"]] = "沒印象"
            save_progress(st.session_state.progress)
            st.session_state.test_results = results
            st.session_state.test_active = False
            st.rerun()


def _render_meaning_test():
    if st.button("🚫 放棄交卷"):
        st.session_state.test_active = False
        st.session_state.test_results = None
        st.rerun()

    q_idx = st.session_state.test_q_index
    if q_idx >= len(st.session_state.test_questions):
        return

    q = st.session_state.test_questions[q_idx]
    
    st.markdown(f"### Q{q_idx + 1} / {len(st.session_state.test_questions)}")
    st.markdown(f"<h1 style='color:{PRIMARY_COLOR}; text-align:center;'>{q['word']}</h1>", unsafe_allow_html=True)
    st.markdown(
        generate_audio_html(q["word"], autoplay=not st.session_state.answered_current), unsafe_allow_html=True
    )
    st.markdown("---")
    
    # 計算倒數計時
    elapsed = time.time() - st.session_state.get("test_q_start_time", time.time())
    remaining = max(0, int(10 - elapsed))
    
    # 若超時且尚未作答，自動判定為錯誤
    if not st.session_state.answered_current and remaining == 0:
        st.session_state.answered_current = True
        st.session_state.user_selected_opt = None  
        st.session_state.test_answers[q["word"]] = False
        st.rerun()

    if not st.session_state.answered_current:
        st.markdown(f"<h4 style='text-align:center; color:#e67e22;'>⏳ 剩餘作答時間：<b>{remaining} 秒</b></h4>", unsafe_allow_html=True)
        st.progress(remaining / 10.0)

    # 顯示選項按鈕
    for opt_idx, opt in enumerate(q["options"]):
        is_correct_ans = (opt == q["answer"])
        
        btn_type = "secondary"
        # 作答後，正確答案標示為主色
        if st.session_state.answered_current and is_correct_ans:
            btn_type = "primary" 
        
        if st.button(opt, key=f"opt_{q_idx}_{opt_idx}", use_container_width=True, type=btn_type):
            if not st.session_state.answered_current:
                st.session_state.answered_current = True
                st.session_state.user_selected_opt = opt
                
                is_correct = (opt == q["answer"])
                st.session_state.test_answers[q["word"]] = is_correct
                st.rerun()

    # 顯示作答結果與「下一題」按鈕
    if st.session_state.answered_current:
        if st.session_state.user_selected_opt is None:
            st.warning("⏰ 時間到！")
        elif st.session_state.user_selected_opt == q["answer"]:
            st.success("✅ 答對了！")
        else:
            st.error(f"❌ 答錯了！")
            
        if st.button("👉 按下一題", use_container_width=True):
            st.session_state.test_q_index += 1
            st.session_state.test_q_start_time = time.time()
            st.session_state.answered_current = False
            st.session_state.user_selected_opt = None
            
            # 若所有題目已測驗完畢
            if st.session_state.test_q_index >= len(st.session_state.test_questions):
                for w, correct in st.session_state.test_answers.items():
                    if not correct:
                        st.session_state.progress[w] = "沒印象"
                save_progress(st.session_state.progress)
                
                st.session_state.test_active = False
                st.session_state.test_results = st.session_state.test_answers
            st.rerun()
    else:
        # 每秒刷新頁面以更新倒數計時器
        time.sleep(1)
        st.rerun()


def _render_test_results():
    correct_count = sum(1 for v in st.session_state.test_results.values() if v)
    st.success(f"🎉 測驗完成！分數：**{correct_count} / {len(st.session_state.test_results)}**")
    if st.button("🔄 返回測驗設定"):
        st.session_state.test_results = None
        st.rerun()
import streamlit as st

from config.theme import CUSTOM_CSS
from core.data_manager import init_session_state, load_vocab_data, load_group_tips
from tabs.learning_tab import render_learning_tab
# from tabs.review_tab import render_review_tab
from tabs.testing_tab import render_testing_tab

st.set_page_config(page_title="多益字根字首心智圖", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def main():
    st.title("🎯 多益單字心智圖")

    vocab_data = load_vocab_data()
    if not vocab_data:
        st.stop()
    group_tips = load_group_tips()

    init_session_state()

    tab1, tab3 = st.tabs(["📖 學習專區", "📝 測驗專區"])
    with tab1:
        render_learning_tab(vocab_data, group_tips)
    # with tab2:
    #     render_review_tab(vocab_data)
    with tab3:
        render_testing_tab(vocab_data)


if __name__ == "__main__":
    main()
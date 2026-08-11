import streamlit as st
from streamlit_agraph import agraph, Node, Edge, Config

# 引入 get_graph_node_color
from config.theme import DEFAULT_NODE_COLOR, STATUS_COLORS, get_group_color, get_graph_node_color
from core.audio import generate_audio_html
from core.data_manager import save_progress


def render_learning_tab(vocab_data: dict, group_tips: dict):
    # 抓取第一層：所有主題
    themes = list(vocab_data.keys())

    col1, col2 = st.columns([1.5, 1])
    with col1:
        st.subheader("🕸️ 互動式字源心智圖")
        
        # 建立兩欄式的下拉選單
        col_t, col_g = st.columns(2)
        with col_t:
            selected_theme = st.selectbox("📚 選擇主題分類：", themes, key="learn_theme")
            
        # 抓取第二層：根據選擇的主題，抓取底下的字根字首
        group_names = list(vocab_data[selected_theme].keys())
        with col_g:
            selected_group = st.selectbox("📂 選擇要學習的字根字首：", group_names, key="learn_group")

        center_label = selected_group.replace(" (", "\n(")
        center_color_hex = get_group_color(selected_group, group_names, group_tips)

        # 中心節點套用 get_graph_node_color
        nodes = [
            Node(
                id=selected_group,
                label=center_label,
                color=get_graph_node_color(center_color_hex),
                shape="box",
                font={"size": 20, "color": "#3A3F44"},
            )
        ]
        edges = []

        # 讀取指定主題底下的指定字首單字
        for word in vocab_data[selected_theme][selected_group]:
            word_status = st.session_state.progress.get(word)
            base_node_color = STATUS_COLORS.get(word_status, DEFAULT_NODE_COLOR)
            
            # 單字節點同樣套用 get_graph_node_color
            nodes.append(
                Node(
                    id=word, 
                    label=word, 
                    color=get_graph_node_color(base_node_color), 
                    shape="ellipse", 
                    font={"size": 16, "color": "#3A3F44"}
                )
            )
            edges.append(Edge(source=selected_group, target=word))

        config = Config(width="100%", height=700, directed=False, physics=True, hierarchical=False)
        clicked_node = agraph(nodes=nodes, edges=edges, config=config)

    with col2:
        # 將所選主題的資料層 (vocab_data[selected_theme]) 傳入右側面板
        _render_detail_panel(vocab_data[selected_theme], selected_group, center_color_hex, group_tips, clicked_node)


def _render_detail_panel(theme_data, selected_group, center_color, group_tips, clicked_node):
    st.subheader("📝 單字深度解析與發音")

    if not clicked_node:
        st.warning("👈 請在左側心智圖點擊任一單字節點開始學習！")
        return

    if clicked_node == selected_group:
        tip = group_tips.get(selected_group, {}).get("tip", "")
        tip_text = f"\n\n{tip}" if tip else ""
        st.info(f"💡 核心概念：**{selected_group}**{tip_text}\n\n👆 **請點擊心智圖上的單字來查看詳細解析。**")
        return

    # 改從傳入的 theme_data 中抓取單字資訊
    word_info = theme_data[selected_group].get(clicked_node, {})
    if not word_info:
        return

    st.markdown(f"<h2 style='color:{center_color}; margin-bottom: 0px;'>{clicked_node}</h2>", unsafe_allow_html=True)
    st.markdown(f"**{word_info.get('meaning', '')}**")

    autoplay_audio = clicked_node != st.session_state.last_clicked
    st.session_state.last_clicked = clicked_node
    st.markdown(generate_audio_html(clicked_node, autoplay=autoplay_audio), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("🎯 **記憶熟練度**")

    def set_status(status):
        st.session_state.progress[clicked_node] = status
        save_progress(st.session_state.progress)

    btn_col1, btn_col2, btn_col3 = st.columns(3)
    if btn_col1.button("🟢 熟記", use_container_width=True, key="btn_learn_1"):
        set_status("熟記")
        st.rerun()
    if btn_col2.button("🟡 不太熟", use_container_width=True, key="btn_learn_2"):
        set_status("不太熟")
        st.rerun()
    if btn_col3.button("🔴 沒印象", use_container_width=True, key="btn_learn_3"):
        set_status("沒印象")
        st.rerun()

    st.markdown("---")
    
    if 'etymology' in word_info:
        etymology_text = _format_multiline_text(word_info.get('etymology', ''))
        st.markdown(f"🧩 **字源拆解**：\n> {etymology_text}")

    if 'usage' in word_info:
        usage_text = _format_multiline_text(word_info.get('usage', ''))
        st.markdown(f"💼 **商務用法**：\n{usage_text}")

    if 'collocations' in word_info:
        st.markdown("📌 **常見搭配與實用片語**：")
        st.markdown(_format_multiline_text(word_info.get('collocations', '')))

    if 'extensions' in word_info:
        st.markdown("🔗 **延伸單字**：")
        extensions = word_info.get('extensions', '')
        if extensions and extensions != "無":
            st.markdown(_format_multiline_text(extensions))
        else:
            st.markdown("*(無特別延伸字)*")
            
    st.markdown("📖 **來源原句 / 例句**：")
    st.info(_format_multiline_text(word_info.get("examples", "（無例句）")))


def _format_multiline_text(text: str) -> str:
    return text.replace("\\n", "\n").replace("\n", "\n\n")
# ==========================================
# 主題與色彩設定
# 想換主題色 / 調色盤，只需要改這個檔案，其他程式碼不用動
# ==========================================

# 主題色：灰藍色
PRIMARY_COLOR = "#7C93AC"      # 主色（灰藍）
PRIMARY_COLOR_DARK = "#5E7690"  # 主色深色（hover / active）
TEXT_COLOR = "#3A3F44"
BACKGROUND_COLOR = "#FFFFFF"
SURFACE_COLOR = "#F4F7FA"
NODE_BORDER_COLOR = "#5E7690"

# 馬卡龍色系調色盤，用於字首/字尾中心節點，會依序自動輪流分配
# 想新增顏色只要往這個 list 加色碼即可
MACARON_PALETTE = [
    "#F7C6C7",  # 馬卡龍粉
    "#FFDAC1",  # 馬卡龍橘
    "#FFF1B8",  # 馬卡龍黃
    "#C7EFCF",  # 馬卡龍綠
    "#B5EAD7",  # 馬卡龍薄荷
    "#C7CEEA",  # 馬卡龍紫藍
    "#E2C2E9",  # 馬卡龍紫
    "#F4D9D0",  # 馬卡龍杏
]

# 單字節點沒被分類（無記憶狀態）時的預設顏色
DEFAULT_NODE_COLOR = "#90BCEB"  # 柔和灰藍

# 熟練度狀態顏色
STATUS_COLORS = {
    "熟記": "#68CE68", 
    "不太熟": "#EDBB5F",  
    "沒印象": "#E08292",  
}

CUSTOM_CSS = f"""
<style>
:root {{
    --primary-color: {PRIMARY_COLOR} !important;
    --text-color: {TEXT_COLOR} !important;
    --background-color: {BACKGROUND_COLOR} !important;
}}
div[data-baseweb="checkbox"] input:checked + div,
span[data-baseweb="checkbox"] input:checked + div,
div[data-baseweb="checkbox"] div[aria-checked="true"] {{
    background-color: {PRIMARY_COLOR} !important;
    border-color: {PRIMARY_COLOR} !important;
}}
span[data-baseweb="tag"], div[data-baseweb="tag"] {{
    background-color: {PRIMARY_COLOR} !important;
    color: white !important;
}}
span[data-baseweb="tag"] span, div[data-baseweb="tag"] span {{
    color: white !important;
}}
div[data-baseweb="radio"] input:checked + div {{
    background-color: {PRIMARY_COLOR} !important;
    border-color: {PRIMARY_COLOR} !important;
}}
div[data-baseweb="radio"] div[aria-checked="true"] div {{
    background-color: {PRIMARY_COLOR} !important;
}}
button[kind="primary"], div.stButton > button[kind="primary"] {{
    background-color: {PRIMARY_COLOR} !important;
    border-color: {PRIMARY_COLOR} !important;
    color: white !important;
}}
button[kind="primary"]:hover, div.stButton > button[kind="primary"]:hover {{
    background-color: {PRIMARY_COLOR_DARK} !important;
    border-color: {PRIMARY_COLOR_DARK} !important;
}}
.flashcard-box {{
    background-color: #F4F7FA;
    padding: 40px;
    border-radius: 16px;
    text-align: center;
    box-shadow: 2px 2px 10px rgba(124,147,172,0.15);
}}
.flashcard-word {{
    font-size: 50px;
    color: {TEXT_COLOR};
    margin: 0;
}}
</style>
"""

def get_group_color(group_name: str, group_names_in_order: list, overrides: dict = None) -> str:
    if overrides and group_name in overrides and overrides[group_name].get("color"):
        return overrides[group_name]["color"]
    if group_name not in group_names_in_order:
        return MACARON_PALETTE[0]
    idx = group_names_in_order.index(group_name) % len(MACARON_PALETTE)
    return MACARON_PALETTE[idx]


def get_graph_node_color(base_color: str) -> dict:
    """
    產生 vis-network 支援的完整顏色設定字典，
    明確指定 background, border, highlight 與 hover 的狀態顏色，
    避免被 iframe 內的預設樣式覆蓋。
    """
    return {
        "background": base_color,
        "border": base_color,
        "highlight": {
            "background": base_color,
            "border": "#3A3F44"
        },
        "hover": {
            "background": base_color,
            "border": "#3A3F44"
        }
    }

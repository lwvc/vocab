# ==========================================
# 檔案路徑與其他常數設定
# ==========================================

VOCAB_FILE = "vocab_data.json"     # 單字資料庫（字首/字尾 -> 單字 -> 中文/例句）
GROUP_TIPS_FILE = "group_tips.json"  # 每個字首/字尾群組的說明小提示（選填）
PROGRESS_FILE = "progress.json"    # 使用者學習進度記錄

STATUS_OPTIONS = ["熟記", "不太熟", "沒印象"]
STATUS_OPTIONS_WITH_UNMARKED = STATUS_OPTIONS + ["未標記"]

# 複習字卡自動播放的節奏設定（秒）
AUTOPLAY_GAP_AFTER_ENGLISH = 1     # 念完英文後停頓
AUTOPLAY_GAP_BETWEEN_REPEATS = 1   # 兩次重複之間停頓
AUTOPLAY_GAP_BEFORE_NEXT = 2       # 全部念完後，換下一張前停頓
AUTOPLAY_REPEAT_COUNT = 2          # 英文/中文重複次數

# 社交媒體反詐騙 Skill（Muse 專用）

## 安裝到 Muse
1. 解壓 ZIP，將 `anti_scam_social_media` 資料夾放至 `~/workspace/custom-skills/`。
2. 請 Muse 搜尋 `anti_scam_social_media`，驗證已找到技能。
3. 請 Muse 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`。全部 PASS 才算安裝完成。
4. 首次安裝由用戶決定掃描渠道、頻率、通知門檻、安靜時段、動作權限及排除名單。未選擇頻率，不開啟自動掃描。

Muse App 沒有 Skills 分頁。已連接服務在 Settings > Connectors 查看；自訂 Skill 須向 Muse 查詢。

## 結構
- `SKILL.md`：Muse 核心指令
- `skill.yaml`：Muse 技能描述
- `references/`：需要時才閱讀的詳細資料
- `scripts/scam_check.py`：本地查核器
- `scripts/self_test.py`：安裝後自我測試

## 主動防騙
在收到新訊息後掃描。支援事件的渠道即時觸發；只支援讀取的渠道按用戶選擇的頻率輪詢。沒有連接或沒有權限的渠道無法掃描。

通知門檻：35 分以下不主動通知；35 至 59 分通知；60 分或以上即時提醒。

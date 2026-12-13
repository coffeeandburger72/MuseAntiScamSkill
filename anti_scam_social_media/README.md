# 社交媒體反詐騙 Skill（Muse 專用）

## 安裝到 Muse
1. 解壓 ZIP，將 `anti_scam_social_media` 資料夾放至 `~/workspace/custom-skills/`。
2. 叫 Muse 搜尋 `anti_scam_social_media`，驗證搵到技能。
3. 叫 Muse 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`。全部 PASS 先算安裝完成。
4. 首次安裝由用戶決定掃描渠道、頻率、通知門檻、安靜時段、動作權限同排除名單。未揀頻率唔開自動掃描。

Muse App 冇 Skills 分頁。已連接服務喺 Settings > Connectors 睇；自訂 Skill 要問 Muse 查。

## 結構
- `SKILL.md`：Muse 核心指令
- `skill.yaml`：Muse 技能描述
- `references/`：需要時先讀嘅詳細資料
- `scripts/scam_check.py`：本地查核器
- `scripts/self_test.py`：安裝後自我測試

## 主動防騙
收到新訊息後掃描。支援事件嘅渠道即時觸發；只支援讀取嘅渠道按用戶揀選頻率輪詢。冇連接或冇權限嘅渠道掃唔到。

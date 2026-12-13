# MuseAntiScamSkill

社交媒體反詐騙 Skill，Muse 專用。

這不是口號清單，而是可以實際查核的工具：輸入可疑訊息、帳戶或連結後，系統會抽取域名、電話及收款資料，逐項計分並列出證據。經用戶授權後，也可以掃描 Muse 已連接渠道的新訊息，只有中風險以上才通知，低風險保持安靜。

## 安裝
1. 下載本 Repo，將 `anti_scam_social_media` 資料夾放至 `~/workspace/custom-skills/`。
2. 請 Muse 搜尋 `anti_scam_social_media`，驗證安裝。
3. 請 Muse 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`，全部 PASS 才算安裝完成。
4. 首次安裝由用戶決定掃描渠道、頻率、通知門檻、安靜時段、動作權限及排除名單。未選擇頻率，不開啟自動掃描。

## 結構
- `anti_scam_social_media/SKILL.md`：Muse 核心指令
- `anti_scam_social_media/skill.yaml`：技能描述
- `anti_scam_social_media/references/`：查核手冊、最新手法、快速清單
- `anti_scam_social_media/scripts/scam_check.py`：本地查核器，不開啟可疑網頁
- `anti_scam_social_media/scripts/self_test.py`：安裝後自我測試

通知門檻：35 分以下不主動通知；35 至 59 分通知；60 分或以上即時提醒。

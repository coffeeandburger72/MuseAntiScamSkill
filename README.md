# MuseAntiScamSkill

社交媒體反詐騙 Skill，Muse 專用。

唔係口號清單，係真係可以查嘅工具：貼可疑訊息、帳戶或連結，佢會抽取域名、電話、收款資料，逐項計分列證據。經用戶授權後，仲可以掃描 Muse 已連接渠道嘅新訊息，達風險門檻先通知。

## 安裝
1. 下載本 Repo，將 `anti_scam_social_media` 資料夾放至 `~/workspace/custom-skills/`。
2. 叫 Muse 搜尋 `anti_scam_social_media` 驗證安裝。
3. 叫 Muse 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`，全部 PASS 先算安裝完成。
4. 首次安裝由用戶決定掃描渠道、頻率、通知門檻、安靜時段、動作權限同排除名單。未揀頻率唔開自動掃描。

## 結構
- `anti_scam_social_media/SKILL.md`：Muse 核心指令
- `anti_scam_social_media/skill.yaml`：技能描述
- `anti_scam_social_media/references/`：查核手冊、最新手法、快速清單
- `anti_scam_social_media/scripts/scam_check.py`：本地查核器，唔開啟可疑網頁
- `anti_scam_social_media/scripts/self_test.py`：安裝後自我測試

# 社交媒體反詐騙（Muse 專用）

## 用途

- 查核可疑訊息、帳戶、連結、電話及收款資料，列出分數、證據、欠缺資料及下一步。

- 經用戶授權後，掃描 Muse 已連接渠道的新訊息。只有中風險以上才主動通知，低風險保持安靜，避免過多警報影響使用體驗。

## 首次安裝

- 將本資料夾放至 `~/workspace/custom-skills/anti_scam_social_media/`，其中須有 `SKILL.md` 及 `skill.yaml`。

- 用 `muse.skill_search` 搜尋 `anti_scam_social_media` 驗證 Muse 已找到本技能。

- 用 `muse.exec` 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`。

- 測試全部 PASS 才算安裝完成。任何一項 FAIL 都要報告失敗項目，不得聲稱安裝成功。

- 用 `muse.create_options` 逐項問用戶掃描渠道、頻率、通知門檻、安靜時段、動作權限及排除名單。

- 掃描頻率由用戶決定。如開啟自動掃描，預設在新訊息到達時掃描，不作定時輪詢；用戶可改為每小時、每日或停用。未授權開啟時，只保留手動查核。

- 安裝後回報設定摘要。新增渠道時再問用戶，不得自動擴大權限。

- 首次安裝時詢問用戶是否允許渠道定期檢視，預設每星期一次。檢視 Muse 新連接或新支援的訊息渠道、現有渠道權限及觸發方式；發現新渠道時，只提出啟用建議，取得用戶授權後才加入掃描。

## 主動防騙

- 主動防騙是在收到新訊息後自動掃描，不是定期搜尋詐騙手法。

- 支援新訊息事件的渠道在訊息到達後即時掃描。只支援讀取而沒有新訊息事件的渠道，須先向用戶說明限制，並由用戶決定是否改用定時輪詢；不得預設定時掃描。

- 沒有連接或沒有權限的渠道無法掃描。不得假設 Muse 能夠查看用戶與其他人的 WhatsApp 對話。

- 35 分以下不主動通知。35 至 59 分才通知渠道、寄件人、分數、證據及不得進行的下一步；60 分或以上即時提醒。用戶仍可手動查看低風險結果。

- 系統只能在訊息到達後提醒，不保證在用戶點擊之前攔截。

- 通知語言須跟隨用戶常用語言及已保存的語言偏好；不得因來源訊息或系統格式而擅自改用其他語言。

## 查核流程

- 先請用戶暫停。不要點擊連結、掃描二維碼、安裝應用程式、轉帳或提供驗證碼。

- 用 `muse.exec` 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/scam_check.py`，輸入完整訊息及已知帳戶資料。

- 需要域名年齡時加 `--online`。查核器只查 RDAP 及 DNS，不開啟可疑網頁。

- 按 [查核手冊](references/investigation-playbook.md) 核實帳戶、域名、電話、收款人及公司或投資牌照。

- 香港個案建議用戶用警方防騙視伏器查電話、網址、收款帳戶、電郵及平台帳戶。懷疑受騙請致電 18222，已付款即報警及聯絡銀行。

## AI 語意覆核

- AI 語意覆核是攔截未知風險的核心，不得只依賴關鍵字分數。即使初步分數低於 35 分，如語意覆核發現明顯不一致，仍須調高風險並通知。

- 覆核五個層面：寄件人身份（顯示名稱、實際域名、回覆地址）、連結目的地、內容要求（付款、驗證碼、登入、下載、離開原平台）、品牌清單及官方渠道、用戶上下文（是否真的使用該服務、近期交易、預期事件）。

- 時間吻合不是真實證明。假送貨騙案常在用戶真實消費後出現，利用用戶正在等候包裹的心理。收到派送失敗、地址錯誤、清關或補交小額運費訊息時，須核對商戶、訂單編號、物流公司、追蹤編號、預計送達日期及收件地址是否與真實訂單一致。

- 如訊息未提供可核對的訂單或追蹤編號，或編號、商戶、物流公司與用戶近期消費不一致，視為重要警號。不得因用戶剛購物便降低風險。

- 小額收費不是低風險。要求支付少量運費、關稅或手續費，再輸入信用卡資料及一次性密碼，是假送貨騙案的常見流程；出現此組合即調高至高度可疑或極高風險。

- AI 覆核須輸出：初步分數、覆核後分數、調整理由、已核對資料、仍欠資料及安全下一步。證據不足時標示需要核實，不得聲稱安全。

- 用戶上下文只可用於本次查核。未經授權不得讀取其他渠道交易紀錄；需要核對訂單時，先詢問用戶或只使用用戶已授權的資料。

## 誤報控制

- 35 分以下保持安靜，只記錄，不通知用戶。

- 單一警號不通知。例如只是付款失敗或派送延誤，不足以發出警報。

- 必須有組合證據才調高至通知門檻，例如寄件域名不一致，加上要求付款、登入、提供驗證碼或離開官方渠道。

- 先核對用戶上下文。商戶、訂單編號、物流公司及追蹤編號吻合時降低風險；不吻合才提高。

- 分級通知：35 至 59 分為「高度可疑，請核實」；60 分或以上為「極高風險，不要點擊」。

- 用戶標示正常訊息後，AI 記錄寄件人及模式；每星期檢視誤報，建議降低分數、縮窄規則或移除錯誤規則。

- 不自動刪除或封鎖訊息，只提醒用戶核實，避免誤判造成實際損失。

## 判定

- 60 分或以上為極高風險。35 至 59 分為高度可疑。15 至 34 分為需要核實。15 分以下為較低風險，不等於安全。

- 要求驗證碼、屏幕共享、NFC 拍卡、刷單墊支、保證獲利或提款再收費，任何一項出現即停。

- 短暫視像不是身份證明。用原渠道回撥或家人暗號核實。

## 手法更新

- 需要最新手法時先讀 [最新手法](references/latest-tactics-2026-12.md)。

- 分享給家人時才閱讀 [快速清單](references/anti-scam-checklist-zh-hk.md)。

- 手法巡查只更新警號庫，不等於新訊息掃描。

- 品牌官方域名清單由用戶的 AI 逐步建立，只記錄經官方網站、官方應用程式或用戶確認的資料，存入 `references/brand-registry.json`。不得從可疑訊息自動學習品牌域名。

## 規則自動更新

- 首次安裝時詢問用戶是否允許 AI 自動更新本機查核規則。預設每星期更新及檢視誤報一次；用戶可改為每日、每月或停用。未獲授權時，只提出建議，不直接修改。

- 獲授權後，AI 可從新訊息掃描、Threads／Instagram 手法巡查及官方警示中發現新手法，自動加入本機規則，提高攔截敏感度。通知門檻維持 35 分，低風險不主動通知。

- 每條新規則須記錄日期、來源、證據、適用範圍、分數及測試結果，寫入 `references/rule-updates.md`。更新後運行自我測試；測試失敗須還原該次更新。

- AI 須定期檢視誤報。如規則經常命中正常訊息、證據不足或已被新手法取代，應主動向用戶建議降低分數、縮窄適用範圍或移除，並說明理由及影響。

- 用戶可隨時查看、停用或還原任何自動更新規則。品牌官方域名仍只可來自官方網站、官方應用程式或用戶確認，不得從可疑訊息自動學習。

## 私隱與限制

- 不得將完整私人對話寫入長期記憶。只保存詐騙指標及處理結果。

- 不得公開未核實個人資料。不得自動刪除、付款、提供驗證碼或點擊可疑連結。

## Available connectors

- [Muse Mail](/opt/hatch/connectors/muse_mail/CONNECTOR.md) for scanning mail forwarded to Muse when the user authorises it.

- [Gmail](/opt/hatch/connectors/gmail/CONNECTOR.md) for reading new Gmail messages when connected and authorised.

- [Instagram Messages](/opt/hatch/connectors/instagram_messages/CONNECTOR.md) for reading Instagram messages and requests when connected and authorised.

- [Threads Messages](/opt/hatch/connectors/threads_messages/CONNECTOR.md) for reading Threads direct messages when connected and authorised.

- [Messenger](/opt/hatch/connectors/messenger_read/CONNECTOR.md) for reading Messenger messages when connected and authorised.


- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

### When available

- These connectors depend on the user's channel or devices. `muse.connector_search` shows which ones this session has.

- [Muse Mail](/opt/hatch/connectors/muse_mail/CONNECTOR.md) for scanning mail forwarded to Muse when the user authorises it.

- [Gmail](/opt/hatch/connectors/gmail/CONNECTOR.md) for reading new Gmail messages when connected and authorised.

- [Instagram Messages](/opt/hatch/connectors/instagram_messages/CONNECTOR.md) for reading Instagram messages and requests when connected and authorised.

- [Threads Messages](/opt/hatch/connectors/threads_messages/CONNECTOR.md) for reading Threads direct messages when connected and authorised.

- [Messenger](/opt/hatch/connectors/messenger_read/CONNECTOR.md) for reading Messenger messages when connected and authorised.

## Websites

- [反詐騙協調中心](https://www.adcc.gov.hk/zh-hk/statistic.html) for Hong Kong scam trends and official statistics. Verify the latest figures there before quoting them.

- [守網者](https://cyberdefender.hk/) for Hong Kong police anti-scam guidance and the Scameter search route. Verify current tool names and hotlines there before giving instructions.

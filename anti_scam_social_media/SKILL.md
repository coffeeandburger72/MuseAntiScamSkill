# 社交媒體反詐騙（Muse 專用）

## 用途

- 查核可疑訊息、帳戶、連結、電話同收款資料，列分數、證據、欠缺資料同下一步。

- 經用戶授權後，掃描 Muse 已連接渠道嘅新訊息，達風險門檻先通知。

## 首次安裝

- 將本資料夾放喺 `~/workspace/custom-skills/anti_scam_social_media/`，入面要有 `SKILL.md` 同 `skill.yaml`。

- 用 `muse.skill_search` 搜尋 `anti_scam_social_media` 驗證 Muse 搵到本技能。

- 用 `muse.exec` 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/self_test.py`。

- 測試全部 PASS 先算安裝完成。任何一項 FAIL 都要報告失敗項目，唔好聲稱安裝成功。

- 用 `muse.create_options` 逐項問用戶掃描渠道、頻率、通知門檻、安靜時段、動作權限同排除名單。

- 掃描頻率由用戶決定。未揀頻率就唔好開啟自動掃描，只保留手動查核。

- 安裝後回報設定摘要。新增渠道時再問用戶，唔好自動擴大權限。

## 主動防騙

- 主動防騙係收到新訊息後自動掃描，唔係定期搜尋詐騙手法。

- 支援新訊息事件嘅渠道到達即掃。只支援讀取嘅渠道按用戶揀選頻率用 `cron.add` 輪詢，只掃上次水位後嘅新訊息。

- 冇連接或冇權限嘅渠道掃唔到。唔好假設 Muse 睇得到用戶同其他人嘅 WhatsApp 對話。

- 低分訊息保持安靜。達門檻先通知渠道、寄件人、分數、證據同唔好做嘅下一步。

- 系統只能喺訊息到達後提醒，唔保證喺用戶點擊之前攔截。

## 查核流程

- 先叫用戶停一停。唔好撳連結、掃碼、裝應用程式、轉帳或俾驗證碼。

- 用 `muse.exec` 運行 `python3 ~/workspace/custom-skills/anti_scam_social_media/scripts/scam_check.py`，輸入完整訊息同已知帳戶資料。

- 需要域名年齡時加 `--online`。查核器只查 RDAP 同 DNS，唔開啟可疑網頁。

- 按 [查核手冊](references/investigation-playbook.md) 核實帳戶、域名、電話、收款人同公司或投資牌照。

- 香港個案建議用戶用警方防騙視伏器查電話、網址、收款帳戶、電郵同平台帳戶。懷疑受騙打 18222，已付款即報警及聯絡銀行。

## 判定

- 60 分或以上係極高風險。35 至 59 分係高度可疑。15 至 34 分係需要核實。15 分以下係較低風險，唔等於安全。

- 要求驗證碼、屏幕共享、NFC 拍卡、刷單墊支、保證獲利或提款再收費，任何一項出現即停。

- 短暫視像唔係身份證明。用原渠道回撥或家人暗號核實。

## 手法更新

- 需要最新手法時先讀 [最新手法](references/latest-tactics-2026-12.md)。

- 分享俾家人時先讀 [快速清單](references/anti-scam-checklist-zh-hk.md)。

- 手法巡查只更新警號庫，唔等於新訊息掃描。

## 私隱與限制

- 唔好將完整私人對話寫入長期記憶。只保存詐騙指標同處理結果。

- 唔好公開未核實個人資料。唔好自動刪除、付款、俾驗證碼或撳可疑連結。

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

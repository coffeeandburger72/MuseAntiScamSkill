#!/usr/bin/env python3
"""
社交媒體詐騙查核器（本機分析，不會開啟可疑連結）

用法：
  python3 scam_check.py '可疑訊息全文'
  python3 scam_check.py --file message.txt
  python3 scam_check.py --url https://example.com/login
  python3 scam_check.py --account @name --followers 120 --following 3000 --posts 2 --age-days 3 '訊息'
  python3 scam_check.py --online '訊息'   # 只查域名 RDAP/DNS，不下載可疑網頁內容
  python3 scam_check.py --json '訊息'
"""
import argparse, json, re, socket, sys
from datetime import datetime, timezone
from urllib.parse import urlparse, unquote
from pathlib import Path

OFFICIAL = {
    "instagram": ["instagram.com"], "meta": ["meta.com", "facebook.com"],
    "facebook": ["facebook.com"], "threads": ["threads.net", "threads.com"],
    "whatsapp": ["whatsapp.com"], "telegram": ["telegram.org", "t.me"],
    "hsbc": ["hsbc.com.hk", "hsbc.com"], "hangseng": ["hangseng.com"],
    "boc": ["bochk.com"], "alipayhk": ["alipayhk.com"], "payme": ["payme.hsbc.com.hk"],
    "taobao": ["taobao.com", "tmall.com"], "pinduoduo": ["pinduoduo.com", "yangkeduo.com"],
    "hktvmall": ["hktvmall.com"], "sfexpress": ["sf-express.com"],
    "apple": ["apple.com"], "google": ["google.com"], "microsoft": ["microsoft.com"],
    "amazon": ["amazon.com"], "netflix": ["netflix.com"],
}
# 用戶的 AI 可在 references/brand-registry.json 逐步建立已核實品牌官方域名。
# 格式：{"brand": ["official-domain.example"]}。不得從可疑訊息自動學習。
try:
    import json as _json
    _registry=Path(__file__).resolve().parents[1]/'references'/'brand-registry.json'
    if _registry.exists(): OFFICIAL.update(_json.loads(_registry.read_text(encoding='utf-8')))
except Exception:
    pass
BRAND_WORDS = ["instagram","meta","facebook","threads","whatsapp","telegram","hsbc","hangseng","bochk","alipay","payme","taobao","pinduoduo","hktvmall","sfexpress","apple","google","microsoft","amazon","netflix","binance","okx","bybit"]
RISKY_TLD = {"top","xyz","vip","cc","click","online","site","shop","store","live","fun","icu","buzz","work","support","help","secure","verify","login"}
SHORTENERS = {"bit.ly","tinyurl.com","t.co","rebrand.ly","cutt.ly","shorturl.at","rb.gy","is.gd","s.id","qrco.de"}

RULES = [
    (30, "要求驗證碼／密碼／銀行登入", r"驗證碼|一次性密碼|\botp\b|登入密碼|銀行密碼|password|backup code|備用碼"),
    (30, "屏幕共享／遠端操作", r"屏幕共享|螢幕分享|screen ?share|遠端操作|remote access|anydesk|teamviewer"),
    (30, "NFC拍卡／不明App驗證", r"\bnfc\b|拍信用卡|信用卡拍手機|下載.{0,8}(app|應用程式).{0,12}驗證"),
    (28, "保證獲利／低風險高回報", r"保證賺|穩賺|包賺|低風險高回報|guaranteed profit|risk[- ]free|每日.{0,4}%"),
    (28, "刷單／先墊支", r"刷單|墊支|先付款.{0,6}任務|做任務賺佣|task commission"),
    (26, "提款／領獎／退款前再收費", r"提款.{0,8}(手續費|保證金|稅)|領獎.{0,8}(運費|稅|手續費)|退款.{0,8}先.{0,4}(付|轉)"),
    (24, "假客服／帳戶停用／實名認證", r"帳戶(將被)?停用|賬戶異常|實名認證未完成|金流驗證|解除凍結|account suspended|verify your account"),
    (20, "轉入個人戶口／加密貨幣／禮品卡", r"個人戶口|私人戶口|禮品卡|gift ?card|usdt|比特幣|加密貨幣錢包|crypto wallet"),
    (16, "要求離開原平台", r"whatsapp|telegram|\bline\b|微信|轉去.{0,6}傾|add me on"),
    (14, "限時／名額壓力", r"限時|最後機會|名額有限|即刻|馬上|act now|only today"),
    (14, "中獎／免費送／異常優惠", r"中獎|抽中|免費送|免費領|giveaway winner|半價門票|清倉價"),
    (12, "拒絕面交／視像／回撥", r"唔面交|不面交|唔方便視像|不方便視像|唔好打電話|no video call"),
    (12, "投資招徠／帶單／內幕", r"投資群|帶單|內幕消息|老師帶|跟單|ai交易|量化交易"),
    (35, "遺產／慈善巨款轉移", r"inherited funds|inheritance|charitable project|final wishes|遺產|慈善項目.{0,20}(款|資金)|\$\s?[0-9]{1,3}(,[0-9]{3}){2,}"),
    (24, "付款失敗／更新付款方式", r"payment failed|payment method (needs|has expired|expired)|update (your )?payment|付款失敗|更新付款|付款方式.{0,10}(過期|失效)"),
    (18, "儲存空間／備份暫停壓力", r"storage (is )?(100%|full)|backups? (have been )?suspended|儲存空間.{0,10}(已滿|不足)|備份.{0,10}暫停"),
    (28, "保證中獎／現金獎賞", r"100%\s*(guaranteed|win)|guaranteed to win|保證中獎|必定中獎|cash rewards?"),
    (12, "陌生人緊急求助", r"very urgent|dear friend|my dear friend|緊急求助|陌生人求助"),
    (10, "親友急借錢", r"急用錢|借住.{0,6}萬|換咗電話|唔方便講電話|urgent.*transfer"),
]

def levenshtein(a,b):
    dp=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        prev,dp[0]=dp[0],i
        for j,cb in enumerate(b,1):
            cur=dp[j]
            dp[j]=min(dp[j]+1, dp[j-1]+1, prev+(ca!=cb))
            prev=cur
    return dp[-1]

def registrable(host):
    parts=host.lower().strip('.').split('.')
    if len(parts)>=3 and parts[-2] in {"com","net","org","gov","edu"} and len(parts[-1])==2:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:]) if len(parts)>=2 else host

def extract(text):
    urls=re.findall(r'https?://[^\s<>"\']+|www\.[^\s<>"\']+', text, flags=re.I)
    urls=[u.rstrip('，。；;）)]') for u in urls]
    emails=sorted(set(re.findall(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', text)))
    phones=sorted(set(re.findall(r'(?:\+?852[\s-]?)?[235689]\d{3}[\s-]?\d{4}\b|\+?\d{1,3}[\s-]\d{3,4}[\s-]\d{4}\b', text)))
    handles=sorted(set(re.findall(r'(?<![\w@])@[A-Za-z0-9_.]{2,30}', text)))
    wallets=sorted(set(re.findall(r'\b(?:0x[a-fA-F0-9]{40}|bc1[a-z0-9]{25,60}|T[A-Za-z1-9]{33})\b', text)))
    amounts=sorted(set(re.findall(r'(?:HK\$|HKD|港幣|\$)\s?[\d,]+(?:\.\d+)?(?:萬)?|\d+(?:\.\d+)?\s?萬(?:元|蚊)?', text, flags=re.I)))
    return {"urls":urls,"emails":emails,"phones":phones,"handles":handles,"crypto_wallets":wallets,"amounts":amounts}

def analyse_url(url):
    raw=url if url.lower().startswith('http') else 'https://'+url
    p=urlparse(raw); host=(p.hostname or '').lower(); reg=registrable(host)
    findings=[]; score=0
    def add(points,label):
        nonlocal score; score+=points; findings.append({"points":points,"finding":label})
    if re.fullmatch(r'\d{1,3}(?:\.\d{1,3}){3}',host): add(25,"連結使用 IP 地址而非域名")
    if host in SHORTENERS or reg in SHORTENERS: add(18,"使用短網址，隱藏真正目的地")
    if 'xn--' in host: add(22,"域名含 punycode，可能仿冒文字")
    tld=host.rsplit('.',1)[-1] if '.' in host else ''
    if tld in RISKY_TLD: add(10,f"高風險／冷門域名後綴 .{tld}")
    if host.count('.')>=3: add(8,"子域名層級過多，可能用官方名稱作掩飾")
    if host.count('-')>=2: add(6,"域名含多個連字號")
    if sum(c.isdigit() for c in reg)>=3: add(6,"域名含多個數字")
    compact=re.sub(r'[^a-z0-9]','',reg)
    for brand in BRAND_WORDS:
        official=OFFICIAL.get(brand,[])
        if brand in compact and reg not in official and not any(host==d or host.endswith('.'+d) for d in official):
            add(28,f"域名含品牌字 {brand}，但不是已知官方域名")
            break
    else:
        # typosquat: compare first label to brand names
        label=reg.split('.')[0]
        for brand in BRAND_WORDS:
            if 0<levenshtein(label,brand)<=2 and len(brand)>=5:
                add(24,f"域名與品牌 {brand} 只差 {levenshtein(label,brand)} 個字元，疑似仿冒")
                break
    path=unquote((p.path+'?'+p.query).lower())
    if re.search(r'login|verify|secure|wallet|claim|prize|refund|otp|password',path): add(10,"連結路徑含登入／驗證／領獎／退款字眼")
    return {"url":url,"host":host,"registrable_domain":reg,"score":score,"findings":findings}

def rdap_age(domain):
    """只查 RDAP 註冊資料，不開啟可疑網站。"""
    import urllib.request
    req=urllib.request.Request(f"https://rdap.org/domain/{domain}",headers={"User-Agent":"anti-scam-checker/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=8) as r:
        data=json.loads(r.read().decode('utf-8','ignore'))
    created=None
    for ev in data.get('events',[]):
        if ev.get('eventAction')=='registration': created=ev.get('eventDate')
    age=None
    if created:
        dt=datetime.fromisoformat(created.replace('Z','+00:00'))
        age=(datetime.now(timezone.utc)-dt).days
    return {"domain":domain,"created":created,"age_days":age,"registrar":next((e.get('vcardArray',[None,[]])[1][1][3] for e in data.get('entities',[]) if 'registrar' in e.get('roles',[]) and len(e.get('vcardArray',[None,[]])[1])>1),None)}

def account_flags(args):
    out=[]; score=0
    def add(p,label):
        nonlocal score; score+=p; out.append({"points":p,"finding":label})
    if args.age_days is not None:
        if args.age_days<=7: add(18,f"帳戶只建立 {args.age_days} 日")
        elif args.age_days<=30: add(12,f"帳戶只建立 {args.age_days} 日")
        elif args.age_days<=90: add(6,f"帳戶只建立 {args.age_days} 日")
    if args.posts is not None and args.posts<=3: add(10,f"帳戶只有 {args.posts} 個帖文")
    if args.followers is not None and args.following:
        ratio=args.following/max(args.followers,1)
        if ratio>=10: add(10,f"追蹤／粉絲比例異常（{args.following}/{args.followers}）")
        elif ratio>=5: add(6,f"追蹤／粉絲比例偏高（{args.following}/{args.followers}）")
    if args.comments_disabled: add(6,"帖文關閉留言")
    if args.verified is False: add(3,"帳戶未認證（弱訊號，不能單獨定性）")
    return score,out

def main():
    ap=argparse.ArgumentParser(description="社交媒體詐騙查核器")
    ap.add_argument('text',nargs='*',help='可疑訊息全文')
    ap.add_argument('--file',help='由文字檔讀入訊息')
    ap.add_argument('--url',action='append',default=[],help='額外查核連結，可重複')
    ap.add_argument('--account',help='帳戶名稱，例如 @example')
    ap.add_argument('--followers',type=int); ap.add_argument('--following',type=int)
    ap.add_argument('--posts',type=int); ap.add_argument('--age-days',type=int)
    ap.add_argument('--comments-disabled',action='store_true')
    ap.add_argument('--verified',action=argparse.BooleanOptionalAction,default=None)
    ap.add_argument('--online',action='store_true',help='查域名 RDAP 年齡及 DNS；不開啟可疑網頁')
    ap.add_argument('--json',action='store_true',help='輸出 JSON')
    args=ap.parse_args()
    text=' '.join(args.text)
    if args.file: text=open(args.file,encoding='utf-8').read()
    if args.url: text+='\n'+'\n'.join(args.url)
    if not text.strip() and not args.account:
        ap.error('請提供訊息、--file、--url 或 --account')

    entities=extract(text)
    if args.account and args.account not in entities['handles']: entities['handles'].append(args.account)
    hits=[]; score=0
    for points,label,pattern in RULES:
        m=re.search(pattern,text,flags=re.I)
        if m:
            score+=points; hits.append({"points":points,"finding":label,"evidence":m.group(0)})
    for email in entities['emails']:
        domain=email.split('@')[-1].lower(); reg=registrable(domain)
        for brand,officials in OFFICIAL.items():
            if brand in domain and reg not in officials:
                score+=25; hits.append({"points":25,"finding":f"寄件域名含品牌字 {brand}，但不是官方域名","evidence":email})
    url_reports=[analyse_url(u) for u in entities['urls']]
    for r in url_reports: score+=r['score']
    a_score,a_hits=account_flags(args); score+=a_score; hits.extend(a_hits)

    online=[]
    if args.online:
        for domain in sorted({r['registrable_domain'] for r in url_reports if r['registrable_domain']}):
            item={"domain":domain}
            try:
                item.update(rdap_age(domain))
                if item.get('age_days') is not None:
                    if item['age_days']<=30: score+=20; hits.append({"points":20,"finding":f"域名 {domain} 只註冊 {item['age_days']} 日"})
                    elif item['age_days']<=180: score+=10; hits.append({"points":10,"finding":f"域名 {domain} 只註冊 {item['age_days']} 日"})
            except Exception as e: item['rdap_error']=str(e)
            try: item['dns']=sorted({x[4][0] for x in socket.getaddrinfo(domain,None)})
            except Exception as e: item['dns_error']=str(e)
            online.append(item)

    score=min(score,100)
    level="極高風險" if score>=60 else "高度可疑" if score>=35 else "需要核實" if score>=15 else "較低風險（未證明安全）"
    queries=[]
    for v in entities['phones']+entities['emails']+entities['handles']+[r['registrable_domain'] for r in url_reports]:
        if v: queries.append(f'"{v}" 詐騙 OR 騙案 OR scam')
    missing=[]
    if not entities['urls']: missing.append("完整連結域名（不要點擊，複製文字即可）")
    if not args.account: missing.append("帳戶名稱、建立時間、粉絲／追蹤／帖文數")
    if not entities['phones'] and not entities['emails']: missing.append("對方電話或電郵")
    missing.append("收款人全名、銀行／FPS 戶口名稱是否與賣家／公司一致")
    missing.append("對方要求你做的下一步及金額")

    report={"score":score,"level":level,"entities":entities,"hits":sorted(hits,key=lambda x:-x['points']),
            "url_analysis":url_reports,"online_domain_check":online,"search_queries":sorted(set(queries)),
            "missing_evidence":missing,
            "immediate_action":["不要點擊連結、掃描二維碼、安裝應用程式、付款或提供驗證碼","自行開啟官方應用程式或網站，或致電官方電話核實","香港個案用防騙視伏器查電話、網址、收款帳戶、電郵及平台帳戶","已付款或已提供驗證碼：立即聯絡銀行凍結或止付並報警；諮詢請致電18222"]}
    if args.json:
        print(json.dumps(report,ensure_ascii=False,indent=2)); return
    print(f"風險評級：{level}（{score}/100）")
    print("\n命中證據：")
    if hits:
        for h in report['hits']: print(f"- +{h['points']} {h['finding']}" + (f"（證據：{h['evidence']}）" if h.get('evidence') else ""))
    else: print("- 未命中已知警號；不代表安全")
    print("\n抽取資料：")
    for k,v in entities.items(): print(f"- {k}: {', '.join(v) if v else '無'}")
    if url_reports:
        print("\n連結分析（未開啟連結）：")
        for r in url_reports:
            print(f"- {r['host']}（註冊域名 {r['registrable_domain']}，+{r['score']}）")
            for f in r['findings']: print(f"  - +{f['points']} {f['finding']}")
    if online:
        print("\n域名線上查核：")
        for o in online: print(f"- {o}")
    print("\n建議搜尋：")
    for q in report['search_queries'] or ["（未有足夠識別資料）"]: print(f"- {q}")
    print("\n仍欠證據：")
    for m in missing: print(f"- {m}")
    print("\n立即行動：")
    for a in report['immediate_action']: print(f"- {a}")

if __name__=='__main__': main()

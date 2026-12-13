#!/usr/bin/env python3
"""安裝後自我測試：不連網、不開啟可疑連結。"""
from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parents[1]
required=['SKILL.md','skill.yaml','README.md','scripts/scam_check.py','references/investigation-playbook.md','references/latest-tactics-2026-12.md','references/anti-scam-checklist-zh-hk.md']
missing=[x for x in required if not (root/x).exists()]
if missing:
    print('FAIL 缺少檔案:', ', '.join(missing)); sys.exit(1)
cases=[
 ('極高風險', ['--account','@meta_support_hk','--followers','120','--following','3000','--posts','2','--age-days','3','帳戶將停用，立即到 https://meta-verify-login.top/claim 輸入驗證碼，轉WhatsApp']),
 ('極高風險', ['老師帶單保證賺，每日3%，下載App驗證，提款要付保證金，轉USDT去個人戶口']),
 ('較低風險', ['https://www.instagram.com/']),
]
for expected,args in cases:
    out=subprocess.run([sys.executable,str(root/'scripts/scam_check.py'),*args],capture_output=True,text=True,timeout=20)
    ok=out.returncode==0 and expected in out.stdout
    print(('PASS' if ok else 'FAIL'), expected, out.stdout.splitlines()[0] if out.stdout else out.stderr[:200])
    if not ok: sys.exit(1)
print('PASS 全部安裝測試通過')

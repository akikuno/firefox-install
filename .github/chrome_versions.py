"""Refresh the Chrome labels only when the public storefront shows a newer release."""
from pathlib import Path
import re
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

def update(html, button, item):
    url = "https://chromewebstore.google.com/detail/" + item
    with urlopen(Request(url+"?hl=en",headers={"Accept-Language":"en-US"}), timeout=25) as r:
        target=urlsplit(r.geturl())
        if target.scheme!="https" or target.hostname!="chromewebstore.google.com" or not target.path.endswith("/"+item):
            raise ValueError("Unexpected Chrome listing")
        content=r.read(5000000).decode()
    values=set(re.findall(r'>Version</div>\s*<div[^>]*>(\d+(?:\.\d+){1,3})</div>',content))
    if len(values)!=1:raise ValueError("Cannot verify public version")
    v=values.pop()
    pattern=r'(<a class="chrome" href="'+re.escape(url)+r'"[^>]+id="'+button+r'"><span>Chrome</span><span>v)([\d.]+)( · Chrome Web Store ↗</span></a>)'
    m=re.search(pattern,html)
    if not m:raise ValueError("Missing Chrome label")
    print(button,"store version",v)
    if tuple(map(int,v.split(".")))<=tuple(map(int,m[2].split("."))):return html
    return html[:m.start(2)]+v+html[m.end(2):]

page=Path("index.html")
html=page.read_text(encoding='utf8')
errors=[]
for button,item in [('chrome1','cdlglmkhjmakblinbiaomgbmmflemkij'),('chrome2','mgmecepkhnpnhmbpkggndphnpmifcmol')]:
    try:html=update(html,button,item)
    except (ValueError,OSError) as exc:
        print("::warning::Could not confirm",button,type(exc).__name__)
        errors.append(button)
if len(errors)==2:raise SystemExit("Both lookups failed. Existing labels retained.")
page.write_text(html,encoding="utf8",newline="\n")

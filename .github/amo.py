"""Release only the specified self-distributed Firefox add-ons."""
import base64, hashlib, hmac, io, json, os, re, secrets, sys, time, zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit, urljoin
from urllib.request import Request, HTTPRedirectHandler, build_opener

ADDONS = {
    "citefolio": (None, "citefolio@akikuno.github.io", "CiteFolio"),
    "parallel": (None, "parallel-local-test@akikuno.github.io", "Project-Dock-Parallel"),
    "dock": ("3175147", "project-dock-for-chatgpt@akikuno.github.io", "Project-Dock"),
    "opener": ("3175146", "project-tab-opener@akikuno.github.io", "Project-Tab-Opener"),
    # Created by its first unlisted upload; the API accepts the GUID in place of the number.
    "guard": (None, "enter-guard@akikuno.github.io", "Enter-Guard"),
    "warmtab": (None, "warm-tab@akikuno.github.io", "Warm-Tab"),
    # The ID predates self-distribution; keeping it keeps each user's local Tile Nest data.
    "tilenest": (None, "tilenest@akikuno.local", "Tile-Nest"),
}
# Plain, unminified packages: the reviewed unsigned ZIP is the source.
PREVIEWS = {
    "dock-preview": ("trialDock","Project Dock","preview-dock@akikuno.github.io"),
    "opener-preview": ("trialOpener","Project Tab Opener","preview-tab-opener@akikuno.github.io"),
}
for key, (_,label,guid) in PREVIEWS.items():
    ADDONS[key]=(None,guid,label.replace(" ","-")+"-Preview")
NO_SOURCE = {"citefolio", "guard", "warmtab", "tilenest", "opener-preview", "parallel"}
# Install card added to index.html by the first release (see lang.js for translations), and the id of its link.
CARD_IDS = {"citefolio":"add7", "guard": "add3", "warmtab": "add4", "tilenest": "add5", "parallel":"add6"}
CARDS = {
    "citefolio": """<article>
<img src="citefolio.png" alt="">
<h2 id="citefolio">CiteFolio</h2>
<p id="citeText">Name research PDFs by year, first author and title. Allow site access in the extension. Paper identifiers may be sent to Crossref and Europe PMC.</p>
<a href="{name}" data-updates="auto" aria-labelledby="add7 citefolio" id="add7"><span>Firefox</span><span>v{version}</span></a>
</article>
""",
    "parallel": """<article>
<img src="dock.png" alt="">
<h2 id="parallel">Project Dock Parallel</h2>
<p id="parallelText">Open ChatGPT and click the extension icon to use up to six chats in one tab. Works on its own or with Project Dock folders. Saved layouts stay on this device.</p>
<a href="{name}" data-updates="auto" aria-labelledby="add6 parallel" id="add6"><span>Firefox</span><span>v{version}</span></a>
</article>
""",
    "guard": """<article>
<img src="enter-guard.png" alt="">
<h2 id="guard">Enter Guard for AI Chat</h2>
<p id="guardText">Prevent accidental sends in ChatGPT, Claude, Gemini and other AI chats. Enter adds a line break and Ctrl + Enter (⌘ + Enter on Mac) sends.</p>
<a href="{name}" data-updates="auto" aria-labelledby="add3 guard" id="add3"><span>Firefox</span><span>v{version}</span></a>
</article>
""",
    "warmtab": """<article>
<img src="warm-tab.png" alt="">
<h2 id="warmtab">Warm Tab for ChatGPT &amp; Claude</h2>
<p id="warmText">Reuse an open ChatGPT or Claude tab and start a new chat without waiting for the page to load. Optional load-time records stay in your browser.</p>
<a href="{name}" data-updates="auto" aria-labelledby="add4 warmtab" id="add4"><span>Firefox</span><span>v{version}</span></a>
</article>
""",
    "tilenest": """<article>
<img src="tile-nest.png" alt="">
<h2 id="tilenest">Tile Nest</h2>
<p id="tileText">Show your Firefox Bookmarks Toolbar as site icons on the new tab and home page, one group per folder. Open a site with one click or a whole group at once. With Firefox bookmark sync, every computer shows the same groups.</p>
<a href="{name}" data-updates="auto" aria-labelledby="add5 tilenest" id="add5"><span>Firefox</span><span>v{version}</span></a>
</article>
""",
}
AMO = "https://addons.mozilla.org"
SITE = "https://akikuno.github.io/firefox-install/"

def require(ok, message):
    if not ok:
        raise SystemExit(message)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def jwt():
    key = os.environ["WEB_EXT_API_KEY"].strip()
    secret = os.environ["WEB_EXT_API_SECRET"].strip()
    require(key.startswith("user:") and secret, "Check the two environment secrets")
    def b64(data):
        return base64.urlsafe_b64encode(data).rstrip(b"=")
    now = int(time.time())
    claims = dict(iss=key, jti=secrets.token_hex(20), iat=now, exp=now+120)
    token = b64(b'{"alg":"HS256","typ":"JWT"}') + b"." + b64(json.dumps(claims).encode())
    return (token+b"."+b64(hmac.digest(secret.encode(), token, "sha256"))).decode()

def fetch(url, body=None, mime=None, download=False, missing=False):
    for _ in range(4):
        u = urlsplit(url)
        require(u.scheme=="https" and u.netloc in ("addons.mozilla.org","addons.cdn.mozilla.net"), "Unexpected download host")
        headers = {"User-Agent":"akikuno-firefox-release/1.0"}
        if u.netloc=="addons.mozilla.org":
            headers["Authorization"]="JWT "+jwt()
        if mime:
            headers["Content-Type"]=mime
        try:
            with build_opener(NoRedirect).open(Request(url, body, headers), timeout=45) as response:
                result=response.read(10000001)
                require(len(result)<=10000000, "Unexpected response size")
                return result if download else json.loads(result)
        except HTTPError as exc:
            if download and exc.code in (301,302,303,307,308):
                url=urljoin(url,exc.headers["Location"])
                continue
            if missing and exc.code==404:
                return None
            raise SystemExit(f"Mozilla HTTP {exc.code}. No response body logged.") from None
    raise SystemExit("Too many redirects")

def versions(product, new=False):
    number,guid,label=ADDONS[product]
    base=AMO+"/api/v5/addons/addon/"+(number or guid)+"/versions/"
    found=fetch(base+"?filter=all_with_unlisted&page_size=50",missing=new)
    if found is None:
        print(label,"not on AMO yet",flush=True)
        return base,[]
    items=found["results"]
    require(items and all(x.get("channel")=="unlisted" for x in items), "Expected unlisted versions only")
    require(all(re.fullmatch(r"[0-9]+(?:[.][0-9]+){1,3}", x["version"]) for x in items),"Unexpected version")
    print(label, "authenticated, unlisted versions:",len(items), "latest:",items[0]["version"],"status:",items[0]["file"]["status"],flush=True)
    return base,items


def digest(data):
    return "sha256:"+hashlib.sha256(data).hexdigest()

def archive(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        require(len(set(names))==len(names) and sum(x.file_size for x in z.infolist())<16000000, "Invalid archive")
        require(all(re.fullmatch(r"[\w./-]+",n) and not n.startswith("/") and ".." not in n for n in names),"Unsafe filename")
        return {n:z.read(n) for n in names}

def manifest(files, product, version):
    m=json.loads(files["manifest.json"])
    g=m["browser_specific_settings"]["gecko"]
    require(m["version"]==version and g["id"]==ADDONS[product][1], "Version or ID mismatch")
    return g

def download(product, row):
    f=row["file"]
    require(row["channel"]=="unlisted" and f["status"]=="public","Not approved for self-distribution")
    data=fetch(f["url"],download=True)
    require(digest(data)==f["hash"],"AMO hash mismatch")
    files=archive(data)
    sig={"META-INF/"+n for n in ["cose.manifest","cose.sig","manifest.mf","mozilla.sf","mozilla.rsa"]}
    require({n for n in files if n.startswith("META-INF/")}==sig and all(files[n] for n in sig),"Missing signing files")
    manifest(files,product,row["version"])
    return data,{n:b for n,b in files.items() if n not in sig}

def current(product):
    addon=json.loads(Path("updates.json").read_text())["addons"].get(ADDONS[product][1])
    if addon is None:
        return None
    entry=addon["updates"][-1]
    name=ADDONS[product][2].lower()+"-"+entry["version"]+".xpi"
    require(entry["update_link"]==SITE+name and digest(Path(name).read_bytes())==entry["update_hash"],"Current release mismatch")
    return entry

def check(product):
    now=current(product)
    if now is None:
        print(product,"has no published release yet")
        return
    base,items=versions(product)
    row=next(x for x in items if x["version"]==now["version"])
    data,_=download(product,row)
    require(digest(data)==now["update_hash"], "Current XPI differs from AMO")
    print(product,"Mozilla download matches published XPI")

def version(s):
    require(re.fullmatch(r"[0-9]+(?:[.][0-9]+){1,3}",s),"Invalid version")
    return tuple(map(int,s.split(".")))

def post(url,fields):
    boundary=secrets.token_hex(24)
    body=bytearray()
    for name,value in fields.items():
        part=f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'
        if isinstance(value,bytes):
            part+=f'; filename="{name}.zip"\r\nContent-Type: application/zip'
        else:
            value=value.encode()
        body+=(part+"\r\n\r\n").encode()+value+b"\r\n"
    return fetch(url,bytes(body)+f"--{boundary}--\r\n".encode(), "multipart/form-data; boundary="+boundary)

def candidate(product):
    path=Path(".github/candidates")/product
    cfg=json.loads((path/"release.json").read_text())
    v=cfg["version"]
    version(v)
    files=[]
    for name in ("unsigned",) if product in NO_SOURCE else ("unsigned","source"):
        data=(path/(name+".zip")).read_bytes()
        require(hashlib.sha256(data).hexdigest()==cfg[name],"Candidate hash mismatch")
        files.append(data)
    g=manifest(archive(files[0]),product,v)
    require(g.get("update_url")==SITE+"updates.json" and g["strict_min_version"]=="142.0","Update configuration mismatch")
    if product=="dock-preview":
        original,base,src=candidate("dock")
        require(v==original and files[1]==src,"Dock versions or sources differ")
        a,b=archive(base),archive(files[0])
        single=json.loads(a.pop("manifest.json"))
        multi=json.loads(b.pop("manifest.json"))
        single["name"]=single["action"]["default_title"]="Project Dock for ChatGPT, Claude & Gemini"
        single["browser_specific_settings"]["gecko"]["id"]=ADDONS[product][1]
        single["permissions"].append("scripting")
        single["optional_host_permissions"]+=["https://claude.ai/*","https://gemini.google.com/*"]
        scripts=single["background"]["scripts"]
        scripts.insert(scripts.index("sync.js"),"ai-worker.js")
        require(single==multi and set(b)-set(a)=={"ai-worker.js","ai-popup.js","ai-dock.js","ai-dock.css"}
                and all(b.get(k)==x for k,x in a.items()),"ChatGPT or permission drift")
    elif product in PREVIEWS:
        m=json.loads(archive(files[0])["manifest.json"])
        require(m["name"]==PREVIEWS[product][1]+" Preview" and not m.get("content_scripts") and
                not m.get("host_permissions") and set(m["optional_host_permissions"])==
                {"https://claude.ai/*","https://gemini.google.com/*"} and
                set(m["permissions"])<={"storage","alarms","scripting"} and
                "connect-src 'none'" in m["content_security_policy"]["extension_pages"],"Preview scope mismatch")
    if product in NO_SOURCE:
        return v,files[0],None
    require(cfg["unsigned"] in archive(files[1])["README.md"].decode(),"Source instructions mismatch")
    require(re.fullmatch("[0-9a-f]{40}",cfg["source_commit"]),"No source commit")
    return v,*files

def sign(product):
    v,unsigned,source=candidate(product)
    now=current(product)
    if now and v==now["version"]:
        check(product)
        return None
    require(now is None or version(v)>version(now["version"]),"Refusing downgrade")
    base,items=versions(product,new=now is None)
    require(all(version(r["version"])<=version(v) for r in items),"Newer version already on AMO")
    if not any(x["version"]==v for x in items):
        print(product,v,"uploading unlisted package",flush=True)
        url=AMO+"/api/v5/addons/upload/"
        upload=post(url,{"channel":"unlisted","upload":unsigned})
        uid=upload["uuid"]
        require(re.fullmatch(r"[\da-f-]{32,36}",uid),"Invalid upload reference")
        for _ in range(90):
            if upload["processed"]:break
            time.sleep(5)
            upload=fetch(url+uid+"/")
        require(upload["processed"] and upload["valid"] and upload["channel"]=="unlisted","AMO validation failed or timed out")
        if now is None and not items:
            created=fetch(AMO+"/api/v5/addons/addon/",json.dumps({"version":{"upload":uid}}).encode(),"application/json")
            require(created.get("guid")==ADDONS[product][1],"Unexpected add-on created")
            print(product,v,"created as AMO add-on",created["id"],flush=True)
        elif source is None:
            post(base,{"upload":uid})
            print(product,v,"submitted",flush=True)
        else:
            post(base,{"upload":uid,"source":source})
            print(product,v,"submitted with source",flush=True)
    for i in range(120):
        if i:time.sleep(20)
        rows=fetch(base+"?filter=all_with_unlisted&page_size=50")["results"]
        row=next((r for r in rows if r["version"]==v),None)
        if row is None:continue
        require(row["channel"]=="unlisted" and row["file"]["status"]!="disabled","Version unavailable or rejected")
        if row["file"]["status"]=="public":
            data,actual=download(product,row)
            original=archive(unsigned)
            # AMO may rewrite manifest.json's formatting (trailing newline, indentation); its JSON must still match.
            if json.loads(original["manifest.json"])==json.loads(actual["manifest.json"]):
                original["manifest.json"]=actual["manifest.json"]
            require(actual==original,"Signed package differs from reviewed build")
            print(product,v,"approved and verified",flush=True)
            return v,data
    raise SystemExit("Still awaiting review. Re-run release with the same candidate to resume.")

def first_stage(product,v,data):
    guid,label=ADDONS[product][1:]
    name=f"{label.lower()}-{v}.xpi"
    require(not Path(name).exists(),"Existing release")
    html=Path("index.html").read_text(encoding="utf8")
    require(html.count("</section>")==1,"Unexpected release page")
    if product in PREVIEWS:
        ident,title,_=PREVIEWS[product]
        require(f'id="{ident}"' not in html,"Duplicate preview")
        marker="<!-- preview links -->"
        if marker not in html:
            card="""<article class="trial">
<small id="trialBadge">Firefox · Preview</small>
<h2>Claude &amp; Gemini</h2>
<p id="trialText">Separate from the ChatGPT editions. Allow each site in the extension menu and reload. Settings stay on this device. No Drive sync.</p>
<!-- preview links -->
</article>
"""
            html=html.replace("</section>",card+"</section>")
        link=f'<a href="{name}" data-updates="auto" aria-labelledby="{ident} trialBadge" id="{ident}"><span>{title}</span><span>v{v}</span></a>'
        html=html.replace(marker,link+"\n"+marker)
    else:
        require(f'id="{CARD_IDS[product]}"' not in html,"Unexpected release page")
        marker='</article>\n' if product=="parallel" else "</section>"
        card=CARDS[product].format(name=name,version=v)
        if product=="parallel":
            require(marker in html,"Missing Dock card")
            html=html.replace(marker,marker+card,1)
        else:
            html=html.replace(marker,card+marker)
    feed=json.loads(Path("updates.json").read_text())
    feed["addons"][guid]={"updates":[dict(version=v,update_link=SITE+name,update_hash=digest(data),
        applications={"gecko":{"strict_min_version":"142.0"}})]}
    Path(name).write_bytes(data)
    Path("index.html").write_text(html,encoding="utf8",newline="\n")
    Path("updates.json").write_text(json.dumps(feed,indent=2)+"\n",encoding="utf8",newline="\n")

def stage(product,v,data):
    guid,label=ADDONS[product][1:]
    item=current(product)
    if item is None:
        return first_stage(product,v,data)
    old=item["version"]
    require(version(v)>version(old),"Not newer")
    name=f"{label.lower()}-{v}.xpi"
    oldname=item["update_link"].split("/")[-1]
    require(not Path(name).exists(),"Existing release")
    html=Path("index.html").read_text()
    if product not in PREVIEWS or oldname in html:
        html=update_button(html,oldname,old,name,v,product)
    feed=json.loads(Path("updates.json").read_text())
    item.update(version=v,update_link=SITE+name,update_hash=digest(data))
    feed["addons"][guid]["updates"]=[item]
    Path(name).write_bytes(data)
    Path("index.html").write_text(html)
    Path("updates.json").write_text(json.dumps(feed,indent=2)+"\n")

def update_button(html,oldname,old,name,v,product):
    require(html.count(oldname)==1,"Unexpected release page")
    pattern='(href="'+re.escape(oldname)+'"[^\\n]*?>v)'+re.escape(old)+'<'
    html,count=re.subn(pattern,lambda match:match[1]+v+'<',html)
    require(count==1,"Missing version on install button")
    html,count=re.subn('href="'+re.escape(oldname)+'"(?: data-updates="auto")?', 'href="'+name+'" data-updates="auto"',html)
    require(count==1,"Missing install button")
    if product=="dock-preview" and 'id="dockChoice"' not in html:
        lines=html.splitlines()
        link=next(x for x in lines if 'id="trialDock"' in x)
        lines.remove(link)
        i=next(i for i,x in enumerate(lines) if 'id="add1"' in x)
        lines[i]=lines[i].replace('<span>Firefox</span>','<span>Firefox · ChatGPT</span>')
        lines.insert(i+1,link.replace("trialDock trialBadge","trialDock dock").replace("<span>Project Dock</span>","<span>Firefox · ChatGPT + Claude + Gemini</span>"))
        lines.insert(i+2,'<small id="dockChoice">Choose one edition. Settings are separate. Claude and Gemini are optional and local only.</small>')
        html=("\n".join(lines)+"\n").replace("lang.js?v=6","lang.js?v=7")
    return html

if __name__=="__main__":
    if sys.argv[1]=="check":
        for key in ADDONS:check(key)
    elif sys.argv[1]=="release":
        selected=sys.argv[2]
        require(selected in (*ADDONS,"both","previews","dock-only"),"Unknown product")
        # "both" keeps its original meaning: Project Dock and Project Tab Opener
        selected=["dock","opener"] if selected=="both" else list(PREVIEWS) if selected=="previews" else [selected]
        if selected==["dock-only"]:
            selected=["dock"]
        elif "dock" in selected or "dock-preview" in selected:
            selected=["dock","dock-preview"]+[k for k in selected if k not in ("dock","dock-preview")]
        for key in selected:candidate(key)
        for key in selected:
            result=sign(key)
            if result:stage(key,*result)
    elif sys.argv[1]=="deployed":
        from urllib.request import urlopen
        for i in range(40):
            try:
                suffix="?release="+os.environ["GITHUB_RUN_ID"]+"-"+str(i)
                with urlopen(SITE+"updates.json"+suffix,timeout=10) as r:
                    if json.load(r)!=json.loads(Path("updates.json").read_text()):raise ValueError()
                with urlopen(SITE+suffix,timeout=10) as r:
                    if r.read()!=Path("index.html").read_bytes():raise ValueError()
                for key in ADDONS:
                    entry=current(key)
                    if entry is None:continue
                    with urlopen(entry["update_link"],timeout=10) as r:
                        if digest(r.read())!=entry["update_hash"]:raise ValueError()
                print("Verified live XPI downloads, page and feed")
                break
            except (OSError,ValueError):time.sleep(10)
        else:raise SystemExit("Pages deployment not yet verified")
    else:raise SystemExit("Unknown mode")

"""Release only the two specified self-distributed Firefox add-ons."""
import base64, hashlib, hmac, io, json, os, re, secrets, sys, time, zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit, urljoin
from urllib.request import Request, HTTPRedirectHandler, build_opener

ADDONS = {
    "dock": ("3175147", "project-dock-for-chatgpt@akikuno.github.io", "Project-Dock"),
    "opener": ("3175146", "project-tab-opener@akikuno.github.io", "Project-Tab-Opener"),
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

def fetch(url, body=None, mime=None, download=False):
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
            raise SystemExit(f"Mozilla HTTP {exc.code}. No response body logged.") from None
    raise SystemExit("Too many redirects")

def versions(product):
    number,guid,label=ADDONS[product]
    base=AMO+"/api/v5/addons/addon/"+number+"/versions/"
    items=fetch(base+"?filter=all_with_unlisted&page_size=50")["results"]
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
    entry=json.loads(Path("updates.json").read_text())["addons"][ADDONS[product][1]]["updates"][-1]
    name=ADDONS[product][2].lower()+"-"+entry["version"]+".xpi"
    require(entry["update_link"]==SITE+name and digest(Path(name).read_bytes())==entry["update_hash"],"Current release mismatch")
    return entry

def check(product):
    base,items=versions(product)
    now=current(product)
    row=next(x for x in items if x["version"]==now["version"])
    data,_=download(product,row)
    require(digest(data)==now["update_hash"], "Current XPI differs from AMO")
    print(product,"Mozilla download matches published XPI")

if __name__=="__main__":
    require(sys.argv[1]=="check","Unknown mode")
    for product in ADDONS:
        check(product)

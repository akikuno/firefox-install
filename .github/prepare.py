"""Run locally with reviewed build directory and a version. Never needs AMO secrets."""
import argparse, hashlib, json, subprocess, tempfile
from pathlib import Path
from amo import ADDONS,SITE,archive,manifest,require,current,version
def run(*args,cwd=None):
    return subprocess.check_output(args,cwd=cwd,text=True).strip()

def prepare(folder,product,v,include_preview=True):
    num,guid,label=ADDONS[product]
    require(version(v)>version(current(product)["version"]),"Version must increase")
    prefix=f"{label}-{v}-Firefox"
    if product=="dock" and include_preview:
        unsigned=(folder/f"Project-Dock-ChatGPT-{v}-Firefox-unsigned.zip").read_bytes()
        multi=(folder/f"Project-Dock-Multi-{v}-Firefox-unsigned.zip").read_bytes()
        manifest(archive(multi),"dock-preview",v)
        require(version(v)>version(current("dock-preview")["version"]),"Multi version must increase")
    elif product=="dock":
        unsigned=(folder/f"Project-Dock-ChatGPT-{v}-Firefox-unsigned.zip").read_bytes()
    else:
        unsigned=(folder/(prefix+"-unsigned.zip")).read_bytes()
    src=(folder/(prefix+"-source.zip")).read_bytes()
    g=manifest(archive(unsigned),product,v)
    require(g.get("update_url")==SITE+"updates.json","Missing update URL")
    files=archive(src)
    require({"README.md","build.py","Firefox/manifest.json"}<=files.keys(),"Incomplete review source")
    require(hashlib.sha256(unsigned).hexdigest() in files["README.md"].decode(),"Build hash missing")
    if product=="dock" and include_preview:
        require(hashlib.sha256(multi).hexdigest() in files["README.md"].decode(),"Missing Multi hash")
    repo="akikuno/"+label+"-for-ChatGPT"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        run("git","clone","--depth","1","--branch","main","https://github.com/"+repo+".git",tmp)
        dest=Path(tmp)/"releases"/"firefox"/v
        if dest.exists():
            require({p.relative_to(dest).as_posix():p.read_bytes() for p in dest.rglob("*") if p.is_file()}==files,"Existing source mismatch")
        else:
            for n,b in files.items():
                target=dest/n
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(b)
            run("git","-c","core.autocrlf=false","add","-f","--","releases/firefox/"+v,cwd=tmp)
            run("git","commit","-m","Add Firefox "+v+" source and reproducible build instructions",cwd=tmp)
            run("git","push","origin","HEAD:refs/heads/main",cwd=tmp)
        sha=run("git","rev-parse","HEAD",cwd=tmp)
    path=Path(".github/candidates")/product
    path.mkdir(parents=True,exist_ok=True)
    for name,data in [("unsigned.zip",unsigned),("source.zip",src)]:
        (path/name).write_bytes(data)
    (path/"release.json").write_text(json.dumps(dict(version=v,source_commit=sha,
        unsigned=hashlib.sha256(unsigned).hexdigest(),source=hashlib.sha256(src).hexdigest()),indent=2)+"\n")
    if product=="dock" and include_preview:
        twin=path.parent/"dock-preview"
        (twin/"unsigned.zip").write_bytes(multi)
        (twin/"source.zip").write_bytes(src)
        cfg=json.loads((path/"release.json").read_text())
        cfg["unsigned"]=hashlib.sha256(multi).hexdigest()
        (twin/"release.json").write_text(json.dumps(cfg,indent=2)+"\n")
    print(product,v,"source",sha)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--dock")
    p.add_argument("--dock-only",action="store_true",help="Stage and sign only the ChatGPT edition of Dock")
    p.add_argument("--opener")
    p.add_argument("--publish",action="store_true",help="Push reviewed candidates and trigger unlisted signing")
    a=p.parse_args()
    require(not run("git","status","--porcelain") and run("git","branch","--show-current")=="main","Clean main required")
    require(run("git","remote","get-url","origin")=="https://github.com/akikuno/firefox-install.git","Unexpected remote")
    require(a.dock or a.opener,"Choose a version")
    require(not a.dock_only or (a.dock and not a.opener),"--dock-only requires --dock without --opener")
    for key,selected in (("dock",a.dock),("opener",a.opener)):
        if selected:prepare(a.folder,key,selected,not a.dock_only)
    run("git","add","--",".github/candidates")
    if run("git","diff","--cached","--name-only"):
        run("git","commit","-m","Stage reviewed Firefox builds","--",".github/candidates")
    run("git","push","origin","HEAD:refs/heads/main")
    if a.publish:
        product="dock-only" if a.dock_only else "both" if a.dock and a.opener else "dock" if a.dock else "opener"
        print(run("gh","workflow","run","firefox.yml","--repo","akikuno/firefox-install","--ref","main","-f","action=release","-f","product="+product,"-f","expected="+run("git","rev-parse","HEAD")))


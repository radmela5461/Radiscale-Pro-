#!/usr/bin/env python3
"""Single rolling prerelease, one verified APK and EXE. Never delete Git tags."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = os.environ["GITHUB_REPOSITORY"]
TAG = "current"
# v0.2.0 predates the render-controller regression fix; never carry it forward.
BLOCKED = {"Radiscale_Pro_Desktop_v0.2.0_win64.exe"}
TITLE = "Radiscale Pro - Android & Windows"
PATTERNS = {
    "android": re.compile(r"Radiscale_Pro_v(\d+\.\d+\.\d+)_debug\.apk"),
    "windows": re.compile(r"Radiscale_Pro_Desktop_v(\d+\.\d+\.\d+)_win64\.exe"),
}
LEGACY = {"android": ("v0.7.1", "Radiscale_Pro_v0.7.1_debug.apk"), "windows": ("desktop-v0.1.0", "Radiscale_Pro_Desktop_v0.1.0_win64.exe")}
CLEANUP = {"v0.5.0", "v0.6.0", "v0.7.0", "v0.7.1", "desktop-v0.1.0"}

def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()

def releases():
    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"))
    return {r["tag_name"]: r for page in pages for r in page}

def current():
    r = releases().get(TAG)
    if r is None:
        raise RuntimeError("Rolling release not found")
    return r

def kind(name):
    return next((k for k,p in PATTERNS.items() if p.fullmatch(name)), None)

def version(name):
    return tuple(map(int,PATTERNS[kind(name)].fullmatch(name).group(1).split(".")))

def digest(path):
    with open(path,"rb") as f:
        return "sha256:"+hashlib.file_digest(f,"sha256").hexdigest()

def check_asset(asset, path):
    if asset["state"]!="uploaded" or asset["size"]!=path.stat().st_size or asset.get("digest")!=digest(path):
        raise RuntimeError("Uploaded asset verification failed: "+path.name)

def download_verified(tag,name,folder,release):
    asset=next(a for a in release["assets"] if a["name"]==name)
    gh("release","download",tag,"--repo",REPO,"--pattern",name,"--dir",str(folder))
    path=folder/name
    check_asset(asset,path)
    return path

def select_assets(r):
    result={}
    for a in r["assets"]:
        k=kind(a["name"])
        if k and a["name"] not in BLOCKED and a["state"]=="uploaded" and a.get("digest") and a["size"]>0:
            if k not in result or version(a["name"])>version(result[k]["name"]):
                result[k]=a
    return result

def update_notes(assets,tag):
    lines=["## Radiscale Pro | Guncel surum / Current release","",
           "Tek yayin, iki platform. / One rolling release, two platforms.","",
           "| Platform | Version | Download |","|---|---|---|"]
    for k,label in (("android","Android 8+ (64-bit)"),("windows","Windows 10/11 x64")):
        a=assets[k]; name=a["name"]; v=".".join(map(str,version(name)))
        lines.append(f"| {label} | v{v} | [{name}](https://github.com/{REPO}/releases/download/{tag}/{name}) |")
    lines+=["","### SHA-256"]
    for k in ("android","windows"):
        a=assets[k]; lines.append(f"- {a['name']}: {a['digest'].removeprefix('sha256:')}")
    lines+=["","Private testing prerelease. Android is debug-signed; Windows EXE is unsigned. Physical-device validation is incomplete. Android and Windows have independent version numbers. FFmpeg redistribution requires corresponding source and applicable license compliance.","","Stable download page: https://github.com/radmela5461/Radiscale-Pro-/releases . Source histories: main and desktop. Immutable releases are replaced by a new verified pair; the preceding release is removed only after both assets are verified."]
    return "\n".join(lines)+"\n"

def managed(tag):
    return tag=="current" or tag.startswith("rolling-") or tag in CLEANUP

def main():
    mode=sys.argv[1]
    if mode not in ("migrate","android","windows"):raise ValueError("Unknown mode")
    incoming=Path(sys.argv[2]) if mode!="migrate" else None
    if incoming and (kind(incoming.name)!=mode or not incoming.is_file() or not incoming.stat().st_size or incoming.name in BLOCKED):
        raise ValueError("Invalid or blocked incoming build")
    old=releases()
    published={tag:r for tag,r in old.items() if managed(tag) and not r["draft"]}
    chosen={}
    for tag,r in published.items():
        for k,a in select_assets(r).items():
            if k not in chosen or version(a["name"])>version(chosen[k][1]["name"]):
                chosen[k]=(tag,a)
    if not incoming and set(chosen)!={"android","windows"}:raise RuntimeError("Both platforms required")
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp);paths={}
        for k in ("android","windows"):
            previous=chosen.get(k)
            if incoming and mode==k and (previous is None or version(incoming.name)>version(previous[1]["name"])):
                paths[k]=incoming
            elif previous:
                tag,a=previous
                paths[k]=download_verified(tag,a["name"],folder,published[tag])
            else:raise RuntimeError("Missing "+k)
        keep={p.name for p in paths.values()}
        existing=next((tag for tag,r in published.items() if {a["name"] for a in r["assets"]}==keep and all(a.get("digest")==digest(paths[kind(a["name"])]) for a in r["assets"])),None)
        if existing:
            tag=existing
        else:
            # GitHub immutable release tags cannot be reused after deletion.
            versions="-".join(".".join(map(str,version(paths[k].name))) for k in ("android","windows"))
            tag="rolling-"+versions+"-"+os.environ.get("GITHUB_RUN_ID","manual")+"-"+os.environ.get("GITHUB_RUN_ATTEMPT","1")
            if tag in old:raise RuntimeError("Release attempt tag already exists; rerun with a new attempt")
            notes=update_notes({k:{"name":p.name,"digest":digest(p)} for k,p in paths.items()},tag)
            gh("release","create",tag,*map(str,paths.values()),"--repo",REPO,"--target","main","--title",TITLE,"--notes",notes,"--draft","--prerelease")
            draft=releases()[tag]
            if {a["name"] for a in draft["assets"]}!=keep:raise RuntimeError("Draft asset mismatch")
            for k,p in paths.items():check_asset(next(a for a in draft["assets"] if a["name"]==p.name),p)
            gh("release","edit",tag,"--repo",REPO,"--draft=false","--prerelease","--latest=false")
        r=releases()[tag]
        if r["draft"] or {a["name"] for a in r["assets"]}!=keep:raise RuntimeError("Published asset mismatch")
        for k,p in paths.items():
            verify=folder/("verify-"+k);verify.mkdir()
            a=next(a for a in r["assets"] if a["name"]==p.name)
            check_asset(a,p)
            download_verified(tag,p.name,verify,r)
        gh("release","edit",tag,"--repo",REPO,"--title",TITLE,"--notes",update_notes(select_assets(r),tag),"--prerelease","--latest=false")
        for previous in sorted(published):
            if previous!=tag:gh("release","delete",previous,"--repo",REPO,"--yes")
        final=releases()
        assert {t for t,r in final.items() if managed(t) and not r["draft"]}=={tag}
        print("Combined immutable-safe release verified:",tag,sorted(keep))

if __name__=="__main__":main()

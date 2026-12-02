"""Create a native desktop MSIX staging directory; never invent Store identity."""
import argparse, os, re, shutil, xml.etree.ElementTree as ET
from pathlib import Path

BASE = "http://schemas.microsoft.com/appx/manifest/foundation/windows10"
UAP = "http://schemas.microsoft.com/appx/manifest/uap/windows10"
UAP10 = UAP + "/10"
RESCAP = BASE + "/restrictedcapabilities"
for prefix, ns in (("", BASE), ("uap", UAP), ("uap10", UAP10), ("rescap", RESCAP)):
    ET.register_namespace(prefix, ns)
LANGS = ("en-US","tr-TR","ja-JP","zh-CN","ko-KR","ru-RU","de-DE","ar","fr-FR","it-IT","es-ES","pt-PT")
TEST = ("Radiscale.CIOnly", "CN=RadiscaleCIOnly", "Radiscale CI Test")
def config(env=os.environ, force_test=False):
    is_store=env.get("STORE_BUILD","false").lower()=="true" and not force_test
    version=env.get("STORE_VERSION") or "1.4.0.0"
    if not re.fullmatch(r"\d+\.\d+\.\d+\.0", version):
        raise ValueError("Package version must have four components and end in .0")
    numbers=tuple(map(int,version.split(".")))
    if not 1<=numbers[0]<=65535 or any(n>65535 for n in numbers):
        raise ValueError("Invalid package version")
    version=".".join(map(str,numbers))
    if is_store:
        name,publisher,display=(env.get(k,"").strip() for k in ("STORE_NAME","STORE_PUBLISHER","STORE_DISPLAY"))
        if not re.fullmatch(r"[A-Za-z0-9.-]{3,50}",name) or not publisher.startswith("CN=") or len(publisher)>8192 or not display or len(display)>256:
            raise ValueError("Supply the exact three values from Partner Center Product identity")
        if name==TEST[0] or publisher==TEST[1] or display==TEST[2]:
            raise ValueError("Test identity cannot be used for Store submission")
        if env.get("LICENSE_REVIEW","false").lower()!="true":
            raise ValueError("Redistribution review is required before exporting a Store candidate")
    else:
        name,publisher,display=TEST
    return name,publisher,display,version,is_store
def sub(parent,tag,attrs=None,text=None,ns=BASE):
    node=ET.SubElement(parent,f"{{{ns}}}{tag}",attrs or {})
    node.text=text
    return node
def manifest(cfg):
    name,publisher,display,version,is_store=cfg
    title="Radiscale Pro" if is_store else "Radiscale Pro (CI Test)"
    root=ET.Element(f"{{{BASE}}}Package",{"IgnorableNamespaces":"uap uap10 rescap"})
    sub(root,"Identity",{"Name":name,"Publisher":publisher,"Version":version,"ProcessorArchitecture":"x64"})
    p=sub(root,"Properties")
    sub(p,"DisplayName",text=title);sub(p,"PublisherDisplayName",text=display)
    sub(p,"Description",text="Local video enhancement and upscaling.")
    sub(p,"Logo",text=r"Assets\StoreLogo.png")
    r=sub(root,"Resources")
    for lang in LANGS:sub(r,"Resource",{"Language":lang})
    d=sub(root,"Dependencies")
    sub(d,"TargetDeviceFamily",{"Name":"Windows.Desktop","MinVersion":"10.0.19041.0","MaxVersionTested":"10.0.19041.0"})
    apps=sub(root,"Applications")
    a=sub(apps,"Application",{"Id":"RadiscalePro","Executable":r"App\RadiscalePro.exe",f"{{{UAP10}}}RuntimeBehavior":"packagedClassicApp",f"{{{UAP10}}}TrustLevel":"mediumIL"})
    sub(a,"VisualElements",{"DisplayName":title,"Description":"Local video enhancement and upscaling.","Square150x150Logo":r"Assets\Square150x150Logo.png","Square44x44Logo":r"Assets\Square44x44Logo.png","BackgroundColor":"transparent"},ns=UAP)
    caps=sub(root,"Capabilities")
    sub(caps,"Capability",{"Name":"runFullTrust"},ns=RESCAP)
    return ET.ElementTree(root)
def stage(cfg,out):
    from PIL import Image
    src=Path("dist/RadiscalePro")
    if not (src/"RadiscalePro.exe").is_file():raise FileNotFoundError("Build native app first")
    if not all((src/"_internal"/f).is_file() for f in ("ffmpeg.exe","ffprobe.exe")):raise FileNotFoundError("Bundled media tools missing")
    if out.exists():shutil.rmtree(out)
    shutil.copytree(src,out/"App")
    assets=out/"Assets";assets.mkdir()
    with Image.open("desktop/assets/radiscale_logo.png") as icon:
        for filename,size in (("StoreLogo.png",50),("Square150x150Logo.png",150),("Square44x44Logo.png",44)):
            icon.convert("RGBA").resize((size,size),Image.Resampling.LANCZOS).save(assets/filename)
    licenses=out/"Notices";shutil.copytree("store-notices",licenses)
    shutil.copy2("store/THIRD_PARTY.md",licenses/"THIRD_PARTY.md")
    manifest(cfg).write(out/"AppxManifest.xml",encoding="utf-8",xml_declaration=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--validate-only",action="store_true");p.add_argument("--test-identity",action="store_true");p.add_argument("--stage",type=Path,default=Path("store-stage"))
    a=p.parse_args();cfg=config(force_test=a.test_identity)
    print("Mode:", "Store candidate" if cfg[-1] else "CI test only", "Version:",cfg[3])
    if not a.validate_only:stage(cfg,a.stage)
if __name__=="__main__":main()

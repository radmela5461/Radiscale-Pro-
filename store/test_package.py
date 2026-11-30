import unittest,xml.etree.ElementTree as ET
from package_msix import config,manifest,BASE,UAP10,RESCAP,TEST
class ManifestTests(unittest.TestCase):
    def test_default_is_not_store(self):
        cfg=config({});self.assertEqual(cfg[:3],TEST);self.assertFalse(cfg[-1])
        root=manifest(cfg).getroot()
        self.assertEqual(root.find(f"{{{BASE}}}Identity").attrib["ProcessorArchitecture"],"x64")
    def test_store_requires_identity_and_review(self):
        with self.assertRaises(ValueError):config({"STORE_BUILD":"true"})
        env={"STORE_BUILD":"true","STORE_NAME":"Example.Test","STORE_PUBLISHER":"CN=Test & Example","STORE_DISPLAY":"Example & Test"}
        with self.assertRaises(ValueError):config(env)
        env["LICENSE_REVIEW"]="true";cfg=config(env);self.assertTrue(cfg[-1])
        root=ET.fromstring(ET.tostring(manifest(cfg).getroot()))
        self.assertEqual(root.find(f"{{{BASE}}}Identity").get("Publisher"),env["STORE_PUBLISHER"])
        self.assertEqual(root.find(f".//{{{BASE}}}Application").get(f"{{{UAP10}}}TrustLevel"),"mediumIL")
        self.assertEqual(root.find(f".//{{{RESCAP}}}Capability").get("Name"),"runFullTrust")
        self.assertEqual(config(env,True)[:3],TEST)
    def test_versions(self):
        for v in ("0.4.0.0","1.4.0.1","65536.0.0.0","1.4.0"):
            with self.assertRaises(ValueError):config({"STORE_VERSION":v})
if __name__=="__main__":unittest.main()

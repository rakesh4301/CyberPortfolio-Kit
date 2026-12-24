import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
class KitTests(unittest.TestCase):
 def test_email_flag(self): self.assertTrue(app.scan({"problem":"mail me at test@example.com"}))
 def test_ip_flag(self): self.assertTrue(app.scan({"sample_data":"host 10.0.0.8"}))
 def test_secret_flag(self): self.assertTrue(app.scan({"decisions":"api_key=AbCdEf1234567890"}))
 def test_clean_text(self): self.assertEqual([],app.scan({"problem":"synthetic fixture only"}))
 def test_readme_sections(self):
  doc=app.make_readme({"title":"Demo","problem":"A problem","limitations":"Not production"})
  self.assertIn("## Problem",doc); self.assertIn("## Limitations",doc); self.assertIn("## Reproducible demo",doc)
 def test_html_escapes(self):
  page=app.make_html({"title":"<script>alert(1)</script>"})
  self.assertNotIn("<script>alert(1)</script>",page)
  self.assertIn("&lt;script&gt;",page)
 def test_mobile_number_flag(self):
    self.assertTrue(
        app.scan({"problem": "Contact 9876543210"})
    )

 def test_mac_address_flag(self):
    self.assertTrue(
        app.scan({"problem": "MAC AA:BB:CC:11:22:33"})
    )

 def test_aws_key_flag(self):
    self.assertTrue(
        app.scan({"problem": "AKIA1234567890ABCDEF"})
    )

 def test_personal_path_flag(self):
    self.assertTrue(
        app.scan({"problem": r"C:\Users\Rakesh\project"})
    )
 def test_quality_score_maximum(self):
    project = {
        key: "Completed content"
        for key in app.QUALITY_SECTIONS
    }

    result = app.assess_quality(project)

    self.assertEqual(result["score"], 100)
    self.assertEqual(result["missing"], [])

 def test_quality_missing_screenshot(self):
    project = {
        key: "Completed content"
        for key in app.QUALITY_SECTIONS
    }

    project["screenshots"] = "Add a screenshot captured from your own running local demo."

    result = app.assess_quality(project)

    self.assertEqual(result["score"], 85)
    self.assertEqual(len(result["missing"]), 1)

 def test_quality_unsupported_claim(self):
    project = {
        "claims": "This application is 100% secure."
    }

    result = app.assess_quality(project)

    self.assertTrue(
        any("100% secure" in warning for warning in result["warnings"])
    )
if __name__=="__main__": unittest.main()

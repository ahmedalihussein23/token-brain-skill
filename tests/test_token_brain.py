import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"));import token_brain

class TokenBrainTests(unittest.TestCase):
 def test_relevance_and_budget(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"context_loader.py").write_text("def context_budget(): return 'context'\n")
   (root/"unrelated.md").write_text("sunset sea story\n")
   r=token_brain.plan(root,"context budget",20)
   self.assertEqual([x["path"] for x in r["selected"]],["context_loader.py"])
   self.assertLessEqual(r["estimated_used_units"],20)
 def test_secret_and_private_paths_are_excluded_and_not_printed(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/".env").write_text("SUPER_SECRET_DONT_OUTPUT")
   (root/"private").mkdir();(root/"private"/"notes.py").write_text("context private data")
   (root/"safe.py").write_text("context public test")
   result=token_brain.plan(root,"context",100)
   rendered=json.dumps(result)
   self.assertNotIn(".env",rendered);self.assertNotIn("SUPER_SECRET",rendered);self.assertNotIn("private/notes.py",rendered)
   self.assertTrue(result["content_printed"] is False)
 def test_symlink_binary_oversize_and_budget_limits(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"context.py").write_text("context "*40);(root/"big.py").write_text("context "*40000);(root/"blob.py").write_bytes(b"context\x00secret")
   (root/"link.py").symlink_to(root/"context.py")
   r=token_brain.plan(root,"context",5)
   self.assertEqual(r["selected"],[]);self.assertNotIn("big.py",json.dumps(r));self.assertNotIn("link.py",json.dumps(r))
 def test_cli_requires_existing_root_and_three_fixture_files_present(self):
  self.assertEqual(len(list((ROOT/"examples/sample_project").rglob("*.py"))),2)
  with self.assertRaises(ValueError):token_brain.plan(Path("/missing/root"),"query",10)

if __name__=="__main__":unittest.main()

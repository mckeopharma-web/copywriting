#!/usr/bin/env python3
"""Regression test for the full-document contract and immutable review scope."""
import tempfile
import unittest
from pathlib import Path
import claim_loop_topology_preserving_v12 as loop

class ScopeTests(unittest.TestCase):
    def test_scoped_materialisation(self):
        old_root=loop.ROOT
        try:
            with tempfile.TemporaryDirectory() as d:
                loop.ROOT=Path(d)
                full='<html><head></head><body><section id="hero"></section></body></html>'
                samples={"index.html":full,"expertises/agentic-ai/generated/agentic-ai.html":full,
                         "expertises/agentic-ai/generated/agentic-ai.part-1.html":'<section id="hero">Fragment</section>',
                         "templates/saas-landing-page/v1/mickael-umt.com.html":full,
                         "reviews/videos/nadia/mickael-umt.com.html":full}
                for name,content in samples.items():
                    path=loop.ROOT/name
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_text(content,encoding="utf-8")
                docs, excluded=loop.discover_html()
                self.assertEqual(len(docs),2)
                self.assertEqual(len(excluded),3)
                for path in docs:
                    self.assertEqual(loop.process(path)["gate"],"PASS")
                    self.assertIn("data-claim-loop-version",path.read_text())
                self.assertEqual(loop.discover_html()[1],excluded)
                (loop.ROOT/"unexpected.html").write_text("<section>Unknown fragment</section>")
                with self.assertRaisesRegex(RuntimeError,"unclassified HTML fragment"):
                    loop.discover_html()
        finally:
            loop.ROOT=old_root

if __name__=="__main__":
    unittest.main()

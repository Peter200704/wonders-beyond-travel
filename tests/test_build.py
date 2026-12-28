from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import unittest

import build


class LocalReferenceCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.references.append(value)


class StaticSiteBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()

    def test_project_pages_paths_include_repository_prefix(self):
        self.assertEqual(build.site_path("/journal/"), "/wonders-beyond-travel/journal/")
        homepage = (build.OUTPUT_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/wonders-beyond-travel/assets/site.css"', homepage)
        self.assertIn(
            '<link rel="canonical" href="https://peter200704.github.io/wonders-beyond-travel/">',
            homepage,
        )

    def test_demo_story_is_rendered_as_a_labeled_article(self):
        article = (
            build.OUTPUT_DIR / "journal" / "slow-mornings-in-kyoto" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("Design demo", article)
        self.assertIn("not a firsthand report", article)
        self.assertIn('property="og:type" content="article"', article)
        self.assertIn('"@type": "BlogPosting"', article)

    def test_search_feed_and_sitemap_are_generated(self):
        journal = (build.OUTPUT_DIR / "journal" / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-post-search', journal)
        self.assertIn('data-category-filter="City guides"', journal)
        self.assertTrue((build.OUTPUT_DIR / "feed.xml").is_file())
        self.assertTrue((build.OUTPUT_DIR / "sitemap.xml").is_file())
        self.assertTrue((build.OUTPUT_DIR / "robots.txt").is_file())
        ET.parse(build.OUTPUT_DIR / "feed.xml")
        ET.parse(build.OUTPUT_DIR / "sitemap.xml")

    def test_internal_links_and_assets_resolve(self):
        prefix = f"/{build.SITE_BASE_PATH}" if build.SITE_BASE_PATH else ""
        for page in build.OUTPUT_DIR.rglob("*.html"):
            collector = LocalReferenceCollector()
            collector.feed(page.read_text(encoding="utf-8"))
            for reference in collector.references:
                parsed = urlsplit(reference)
                if parsed.scheme or not parsed.path:
                    continue
                path = unquote(parsed.path)
                if prefix and path.startswith(prefix):
                    path = path[len(prefix):] or "/"
                target = build.OUTPUT_DIR / path.lstrip("/")
                if path.endswith("/") or not target.suffix:
                    target = target / "index.html"
                self.assertTrue(target.is_file(), f"{page}: {reference} does not resolve")


if __name__ == "__main__":
    unittest.main()

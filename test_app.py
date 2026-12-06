import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

from app import build_slides, deck_markdown


class DeckTests(AppCase):
    def test_slides_have_seven_parts(self):
        slides = build_slides({"company": "Umurava", "problem": "Hiring is slow",
                               "solution": "A talent marketplace"})
        self.assertEqual(len(slides), 7)
        self.assertEqual(slides[0][0], "Umurava")

    def test_markdown_contains_company_and_sections(self):
        text = deck_markdown({"company": "Umurava", "problem": "Hiring is slow",
                              "solution": "A talent marketplace"})
        self.assertIn("# Umurava", text)
        self.assertIn("## The ask", text)

    def test_generate_creates_deck(self):
        r = self.c.post("/generate", data={"company": "Soma", "problem": "Books are expensive",
                                           "solution": "Shared digital library"})
        self.assertEqual(r.status_code, 302)
        self.assertIn(b"Soma", self.c.get(r.headers["Location"]).data)

    def test_generate_requires_core_fields(self):
        r = self.c.post("/generate", data={"company": "Empty"})
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"are required", r.data)

    def test_markdown_route(self):
        self.c.post("/generate", data={"company": "Soma", "problem": "P", "solution": "S"})
        r = self.c.get("/decks/1.md")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"pitch deck", r.data)

r"""
Automatic tests. Run:  .venv\Scripts\python.exe -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from detector import analyze, edit_distance  # noqa: E402
from url_tools import registered_domain, split_url  # noqa: E402

REAL = [
    "https://www.google.com/search?q=python",
    "https://accounts.google.com/signin",
    "https://github.com/pallets/flask",
    "https://www.onlinesbi.sbi/",
    "https://en.wikipedia.org/wiki/Phishing",
    "https://www.amazon.in/gp/cart",
    "https://www.irctc.co.in/nget/train-search",
    "https://stackoverflow.com/questions/1",
    "https://www.vtu.ac.in/",
    "https://www.bbc.co.uk/news",
    "https://docs.python.org/3/",
    "https://sbi.bank.in/",
]

FAKE = [
    "http://paypa1.com/login",
    "http://sbi-kyc-update.xyz/verify",
    "https://www.google.com@evil-site.ru/login",
    "http://192.168.10.5/hdfc/login.php",
    "https://secure-login.paypal.com.account-verify.top/webscr",
    "http://amaz0n-offers.in/claim-gift",
    "https://hdfc-netbanking-alert.web.app/",
    "http://irctc-refund.online/form",
    "https://xn--pple-43d.com/",
    "http://www.free-recharge-jio.tk/",
    "https://download-sbi-yono.com/app/SBI_YONO.apk",
    "https://www.facebok.com/",
    "https://instagram-verify-badge.com/login",
]


class TestUrlParts(unittest.TestCase):
    def test_registered_domain(self):
        self.assertEqual(registered_domain("www.sbi.co.in"), "sbi.co.in")
        self.assertEqual(registered_domain("login.paypal.com.secure-check.xyz"), "secure-check.xyz")
        self.assertEqual(registered_domain("fake-bank.web.app"), "fake-bank.web.app")
        self.assertEqual(registered_domain("sbi.bank.in"), "sbi.bank.in")

    def test_at_sign_trick(self):
        p = split_url("https://www.google.com@evil.ru/x")
        self.assertEqual(p["registered_domain"], "evil.ru")
        self.assertTrue(p["userinfo"])

    def test_no_scheme(self):
        self.assertEqual(split_url("paypal.com/login")["registered_domain"], "paypal.com")

    def test_edit_distance(self):
        self.assertEqual(edit_distance("facebok", "facebook"), 1)
        self.assertEqual(edit_distance("google", "google"), 0)


class TestDetector(unittest.TestCase):
    def test_real_sites_are_safe(self):
        for url in REAL:
            with self.subTest(url=url):
                self.assertEqual(analyze(url)["verdict"], "Looks safe")

    def test_fake_sites_are_caught(self):
        for url in FAKE:
            with self.subTest(url=url):
                self.assertEqual(analyze(url)["verdict"], "Likely phishing")

    def test_short_link_is_suspicious(self):
        self.assertEqual(analyze("https://bit.ly/3xYz12")["verdict"], "Suspicious")

    def test_redirect_on_trusted_site_is_suspicious(self):
        self.assertEqual(analyze("https://www.google.com/url?q=http://evil.xyz")["verdict"], "Suspicious")

    def test_bad_input(self):
        for bad in ["", "   ", "not a url", "x" * 3000]:
            with self.subTest(bad=bad[:20]):
                self.assertFalse(analyze(bad)["ok"])

    def test_reasons_given(self):
        r = analyze("http://paypa1.com/login")
        self.assertTrue(any("paypal.com" in f["title"] for f in r["flags"]))


class TestWebApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test.db"
        from app import app
        database.init_db()
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        import database
        database.DB_PATH.unlink(missing_ok=True)

    def test_pages_load(self):
        for page in ["/", "/learn", "/quiz", "/dashboard", "/how"]:
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_check_form(self):
        res = self.client.post("/check", data={"url": "http://paypa1.com/login"})
        self.assertIn(b"Likely phishing", res.data)

    def test_bulk(self):
        res = self.client.post("/bulk", data={"urls": "https://github.com\nhttp://paypa1.com\nnot a url"})
        self.assertIn(b"Checked 3 links", res.data)

    def test_api(self):
        res = self.client.post("/api/check", json={"url": "https://www.onlinesbi.sbi/"})
        self.assertEqual(res.get_json()["verdict"], "Looks safe")
        self.assertEqual(self.client.post("/api/check", json={}).status_code, 400)

    def test_quiz_scoring(self):
        from quiz_data import QUESTIONS
        answers = {f"q{i}": str(q["answer"]) for i, q in enumerate(QUESTIONS)}
        res = self.client.post("/quiz", data={**answers, "name": "Tester"})
        self.assertIn(f"{len(QUESTIONS)} / {len(QUESTIONS)}".encode(), res.data)

    def test_html_is_escaped(self):
        res = self.client.post("/check", data={"url": "http://x.com/<script>alert(1)</script>"})
        self.assertNotIn(b"<script>alert(1)</script>", res.data)


if __name__ == "__main__":
    unittest.main()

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
        for bad in ["", "   ", "not a url", "x" * 3000, "http://[abc", "t[):~0N%/ $g", "\x00"]:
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
        for page in ["/", "/learn", "/quiz", "/dashboard", "/how", "/ask"]:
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

    def test_ask_page(self):
        res = self.client.post("/ask", data={"q": "which algorithm did you use"})
        self.assertIn(b"Random Forest", res.data)
        res = self.client.post("/ask", data={"q": "<script>alert(1)</script>"})
        self.assertNotIn(b"<script>alert(1)</script>", res.data)

    def test_ask_api(self):
        r = self.client.post("/api/ask", json={"q": "why is accuracy only 88"}).get_json()
        self.assertTrue(r["found"])
        self.assertEqual(r["id"], "shortcut")
        self.assertEqual(self.client.post("/api/ask", json={}).status_code, 400)


class TestSecurity(unittest.TestCase):
    """The website must not crash on odd input and must refuse tricks from other websites."""

    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test_sec.db"
        from app import app
        database.init_db()
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        import database
        database.DB_PATH.unlink(missing_ok=True)

    def test_odd_input_never_crashes(self):
        for u in ["http://[abc", "http://a.com:99999/", "javascript:alert(1)", "http://\u202egoogle.com", "%00"]:
            with self.subTest(u=u):
                self.assertLess(self.client.post("/check", data={"url": u}).status_code, 500)
                self.assertLess(self.client.post("/api/check", json={"url": u}).status_code, 500)
        self.assertEqual(self.client.post("/bulk", data={"urls": "http://[abc\ngithub.com"}).status_code, 200)

    def test_api_rejects_non_object_json(self):
        for body in ([1, 2], "text", 5, True, None):
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/api/check", json=body).status_code, 400)
                self.assertEqual(self.client.post("/api/ask", json=body).status_code, 400)

    def test_forms_from_other_websites_are_blocked(self):
        res = self.client.post("/history/clear", headers={"Origin": "https://evil.example"})
        self.assertEqual(res.status_code, 403)
        res = self.client.post("/history/clear", headers={"Origin": "null"})
        self.assertEqual(res.status_code, 403)
        res = self.client.post("/history/clear", headers={"Origin": "http://localhost"})
        self.assertEqual(res.status_code, 302)

    def test_wrong_host_is_refused(self):
        self.assertEqual(self.client.get("/", headers={"Host": "evil.example"}).status_code, 400)

    def test_security_headers(self):
        h = self.client.get("/").headers
        self.assertIn("script-src 'self'", h["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", h["Content-Security-Policy"])
        self.assertEqual(h["X-Frame-Options"], "DENY")
        self.assertEqual(h["X-Content-Type-Options"], "nosniff")

    def test_no_inline_scripts(self):
        # The strict policy blocks inline JavaScript, so none of our pages may use it.
        for page in ["/", "/learn", "/quiz", "/dashboard", "/how", "/ask"]:
            with self.subTest(page=page):
                html = self.client.get(page).get_data(as_text=True)
                self.assertNotRegex(html, r"<script>|<script [^>]*>[^<]|\son[a-z]+=")

    def test_errors_are_friendly(self):
        self.assertIn(b"Use the form", self.client.get("/check").data)


class TestVisitorMode(unittest.TestCase):
    """share.ps1 gives a public link. Visitors may use the site but never see, change or fill the history."""
    VISITOR = {"Cf-Connecting-IP": "203.0.113.7"}
    PUBLIC_URL = "https://demo-link.trycloudflare.com"

    @classmethod
    def setUpClass(cls):
        import database
        database.DB_PATH = Path(__file__).parent / "test_vis.db"
        import app as app_module
        database.init_db()
        cls.db, cls.app_module = database, app_module
        cls.client = app_module.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.app_module.app.config["PUBLIC"] = False
        cls.db.DB_PATH.unlink(missing_ok=True)

    def setUp(self):
        self.app_module.app.config["PUBLIC"] = True
        self.app_module._hits.clear()

    def visit(self, method, path, ip="203.0.113.7", **kw):
        return self.client.open(path, method=method, base_url=self.PUBLIC_URL,
                                headers={"Cf-Connecting-IP": ip}, **kw)

    def test_normal_mode_refuses_tunnels(self):
        self.app_module.app.config["PUBLIC"] = False
        self.assertEqual(self.visit("GET", "/").status_code, 400)
        self.assertEqual(self.client.get("/", headers={"X-Forwarded-For": "203.0.113.7"}).status_code, 400)
        self.assertEqual(self.client.get("/", base_url=self.PUBLIC_URL).status_code, 400)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_other_addresses_refused_while_sharing(self):
        self.assertEqual(self.client.get("/", base_url="http://evil.example", headers=self.VISITOR).status_code, 400)

    def test_visitor_can_use_site_but_nothing_is_saved(self):
        before = self.db.stats()
        home = self.visit("GET", "/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Live demo", home.data)
        res = self.visit("POST", "/check", data={"url": "http://paypa1.com/login"})
        self.assertIn(b"Likely phishing", res.data)
        self.assertEqual(self.visit("POST", "/bulk", data={"urls": "github.com\npaypa1.com"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/quiz", data={"name": "Visitor", "q0": "1"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/api/ask", json={"q": "which algorithm"}).status_code, 200)
        after = self.db.stats()
        self.assertEqual((after["total"], after["quiz_count"]), (before["total"], before["quiz_count"]))

    def test_visitor_cannot_see_or_clear_history(self):
        self.client.post("/check", data={"url": "http://secret-owner-link.example/reset"})   # the owner, at the laptop
        res = self.visit("GET", "/dashboard")
        self.assertEqual(res.status_code, 403)
        self.assertNotIn(b"secret-owner-link", res.data)
        self.assertEqual(self.visit("POST", "/history/clear").status_code, 403)
        self.assertGreaterEqual(self.db.stats()["total"], 1)
        self.assertIn(b"secret-owner-link", self.client.get("/dashboard").data)   # the owner still sees it

    def test_visitor_rate_limit(self):
        for _ in range(self.app_module.VISITOR_POST_LIMIT):
            self.assertEqual(self.visit("POST", "/api/check", json={"url": "github.com"}).status_code, 200)
        self.assertEqual(self.visit("POST", "/api/check", json={"url": "github.com"}).status_code, 429)
        self.assertEqual(self.visit("POST", "/api/check", ip="198.51.100.9", json={"url": "github.com"}).status_code, 200)
        for _ in range(self.app_module.VISITOR_POST_LIMIT + 5):   # the owner is never limited
            self.assertEqual(self.client.post("/api/check", json={"url": "github.com"}).status_code, 200)


class TestAskBot(unittest.TestCase):
    """The answer bot must pick the right checked answer, and say "I don't know" to off-topic questions."""

    def test_questions_match(self):
        from assistant import ask
        cases = {
            "wt algo u used": "algorithm", "which ML model is used": "algorithm",
            "explain random forest simply": "random_forest", "what is tf idf": "tfidf",
            "why two algorithms": "ensemble", "what are the features": "features",
            "what are the 18 rules": "rules", "how do you calculate the risk": "score",
            "how did u pick 35 and 65": "thresholds", "what is the real owner of a link": "owner",
            "what dataset": "dataset", "why is accuracy low compared to papers": "shortcut",
            "accuracy of the model": "results", "difference between precision and recall": "metrics_meaning",
            "live test results": "live_test", "why false positives": "false_alarms",
            "is my data sent anywhere": "privacy", "is https enough": "https",
            "how is it different from virustotal": "unique", "limitations of your project": "limits",
            "future work": "future", "what database u used": "database", "who is your guide": "team",
        }
        for q, want in cases.items():
            with self.subTest(q=q):
                r = ask(q)
                self.assertTrue(r["found"])
                self.assertEqual(r["id"], want)

    def test_off_topic_is_refused(self):
        from assistant import ask
        for q in ["what is the capital of france", "who won the ipl", "how to cook biryani", "tell me a joke"]:
            with self.subTest(q=q):
                self.assertFalse(ask(q)["found"])
        self.assertFalse(ask("")["ok"])

    def test_code_samples_are_real(self):
        from assistant import KB, code_snippet
        for e in KB:
            for file, name, start, n in e.get("code", []):
                with self.subTest(id=e["id"], file=file, name=name):
                    self.assertIsNotNone(code_snippet(file, name, start, n))

    def test_pages_exist(self):
        from app import app
        from assistant import KB
        endpoints = set(app.view_functions)
        for e in KB:
            if e.get("page"):
                self.assertIn(e["page"], endpoints)

    def test_numbers_match_metrics(self):
        import json
        from assistant import KB
        m = json.loads((Path(__file__).resolve().parent.parent / "models" / "metrics.json").read_text())
        ens = m["models"]["CyberShield ensemble (average of both)"]
        text = next(e["answer"] for e in KB if e["id"] == "results")
        for key in ("accuracy", "precision", "recall"):
            self.assertIn(f"{ens[key] * 100:.1f}%", text)
        self.assertIn(f"{m['test_size']:,}", text)

    def test_answer_html_is_escaped(self):
        from assistant import to_html
        self.assertNotIn("<script>", str(to_html("**hi** <script>x</script>")))


if __name__ == "__main__":
    unittest.main()

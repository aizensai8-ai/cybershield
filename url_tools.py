"""
url_tools.py - breaks a URL into its parts and turns it into numbers.

Nothing here ever opens or visits the URL. We only read the text of the link.
"""

import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlsplit

# Endings that need 3 parts to name the owner, e.g. "sbi.co.in", "bbc.co.uk".
SECOND_LEVEL = {"co", "com", "org", "net", "gov", "edu", "ac", "nic", "res",
                "gen", "firm", "ind", "ne", "or", "go", "mil", "info",
                "bank", "fin"}  # RBI's new ".bank.in" bank domains

# Free website builders / hosting. Anyone can make "anything.web.app",
# so the real owner is the part before the platform name.
FREE_HOSTS = {
    "web.app", "firebaseapp.com", "repl.co", "replit.dev", "glitch.me",
    "github.io", "gitlab.io", "netlify.app", "vercel.app", "pages.dev",
    "workers.dev", "herokuapp.com", "blogspot.com", "weebly.com", "wixsite.com",
    "000webhostapp.com", "sites.google.com", "azurewebsites.net",
    "onrender.com", "ngrok.io", "ngrok-free.app", "wordpress.com",
    "square.site", "godaddysites.com", "webflow.io", "framer.app",
    "start.page", "my.canva.site", "ipfs.io", "r2.dev", "surge.sh",
}

SUSPICIOUS_WORDS = [
    "login", "log-in", "signin", "sign-in", "verify", "verification", "update",
    "secure", "security", "account", "banking", "confirm", "password", "wallet",
    "kyc", "otp", "reward", "bonus", "free", "gift", "prize", "lucky", "claim",
    "unlock", "suspend", "limited", "alert", "support", "helpdesk", "refund",
    "invoice", "payment", "recover", "authenticate", "webscr", "customer",
]

VOWELS = set("aeiou")

# Brand word -> the real websites that brand owns. Used to catch
# "paypal-secure-login.xyz" (says PayPal, but PayPal does not own it).
BRANDS = {
    "google": ["google.com", "google.co.in", "youtube.com", "gmail.com", "blogspot.com", "goo.gl"],
    "youtube": ["youtube.com", "youtu.be"],
    "gmail": ["gmail.com", "google.com"],
    "facebook": ["facebook.com", "fb.com", "fb.me"],
    "instagram": ["instagram.com"],
    "whatsapp": ["whatsapp.com", "whatsapp.net", "wa.me"],
    "amazon": ["amazon.com", "amazon.in", "amazon.co.uk", "amazonaws.com", "amzn.to"],
    "flipkart": ["flipkart.com"],
    "paypal": ["paypal.com", "paypal.me"],
    "apple": ["apple.com", "icloud.com"],
    "icloud": ["icloud.com", "apple.com"],
    "microsoft": ["microsoft.com", "live.com", "office.com", "outlook.com", "microsoftonline.com", "azure.com", "bing.com"],
    "outlook": ["outlook.com", "live.com", "microsoft.com", "office.com"],
    "office365": ["office.com", "microsoft.com"],
    "netflix": ["netflix.com"],
    "linkedin": ["linkedin.com"],
    "twitter": ["twitter.com", "x.com", "t.co"],
    "github": ["github.com", "github.io"],
    "wikipedia": ["wikipedia.org"],
    "yahoo": ["yahoo.com"],
    "dropbox": ["dropbox.com"],
    "adobe": ["adobe.com"],
    "telegram": ["telegram.org", "t.me"],
    "discord": ["discord.com", "discord.gg"],
    "binance": ["binance.com"],
    "coinbase": ["coinbase.com"],
    "metamask": ["metamask.io"],
    "steam": ["steampowered.com", "steamcommunity.com"],
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com"],
    "onlinesbi": ["onlinesbi.sbi", "sbi.co.in"],
    "hdfc": ["hdfcbank.com", "hdfc.com", "hdfcbank.bank.in"],
    "icici": ["icicibank.com", "icici.bank.in"],
    "axisbank": ["axisbank.com", "axis.bank.in"],
    "kotak": ["kotak.com"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "irctc": ["irctc.co.in"],
    "uidai": ["uidai.gov.in"],
    "aadhaar": ["uidai.gov.in"],
    "incometax": ["incometax.gov.in"],
    "npci": ["npci.org.in"],
    "airtel": ["airtel.in"],
    "myntra": ["myntra.com"],
    "swiggy": ["swiggy.com"],
    "zomato": ["zomato.com"],
    "chase": ["chase.com"],
    "wellsfargo": ["wellsfargo.com"],
    "bankofamerica": ["bankofamerica.com"],
}

# Every official domain above, plus a few more well-known sites.
TRUSTED_DOMAINS = {d for doms in BRANDS.values() for d in doms} | {
    "x.com", "reddit.com", "stackoverflow.com", "openai.com", "anthropic.com",
    "claude.ai", "zoom.us", "jio.com", "india.gov.in", "digilocker.gov.in",
    "vtu.ac.in", "cybercrime.gov.in", "python.org", "w3schools.com",
    "geeksforgeeks.org", "kaggle.com",
}


def add_scheme(url):
    """People often type 'paypal.com' without http://. Add one so we can parse it."""
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def is_ip(host):
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        # Also catch hex / number-only hosts like 0x7f000001 or 3232235777
        return bool(re.fullmatch(r"(0x[0-9a-f]+|\d+)", host))


def clean_host(host):
    """Lower-case the host and drop a leading 'www.' (it tells us nothing)."""
    host = (host or "").lower().strip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def registered_domain(host):
    """
    The part of the host that someone actually bought / owns.
    'login.paypal.com.secure-check.xyz' -> 'secure-check.xyz'
    'www.sbi.co.in'                     -> 'sbi.co.in'
    'fake-bank.web.app'                 -> 'fake-bank.web.app'
    """
    host = clean_host(host)
    if not host or is_ip(host):
        return host
    for platform in FREE_HOSTS:
        if host == platform:
            return host
        if host.endswith("." + platform):
            before = host[: -len(platform) - 1].split(".")
            return before[-1] + "." + platform
    labels = host.split(".")
    if len(labels) >= 3 and labels[-2] in SECOND_LEVEL and len(labels[-1]) == 2:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def split_url(url):
    """Return a dict with every part of the URL, used by the rules and the web page."""
    raw = url.strip()
    full = add_scheme(raw)
    try:
        parts = urlsplit(full)
        host = parts.hostname or ""
        port = parts.port
    except ValueError:
        # Broken brackets or port, e.g. "http://[abc". Drop the brackets and read it as plain text.
        parts = urlsplit(full.replace("[", "").replace("]", ""))
        host, port = (parts.netloc.split("@")[-1].split(":")[0]).lower(), None

    host = host.lower()
    reg = registered_domain(host)
    plain_host = clean_host(host)
    sub = plain_host[: -len(reg)].rstrip(".") if reg and plain_host.endswith(reg) else ""
    tld = reg.split(".")[-1] if reg and not is_ip(reg) else ""
    return {
        "raw": raw,
        "scheme": parts.scheme.lower(),
        "typed_scheme": raw.lower().split("://")[0] if "://" in raw else "",
        "userinfo": parts.netloc.rsplit("@", 1)[0] if "@" in parts.netloc else "",
        "host": host,
        "plain_host": plain_host,
        "subdomain": sub,
        "registered_domain": reg,
        "domain_name": reg[: -len(tld) - 1] if tld else reg,
        "tld": tld,
        "port": port,
        "path": parts.path,
        "query": parts.query,
        "fragment": parts.fragment,
    }


def entropy(text):
    """How random the letters look. 'google' is low, 'xk7q2zr9' is high."""
    if not text:
        return 0.0
    counts = Counter(text)
    n = len(text)
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def longest_consonant_run(text):
    best = run = 0
    for ch in text:
        if ch.isalpha() and ch not in VOWELS:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


# Order matters: the model is trained on the numbers in exactly this order.
FEATURE_NAMES = [
    "host_length", "num_dots", "num_subdomains", "num_hyphens", "num_digits",
    "digit_ratio", "is_ip", "has_punycode", "tld_length", "domain_name_length",
    "host_entropy", "vowel_ratio", "longest_label", "longest_consonant_run",
    "suspicious_words", "brand_in_host_not_owner", "is_free_hosting",
    "digit_letter_mix", "tld_phish_rate",
]

# Plain-English labels shown on the dashboard.
FEATURE_LABELS = {
    "host_length": "Length of the website name",
    "num_dots": "Number of dots",
    "num_subdomains": "Number of sub-parts before the real name",
    "num_hyphens": "Number of hyphens (-)",
    "num_digits": "Number of digits",
    "digit_ratio": "Share of digits",
    "is_ip": "Uses a raw IP address",
    "has_punycode": "Uses look-alike foreign letters",
    "tld_length": "Length of the ending (.com, .xyz...)",
    "domain_name_length": "Length of the owner's name",
    "host_entropy": "How random the letters look",
    "vowel_ratio": "Share of vowels",
    "longest_label": "Longest single part",
    "longest_consonant_run": "Longest run of consonants",
    "suspicious_words": "Scary words (login, verify...)",
    "brand_in_host_not_owner": "Brand name used by someone else",
    "is_free_hosting": "Free website builder",
    "digit_letter_mix": "Digits mixed into words",
    "tld_phish_rate": "How often this ending is used for phishing",
}


def brand_misuse(host):
    """Return the brand word if the host mentions a brand it does not belong to."""
    host = clean_host(host)
    reg = registered_domain(host)
    tokens = re.split(r"[.\-_]", host)
    for brand, owned in BRANDS.items():
        if reg in owned:
            continue
        # Long brand names can appear anywhere ("securepaypal").
        # Short ones must start a word, so "purchase" is not read as "chase".
        if len(brand) >= 6 and brand in host:
            return brand
        if any(t.startswith(brand) for t in tokens):
            return brand
    return ""


def host_features(host, tld_rates=None):
    """
    Turn a website name (host) into a list of numbers for the machine learning model.
    tld_rates: dict {ending: share of phishing seen in training}, learned in train.py.
    """
    host = clean_host(host)
    reg = registered_domain(host)
    tld = reg.split(".")[-1] if reg and not is_ip(host) else ""
    name = reg[: -len(tld) - 1] if tld else reg
    sub = host[: -len(reg)].rstrip(".") if host.endswith(reg) else ""
    letters = [c for c in host if c.isalpha()]
    labels = host.split(".")
    digits = sum(c.isdigit() for c in host)

    brand_hit = int(bool(brand_misuse(host)))

    rates = tld_rates or {}
    default_rate = rates.get("__default__", 0.5)

    return [
        len(host),
        host.count("."),
        len(sub.split(".")) if sub else 0,
        host.count("-"),
        digits,
        digits / max(len(host), 1),
        int(is_ip(host)),
        int("xn--" in host or any(ord(c) > 127 for c in host)),
        len(tld),
        len(name),
        entropy(host.replace(".", "")),
        sum(c in VOWELS for c in letters) / max(len(letters), 1),
        max((len(x) for x in labels), default=0),
        longest_consonant_run(host),
        sum(w in host for w in SUSPICIOUS_WORDS),
        brand_hit,
        int(any(host == p or host.endswith("." + p) for p in FREE_HOSTS)),
        len(re.findall(r"[a-z][0-9]|[0-9][a-z]", host)),
        rates.get(tld, default_rate),
    ]

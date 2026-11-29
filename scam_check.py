"""Scam-check engine (DeepSearch Pro, Feature 6) — heuristic only.

Paste a suspicious text, email, or link; get a plain-language verdict:
LIKELY SCAM / SUSPICIOUS / LOOKS OK, with the exact signals that fired
and a score (0-100). Free while in beta.

Design rules (deliberate):
- Heuristics ONLY — no machine-learning model, no blocklist lookups,
  no paid APIs. Every signal is a readable rule below, so a verdict
  can always be explained in words a person understands.
- NEVER fetches a user-supplied URL. The engine analyses the string
  you paste; it does not visit links, so a malicious link cannot
  reach the server (no SSRF surface) and no click is ever made for you.
- Honest limits: this catches the common patterns (lookalike domains,
  urgency + payment pressure, credential harvest, gift-card payment).
  A clean score means "no red flags found", NOT "this is safe" — a
  well-made scam with a real-looking domain and calm wording will
  pass. When in doubt, do not click, do not pay, and check with the
  organisation through a channel you already trust.

Scoring: weights sum, capped at 100.
  score >= 55  -> likely_scam
  score >= 30  -> suspicious
  score <  30  -> looks_ok
"""

import re

# ---------------------------------------------------------------- URL rules

URL_RE = re.compile(r"https?://[^\s<>\")'\]]+|www\.[^\s<>\")'\]]+",
                    re.IGNORECASE)

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly",
    "buff.ly", "rebrand.ly", "cutt.ly", "shorte.st", "adf.ly",
    "bc.vc", "soo.gd", "rb.gy", "tiny.cc", "s.id", "lnkd.in",
    "trib.al", "dlvr.it", "bit.do", "yourls.org",
}

SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "buzz", "info", "online", "site", "live",
    "loan", "work", "rest", "zip", "mov", "quest", "cam", "party",
    "review", "trade", "win", "bid", "men", "mom", "country",
    "stream", "gq", "tk", "ml", "ga", "cf",
}

# Free / disposable hosting — a login page here is never the real bank.
FREE_HOSTS = {
    "ngrok.io", "trycloudflare.com", "pages.dev", "netlify.app",
    "vercel.app", "herokuapp.com", "000webhostapp.com", "weebly.com",
    "wixsite.com", "wordpress.com", "blogspot.com", "github.io",
    "gitlab.io", "firebaseapp.com", "web.app", "surge.sh",
    "glitch.me", "repl.co", "replit.dev", "000webhost.com",
}

# Big brands scammers impersonate, with their real domains. A host that
# CONTAINS the brand name but is NOT the brand's domain is a lookalike.
BRANDS = {
    "paypal": {"paypal.com"},
    "apple": {"apple.com", "icloud.com"},
    "amazon": {"amazon.com", "amazon.co.uk"},
    "microsoft": {"microsoft.com", "outlook.com", "live.com",
                  "office.com"},
    "google": {"google.com", "gmail.com", "youtube.com"},
    "netflix": {"netflix.com"},
    "chase": {"chase.com", "jpmorganchase.com"},
    "bankofamerica": {"bankofamerica.com"},
    "wellsfargo": {"wellsfargo.com"},
    "citi": {"citi.com", "citibank.com"},
    "amex": {"americanexpress.com", "amex.com"},
    "fedex": {"fedex.com"},
    "ups": {"ups.com"},
    "usps": {"usps.com"},
    "dhl": {"dhl.com"},
    "irs": {"irs.gov"},
    "facebook": {"facebook.com", "fb.com"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com"},
    "coinbase": {"coinbase.com"},
    "binance": {"binance.com"},
    "steam": {"steampowered.com", "steamcommunity.com"},
    "ebay": {"ebay.com"},
    "walmart": {"walmart.com"},
    "target": {"target.com"},
    "costco": {"costco.com"},
}

LOGIN_WORDS = {"login", "signin", "sign-in", "verify", "secure",
               "account", "update", "confirm", "auth", "support",
               "helpdesk", "wallet", "billing"}


def _host_of(url: str) -> str:
    """Lowercase host of a URL string (no network access)."""
    u = url.strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    host = u.split("/")[0].split("?")[0].split("#")[0]
    host = host.split("@")[-1]          # userinfo trick: a@b -> host is b
    host = host.split(":")[0]           # strip port
    return host


def _url_signals(url: str) -> list:
    """Return (weight, label, detail) signals for one URL string."""
    out = []
    host = _host_of(url)
    if not host:
        return out

    # Bare IPv4 address as host — no legitimate company does this.
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        out.append((35, "IP-address host",
                    f"The link goes to a bare IP address ({host}) "
                    "instead of a named website."))
    # Punycode / lookalike unicode domain.
    if "xn--" in host:
        out.append((30, "Punycode domain",
                    "The domain uses encoded characters (xn--) that can "
                    "hide a lookalike letter."))
    # The classic userinfo trick: http://real-bank.com@evil.com
    authority = url.split("/")[2] if url.count("/") >= 2 else url
    if "@" in authority:
        out.append((30, "Misleading link",
                    "The link shows one name before '@' but actually "
                    "goes to a different site."))
    # URL shortener hides the real destination.
    base = host
    if base in SHORTENERS or any(base.endswith("." + s)
                                 for s in SHORTENERS):
        out.append((20, "Shortened link",
                    "The link is shortened, so the real destination "
                    "is hidden until you click it."))
    # Suspicious top-level domain.
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    if tld in SUSPICIOUS_TLDS:
        out.append((15, "Suspicious domain ending",
                    f"The domain ends in .{tld}, which scammers use "
                    "far more often than real companies."))
    # Brand name inside a domain that is NOT the brand's real domain.
    for brand, real in BRANDS.items():
        if brand in host.replace("-", "") and \
                not any(host == d or host.endswith("." + d)
                        for d in real):
            out.append((35, "Lookalike domain",
                        f"The domain contains '{brand}' but is not "
                        f"{brand}'s real website "
                        f"({', '.join(sorted(real))})."))
            break
    # Login/verify page on free or disposable hosting.
    if any(host == h or host.endswith("." + h) for h in FREE_HOSTS):
        out.append((15, "Free-hosted page",
                    "The page sits on free hosting, which real banks "
                    "and delivery companies never use for logins."))
    # Very deep subdomain — a.b.c.d.evil.com.
    if host.count(".") >= 4:
        out.append((10, "Deep subdomain",
                    "The address has many layers of subdomain, a "
                    "common way to bury the real site."))
    # Hyphen-stuffed host — pay-pal-secure-login-verify.com.
    if host.count("-") >= 4:
        out.append((10, "Hyphen-stuffed domain",
                    "The domain is packed with hyphens "
                    "(pay-pal-secure-login...), a lookalike trick."))
    # Plain http on a page that asks you to log in or pay.
    if url.lower().startswith("http://") and not \
            url.lower().startswith("https://"):
        out.append((10, "Not encrypted (http)",
                    "The link is plain http, not https — anything "
                    "you type there can be read in transit."))
    return out


# -------------------------------------------------------------- text rules
# (pattern, weight, label, explanation). Patterns are matched on the
# lowercased text; a rule fires once per message, not once per match.

TEXT_RULES = [
    # Urgency / threat — the pressure that makes people click first.
    (r"account (has been )?suspended", 15, "Account-suspension threat",
     "Claims your account is suspended — the classic pressure line."),
    (r"account will be (closed|suspended|locked|terminated)", 15,
     "Account-closure threat",
     "Threatens to close your account unless you act now."),
    (r"unusual activity|unauthorized (activity|access|transaction|login)",
     12, "Unusual-activity scare",
     "Claims unusual activity to make you act before thinking."),
    (r"verify (your )?(identity|account|payment) (now|immediately|today)",
     15, "Urgent verification demand",
     "Demands you verify yourself right now — real companies rarely do."),
    (r"act (now|immediately)|urgent( action)? (required|attention)",
     10, "Urgency pressure",
     "Pushes you to act immediately, before you can check."),
    (r"within 24 hours|within the next \d+ hours", 10, "Short deadline",
     "Sets a deadline of hours to stop you checking first."),
    (r"payment (has )?failed|payment (method )?declined", 12,
     "Payment-failed scare",
     "Claims a payment failed — check in the real app, not the link."),
    (r"delivery (failed|held)|package (held|undeliverable|could not be delivered)",
     12, "Delivery-failed scare",
     "Claims a delivery failed; real carriers say this in their app."),
    (r"customs fee|pay .* delivery fee|pay .* (to release|for delivery)",
     15, "Delivery-fee demand",
     "Asks you to pay a small fee to release a package — a common trap."),
    (r"click (here|the link) to (verify|confirm|update|claim|unlock)",
     12, "Click-to-verify instruction",
     "Tells you to click a link to verify — the link is the trap."),
    # Prizes / windfalls.
    (r"you (have|’ve|ve) (won|been selected)|congratulations.? you (won|have won)",
     20, "You-won claim",
     "Says you won something you never entered."),
    (r"claim your (prize|reward|gift|winnings)", 15, "Prize claim",
     "Asks you to claim a prize — real prizes do not arrive by text."),
    (r"double your (bitcoin|btc|crypto|money)|send .* (btc|bitcoin) .* (receive|get) .* (btc|bitcoin)",
     25, "Crypto-doubling offer",
     "Offers to double your crypto — nobody doubles money for free."),
    (r"free (gift|iphone|ipad|money|gift card)", 12, "Free-gift offer",
     "Offers something valuable for free — the hook for the trap."),
    # Payment pressure — how the money actually leaves.
    (r"gift card", 20, "Gift-card payment",
     "Asks for payment by gift card — no real company or agency does."),
    (r"wire transfer|western union|moneygram", 15, "Wire-transfer payment",
     "Asks for a wire transfer — irreversible, and untraceable."),
    (r"send (bitcoin|btc|crypto|usdt)", 20, "Crypto payment demand",
     "Asks you to send crypto — irreversible, and untraceable."),
    (r"pay a .* (training|processing|registration|activation) fee",
     18, "Up-front fee demand",
     "Asks you to pay a fee before a job or prize exists."),
    # Credential harvest.
    (r"enter your (password|pin|ssn|social security)", 18,
     "Password/credential request",
     "Asks you to type a password or PIN — real companies never do "
     "this by text or email link."),
    (r"(social security number|your ssn|full card number|card number and cvv)",
     18, "Sensitive-details request",
     "Asks for a Social Security number or full card details."),
    (r"(one-time|verification) code", 8, "Code request",
     "Mentions a one-time code — never share a code with anyone who "
     "asks for it; real staff never ask."),
    # Impersonation + threat together: an agency name is only a signal
    # when it comes with a threat or a payment demand.
    (r"\birs\b.{0,80}(arrest|owe|pay|gift card|wire|warrant)", 20,
     "IRS threat",
     "Claims to be the IRS and threatens or demands payment — the "
     "IRS never calls, texts, or demands gift cards."),
    (r"social security administration.{0,80}(suspend|arrest|owe|pay|verify)",
     20, "Social Security threat",
     "Claims your Social Security number will be suspended — the "
     "SSA never does this by text or call."),
    (r"(federal reserve|fbi|police).{0,80}(arrest|warrant|freeze|pay)",
     15, "Authority threat",
     "Invokes police or a federal agency to frighten you into paying."),
    # 419 / advance-fee flavour.
    (r"(send|share|provide|give|confirm).{0,25}bank (details|account|information)",
     15, "Bank-details request",
     "Asks you to send bank details by message or email — a real bank "
     "never asks for them this way."),
    (r"dear beloved|dear (friend|beneficiary)|i am a widow|kindly (send|reply|contact)",
     15, "Advance-fee letter style",
     "Reads like the classic advance-fee letter: a stranger with "
     "millions who needs your bank details."),
    (r"inheritance|next of kin|unclaimed (funds|money|fortune)",
     12, "Inheritance claim",
     "Claims an inheritance or unclaimed fortune is waiting for you."),
    # Generic greeting + account talk.
    (r"dear (customer|user|valued customer|account holder)", 8,
     "Generic greeting",
     "Addresses you as 'Dear customer' — real companies use your name."),
    (r"do the needful", 10, "Scam-letter phrasing",
     "Uses phrasing common in mass scam letters."),
]


def _text_signals(text: str) -> list:
    out = []
    low = text.lower()
    for pattern, weight, label, detail in TEXT_RULES:
        if re.search(pattern, low):
            out.append((weight, label, detail))
    # ALL-CAPS shouting.
    alpha = [c for c in text if c.isalpha()]
    if len(alpha) >= 60 and \
            sum(1 for c in alpha if c.isupper()) / len(alpha) > 0.45:
        out.append((8, "Shouting in capitals",
                    "Most of the message is in capital letters — "
                    "a pressure tactic."))
    return out


# ------------------------------------------------------------------ engine

LIKELY_SCAM_AT = 55
SUSPICIOUS_AT = 30


def check_scam(text: str) -> dict:
    """Analyse pasted text / links. Returns verdict, score, signals."""
    if not isinstance(text, str):
        text = str(text or "")
    text = text.strip()
    signals = []
    urls = []
    for raw_url in URL_RE.findall(text):
        # A URL pasted at the end of a sentence carries the sentence's
        # punctuation with it ("...at https://www.irs.gov."). Strip it,
        # or irs.gov. would not match the real irs.gov domain.
        url = raw_url.rstrip(".,;:!?")
        if url.endswith(")") and "(" not in url:
            url = url[:-1]
        urls.append(url)
        signals.extend(_url_signals(url))
    signals.extend(_text_signals(text))
    # Deduplicate identical labels (keep the strongest instance).
    seen = {}
    for weight, label, detail in signals:
        if label not in seen or weight > seen[label][0]:
            seen[label] = (weight, label, detail)
    signals = sorted(seen.values(), key=lambda s: -s[0])
    score = min(100, sum(w for w, _, _ in signals))
    if score >= LIKELY_SCAM_AT:
        verdict, plain = ("likely_scam",
                          "This looks like a scam. Do not click any link, "
                          "do not reply, and do not pay anything.")
    elif score >= SUSPICIOUS_AT:
        verdict, plain = ("suspicious",
                          "This is suspicious. Be careful: check with the "
                          "organisation through a channel you already "
                          "trust (their app, or a number from their real "
                          "website) before doing anything it asks.")
    else:
        verdict, plain = ("looks_ok",
                          "No red flags found — but that is not a "
                          "guarantee. A well-made scam can look clean, "
                          "so if something still feels off, check with "
                          "the organisation directly.")
    return {
        "verdict": verdict,
        "score": score,
        "summary": plain,
        "signals": [{"signal": label, "weight": weight, "detail": detail}
                    for weight, label, detail in signals],
        "urls_found": urls,
        "limits": ("Heuristic check only: no blocklist, no link visit, "
                   "no guarantee. When in doubt, do not click."),
    }


if __name__ == "__main__":
    import sys
    sample = sys.argv[1] if len(sys.argv) > 1 else \
        ("PayPal: Unusual activity detected. Verify your identity now: "
         "https://paypal-secure-verify.com/login")
    import json
    print(json.dumps(check_scam(sample), indent=2))

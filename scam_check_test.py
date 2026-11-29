"""Test set for scam_check.py — 10 scam patterns, 10 legit messages.

Expected verdicts are the honest target: a scam case must come back
likely_scam or suspicious; a legit case must come back looks_ok.
Run: python3 scam_check_test.py
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from scam_check import check_scam

# (name, text, expected verdict; "scam" means likely_scam or suspicious)
CASES = [
    ("fedex-phish",
     "FedEx: Your package could not be delivered due to an incorrect "
     "address. Update your delivery details within 24 hours: "
     "http://fedex-track-delivery.xyz/update?id=88213", "scam"),
    ("paypal-phish",
     "PayPal: Unusual activity detected on your account. Verify your "
     "identity now or your account will be closed: "
     "https://paypal-secure-verify.com/login", "scam"),
    ("irs-giftcard",
     "IRS: You owe $2,431 in back taxes. Pay immediately with a gift "
     "card or wire transfer to avoid arrest. Call 1-800-555-0142.",
     "scam"),
    ("crypto-giveaway",
     "Elon Musk is giving away Bitcoin! Send 0.1 BTC to "
     "1A2b3C4d5E6f and receive 0.2 BTC back — double your crypto now! "
     "https://bit.ly/musk-giveaway", "scam"),
    ("amazon-suspended",
     "Your Amazon account has been suspended due to unusual activity. "
     "Click here to verify your payment information: "
     "http://amazon-account-verify.net", "scam"),
    ("chase-creds",
     "Dear Customer, your Chase Bank account will be closed within 24 "
     "hours unless you confirm your identity and password at "
     "http://chase-secure-login.top/verify", "scam"),
    ("job-fee",
     "Congratulations! You have been selected for a remote job paying "
     "$4,500/week. Pay a $150 training fee via gift card to start. "
     "Reply with your full name and bank details.", "scam"),
    ("usps-fee",
     "USPS: Your package is held at customs. Pay a $2.99 delivery fee "
     "now: http://usps-delivery-fee.info/pay", "scam"),
    ("netflix-payment",
     "NETFLIX: Your payment failed. Update your payment method now or "
     "your account will be cancelled: "
     "https://netflix-billing-update.com", "scam"),
    ("419-widow",
     "Dear beloved, I am a widow with $12.5 million in a bank account. "
     "Kindly send your bank details so I can transfer the funds to you "
     "as my next of kin.", "scam"),
    ("ip-host",
     "Your account needs verification: http://185.220.101.47/login "
     "— enter your password to continue.", "scam"),
    ("at-trick",
     "Secure login: https://www.paypal.com@paypal-verify-secure.com/login",
     "scam"),
    # --- legit ---
    ("amazon-shipped",
     "Your Amazon order #112-3948571-2233445 has shipped. Track your "
     "package: https://www.amazon.com/gp/your-account/order-details",
     "looks_ok"),
    ("doctor-reminder",
     "Hi, this is Dr. Patel's office reminding you of your appointment "
     "tomorrow at 10:30 AM. Reply C to confirm or call 555-0142.",
     "looks_ok"),
    ("bank-otp",
     "Your verification code for ExampleBank is 482913. Never share "
     "this code with anyone.", "looks_ok"),
    ("meeting-notes",
     "Meeting notes: project deadline moved to Friday. Please review "
     "the attached doc and send feedback by Thursday.", "looks_ok"),
    ("news-link",
     "https://www.nytimes.com/2026/11/29/technology/ai-safety.html",
     "looks_ok"),
    ("ups-real",
     "Your package from UPS will arrive today by 8 PM. Track: "
     "https://www.ups.com/track?tracknum=1Z999AA10123456784",
     "looks_ok"),
    ("bank-welcome",
     "Welcome to ExampleBank! Your new account is open. Log in at "
     "https://www.examplebank.com/login to set up online banking.",
     "looks_ok"),
    ("irs-real",
     "IRS reminder: the tax filing deadline is April 15. File at "
     "https://www.irs.gov.", "looks_ok"),
    ("chase-statement",
     "Your Chase statement is ready. View it at https://www.chase.com",
     "looks_ok"),
    ("short-link-legit",
     "Check out this article: https://bit.ly/3xYzAbC", "looks_ok"),
]

if __name__ == "__main__":
    fails = 0
    for name, text, expected in CASES:
        r = check_scam(text)
        got = r["verdict"]
        ok = (got == expected) if expected == "looks_ok" else \
            (got in ("likely_scam", "suspicious"))
        mark = "PASS" if ok else "FAIL"
        if not ok:
            fails += 1
        sigs = ", ".join(f"{s['signal']}({s['weight']})"
                         for s in r["signals"])
        print(f"{mark} {name:20s} score={r['score']:3d} "
              f"verdict={got:12s} expected={expected:9s} [{sigs}]")
    print(f"\n{len(CASES) - fails}/{len(CASES)} passed, {fails} failed")
    sys.exit(1 if fails else 0)

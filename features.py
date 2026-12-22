"""URL-only feature extraction. Used by BOTH train.py and app.py so training and serving match."""
import re
from urllib.parse import urlparse

SHORTENERS = r"bit\.ly|tinyurl|goo\.gl|ow\.ly|t\.co|is\.gd|buff\.ly|rebrand\.ly|cutt\.ly"
SUSPICIOUS_TLDS = {"tk","ml","ga","cf","gq","xyz","top","click","work","zip","country","kim","loan","men","review","science","party","icu","buzz"}
PHISH_HINTS = ["login","signin","verify","secure","account","update","bank","confirm","password","paypal","webscr","ebay","wallet","support"]
IP_RE = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$|^0x[0-9a-f]+$", re.I)

FEATURES = ["length_url","length_hostname","ip","nb_dots","nb_hyphens","nb_at","nb_qm","nb_and","nb_eq",
            "nb_slash","nb_semicolumn","nb_underscore","nb_percent","nb_www","nb_com","https_token",
            "ratio_digits_url","ratio_digits_host","nb_subdomains","prefix_suffix","shortening_service",
            "suspicious_tld","phish_hints","longest_word_host","longest_word_path","avg_word_host",
            "avg_word_path","tld_in_path","nb_dslash","http_in_path","port"]

def _words(s):
    return [w for w in re.split(r"[\W_]+", s) if w]

def extract(url: str) -> dict:
    url = (url or "").strip()
    u = url if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url) else "http://" + url
    p = urlparse(u)
    host = (p.hostname or "").lower()
    path = (p.path or "") + (("?" + p.query) if p.query else "")
    parts = host.split(".")
    tld = parts[-1] if parts else ""
    hw, pw = _words(host), _words(path)
    low = url.lower()
    f = dict.fromkeys(FEATURES, 0)
    f["length_url"] = len(url)
    f["length_hostname"] = len(host)
    f["ip"] = 1 if IP_RE.match(host) else 0
    f["nb_dots"] = url.count(".")
    f["nb_hyphens"] = url.count("-")
    f["nb_at"] = url.count("@")
    f["nb_qm"] = url.count("?")
    f["nb_and"] = url.count("&")
    f["nb_eq"] = url.count("=")
    f["nb_slash"] = url.count("/")
    f["nb_semicolumn"] = url.count(";")
    f["nb_underscore"] = url.count("_")
    f["nb_percent"] = url.count("%")
    f["nb_www"] = low.count("www")
    f["nb_com"] = low.count(".com")
    f["https_token"] = 1 if low.startswith("https") else 0
    f["ratio_digits_url"] = sum(c.isdigit() for c in url) / len(url) if url else 0
    f["ratio_digits_host"] = sum(c.isdigit() for c in host) / len(host) if host else 0
    f["nb_subdomains"] = max(len(parts) - 2, 0) if not f["ip"] else 0
    f["prefix_suffix"] = 1 if "-" in host else 0
    f["shortening_service"] = 1 if re.search(SHORTENERS, low) else 0
    f["suspicious_tld"] = 1 if tld in SUSPICIOUS_TLDS else 0
    f["phish_hints"] = sum(low.count(h) for h in PHISH_HINTS)
    f["longest_word_host"] = max(map(len, hw), default=0)
    f["longest_word_path"] = max(map(len, pw), default=0)
    f["avg_word_host"] = sum(map(len, hw)) / len(hw) if hw else 0
    f["avg_word_path"] = sum(map(len, pw)) / len(pw) if pw else 0
    f["tld_in_path"] = 1 if re.search(r"\.(com|net|org|edu|gov)", path.lower()) else 0
    f["nb_dslash"] = url.count("//")
    f["http_in_path"] = 1 if "http" in path.lower() else 0
    f["port"] = 1 if p.port else 0
    return f

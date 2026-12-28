"""Zero-dependency HTML/RTL intake-form QA inspector (stdlib only)."""
import re
from html.parser import HTMLParser
from typing import Any, Dict, List

ASSET_EXT_RE = re.compile(r"\.(?:png|jpe?g|webp|svg|gif|js|css|woff2?)$", re.I)
ARABIC_URDU_RE = re.compile(r"[\u0600-\u06FF]{2,}")
SEARCH_FIELD_NAMES = {"s", "q", "query", "search", "keyword", "keywords"}
COPYRIGHT_RE = re.compile(
    r"(?:©|&copy;|copyright)\s*(?:©|&copy;)?\s*(20[0-2]\d(?:\s*[-–]\s*20[0-2]\d)?)",
    re.I,
)


class _FormParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang = ""
        self.html_dir = ""
        self.forms: List[Dict[str, Any]] = []
        self._cur_form: Dict[str, Any] | None = None
        self.labels_for: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "html":
            self.html_lang = a.get("lang", "").strip()
            self.html_dir = a.get("dir", "").strip().lower()
        elif t == "label" and a.get("for"):
            self.labels_for.add(a["for"].strip())
        elif t == "form":
            self._cur_form = {"inputs": [], "has_wpcf7": False}
        elif self._cur_form is not None and t in ("input", "select", "textarea"):
            itype = a.get("type", "text" if t == "input" else t).lower()
            name = a.get("name", "").strip()
            if name == "_wpcf7":
                self._cur_form["has_wpcf7"] = True
            if itype not in ("hidden", "submit", "button", "reset"):
                self._cur_form["inputs"].append(
                    {"tag": t, "type": itype, "name": name, "id": a.get("id", "").strip()}
                )

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "form" and self._cur_form is not None:
            self.forms.append(self._cur_form)
            self._cur_form = None


def classify_form(form: Dict[str, Any]) -> str:
    inputs = form["inputs"]
    if not inputs:
        return "empty"
    names = {i["name"].lower() for i in inputs if i["name"]}
    types = {i["type"] for i in inputs}
    if "search" in types or (len(inputs) <= 2 and names and names.issubset(SEARCH_FIELD_NAMES)):
        return "search"
    if names == {"cat"} and len(inputs) == 1:
        return "filter"
    if "ewd_otp_identifier_number" in names:
        return "tracker"
    if "rating" in names:
        return "feedback_rating"
    return "intake_or_contact"


def inspect_html(raw_html: str) -> Dict[str, Any]:
    parser = _FormParser()
    parser.feed(raw_html or "")
    classified = [
        {"kind": classify_form(f), "field_count": len(f["inputs"]), "fields": [i["name"] or i["type"] for i in f["inputs"]]}
        for f in parser.forms
    ]
    intake_forms = [f for f in classified if f["kind"] == "intake_or_contact"]
    visible_html = re.sub(r"<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->", " ", raw_html or "", flags=re.S | re.I)
    ar_chars = re.findall(r"[\u0600-\u06FF]", visible_html)
    has_ar_ur_text = len(ar_chars) >= 20 or parser.html_lang.lower().startswith(("ar", "ur", "fa"))
    has_whatsapp = bool(re.search(r"wa\.me/|api\.whatsapp\.com|whatsapp\.com/", raw_html or "", re.I))
    copyright_ranges = sorted(set(COPYRIGHT_RE.findall(visible_html)))
    raw_emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_html or "")))
    clean_emails = [
        e for e in raw_emails
        if not ASSET_EXT_RE.search(e) and not any(x in e.lower() for x in ("example.com", "domain.com", "sentry"))
    ]
    unlabeled_ids = [
        i["id"] for f in parser.forms for i in f["inputs"]
        if i["id"] and i["id"] not in parser.labels_for
    ]
    findings: List[str] = []
    if (parser.html_lang.lower().startswith(("ar", "ur", "fa")) or len(ar_chars) >= 120) and parser.html_dir != "rtl":
        findings.append("arabic_or_urdu_text_without_dir_rtl")
    if not parser.html_lang:
        findings.append("missing_html_lang_attribute")
    if has_whatsapp and intake_forms:
        findings.append("whatsapp_and_form_coexist_check_duplicate_handling")
    if unlabeled_ids:
        findings.append(f"unlabeled_form_inputs:{len(unlabeled_ids)}")

    return {
        "html_lang": parser.html_lang or None,
        "html_dir": parser.html_dir or None,
        "has_arabic_or_urdu": has_ar_ur_text,
        "has_whatsapp_link": has_whatsapp,
        "copyright_ranges": copyright_ranges,
        "total_form_tags": len(classified),
        "intake_form_count": len(intake_forms),
        "forms": classified,
        "clean_emails": clean_emails,
        "findings": findings,
    }

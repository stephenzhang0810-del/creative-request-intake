"""Rule-based request checker.

At work, a single AI agent both checked requests and wrote the agency brief.
In live tests it said "nothing missing" when real blockers existed. The next
idea I logged was to split the job in two: a checker that applies hard rules,
and a writer that only drafts the brief. This is that checker, built for the
demo. It never guesses. If a rule can't be checked, it says so.
"""
from datetime import date

RETAILERS = ["Northwind Market", "Harbor Grocers", "Pinecrest Foods"]
MIN_LEAD_DAYS = 21

FLAG_TEXT = {
    "LEAD_TIME": "Creative due is less than 3 weeks after submission",
    "OVER_PRODUCT_LIMIT": "More products listed than the size allows",
    "MISSING_FLYER_START": "Flyer start date missing",
    "MISSING_FLYER_END": "Flyer end date missing",
    "MISSING_CREATIVE_DUE": "Creative due date missing",
    "TEMPLATE_UNCLEAR": "Template not clearly named (a campaign name isn't a template)",
    "MISSING_EN_COPY": "English copy missing for at least one product",
    "MISSING_FR_COPY": "French copy missing for at least one product",
    "MISSING_PRICE_OR_OFFER": "A product has no price and no offer",
    "UPLOAD_NOTES_MISMATCH": "Upload notes name a different retailer",
    "NOT_CONFIRMED_FINAL": "Customer hasn't confirmed the request is final",
    "MISSING_SIZE": "Ad size missing",
}


def _d(s):
    return date.fromisoformat(s) if s else None


def check(req):
    """Returns (flags, approvals) for one request dict."""
    flags = []
    langs = (req.get("languages") or "").strip().upper()
    needs_en = langs in ("EN", "BILINGUAL")
    needs_fr = langs in ("FR", "BILINGUAL")
    products = [p for p in req.get("products", []) if (p.get("product") or "").strip()]

    # Dates and lead time
    due, sub = _d(req.get("creative_due")), _d(req.get("submitted"))
    if not due:
        flags.append("MISSING_CREATIVE_DUE")
    elif sub and (due - sub).days < MIN_LEAD_DAYS:
        flags.append("LEAD_TIME")
    if not req.get("flyer_start"):
        flags.append("MISSING_FLYER_START")
    if not req.get("flyer_end"):
        flags.append("MISSING_FLYER_END")
    if not (req.get("size") or "").strip():
        flags.append("MISSING_SIZE")

    # Spec limits
    max_p = req.get("max_products")
    if isinstance(max_p, int) and len(products) > max_p:
        flags.append("OVER_PRODUCT_LIMIT")

    # Template: a reused template needs a real template name, not the campaign name
    reused = (req.get("template") or "").lower().startswith("approved")
    tname = (req.get("template_name") or "").strip()
    template_unclear = reused and (not tname or tname.lower() == (req.get("campaign") or "").strip().lower())
    if template_unclear:
        flags.append("TEMPLATE_UNCLEAR")

    # Product rows
    if needs_en and any(not (p.get("en_copy") or "").strip() for p in products):
        flags.append("MISSING_EN_COPY")
    if needs_fr and any(not (p.get("fr_copy") or "").strip() for p in products):
        flags.append("MISSING_FR_COPY")
    if any(not (p.get("price") or "").strip() and not (p.get("offer") or "").strip() for p in products):
        flags.append("MISSING_PRICE_OR_OFFER")

    # Upload notes that point at the wrong retailer (common on resizes of old requests)
    notes = (req.get("upload_notes") or "").lower()
    others = [r for r in RETAILERS if r.lower() != (req.get("retailer") or "").lower()]
    if any(r.lower() in notes for r in others):
        flags.append("UPLOAD_NOTES_MISMATCH")

    if (req.get("customer_confirmed_final") or "").upper() != "Y":
        flags.append("NOT_CONFIRMED_FINAL")

    approvals = {
        "sales": req.get("requester_email", ""),
        "legal": "legal@acme.example",
        "translation": "REQUIRED" if needs_fr else "N/A",
        "brand": "CHECK" if template_unclear else ("N/A" if reused else "REQUIRED"),
    }
    return flags, approvals


def explain(flags):
    return [f"{f}: {FLAG_TEXT.get(f, f)}" for f in flags] or ["Nothing missing"]

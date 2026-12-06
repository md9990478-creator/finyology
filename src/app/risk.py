"""Turn the website model's result into text the bank employee can read.

The model learned from Home Credit applicants (not Egyptian) and was calibrated for applicants with
no bureau record. Its PD shows how the method works; it is not a real PD for an Egyptian customer.
Bills, wallet use, gam'eyas, savings and guarantees are not model inputs: Home Credit has no such data.

If the model cannot score a request, the result says why and has no risk level, so the platform
never recommends approval for it.
"""

from __future__ import annotations

from src.app import demo_rules as rules
from src.models.website_model import load_website_model, out_of_scope, score_application

MAX_REASONS = 3  # in each direction
MIN_EFFECT = 0.03  # log-odds; smaller effects are too weak to show as reasons
MODEL_ANSWERS = ["phone_years", "live_city_differs", "education", "family_status", "housing"]


def reason_texts(app: dict) -> dict[str, str]:
    """Text for each model feature. Features with the same text are one reason, and their effects are added."""
    job = "نوع الشغل: " + rules.JOBS[app["job"]]
    texts = {
        "AGE": f"السن: {app['age']} سنة",
        "PHONE_YEARS": f"سنين استخدام رقم الموبايل: {app['phone_years']:g}",
        "LIVE_CITY_DIFFERS": "العنوان الدائم: "
        + ("في مدينة غير اللي ساكن فيها" if app["live_city_differs"] else "في نفس المدينة اللي ساكن فيها"),
        "EDUCATION": "التعليم: " + rules.EDUCATION[app["education"]],
        "FAMILY_STATUS": "الحالة الاجتماعية: " + rules.FAMILY_STATUS[app["family_status"]],
        "HOUSING": "السكن: " + rules.HOUSING[app["housing"]],
        "INCOME_GROUP": job,
    }
    if app["job"] in rules.JOBS_WITHOUT_TENURE:
        # A retired customer has no work details, so every work feature only says "retired".
        return texts | dict.fromkeys(["YEARS_EMPLOYED", "OCCUPATION", "SECTOR", "WORK_CITY_DIFFERS"], job)
    return texts | {
        "YEARS_EMPLOYED": f"سنين الشغل: {app['years_employed']:g}",
        "OCCUPATION": "المهنة: " + (rules.OCCUPATIONS[app["occupation"]] if app["occupation"] else rules.OTHER),
        "SECTOR": "مجال الشغل: " + rules.SECTORS[app["sector"]] if app["sector"] else job,
        "WORK_CITY_DIFFERS": "الشغل: "
        + ("في مدينة غير مدينة العنوان الدائم" if app["work_city_differs"] else "في نفس مدينة العنوان الدائم"),
    }


def build_reasons(app: dict, effects: list[tuple[str, float]]) -> list[dict]:
    """The strongest factors that raised or lowered the model's PD, strongest first."""
    texts, totals = reason_texts(app), {}
    for feature, effect in effects:
        totals[texts[feature]] = totals.get(texts[feature], 0.0) + effect
    ranked = sorted(totals.items(), key=lambda item: -abs(item[1]))
    reasons = []
    for effect, is_shown in (("bad", lambda value: value >= MIN_EFFECT), ("good", lambda value: value <= -MIN_EFFECT)):
        shown = [item for item in ranked if is_shown(item[1])][:MAX_REASONS]
        reasons += [(abs(value), {"text": text, "effect": effect}) for text, value in shown]
    return [reason for _, reason in sorted(reasons, key=lambda pair: -pair[0])]


def _not_scored(note: str) -> dict:
    return {"pd": None, "level": None, "reasons": [], "note": note}


def assess_risk(app: dict) -> dict:
    """Model result for one application: PD, level and reasons, or a note on why there is no result."""
    bundle = load_website_model()
    if bundle is None:
        return _not_scored("ملف الموديل مش موجود على الجهاز ده. شوف خطوات تجهيزه في README.md.")
    if any(app.get(field) is None for field in MODEL_ANSWERS):
        return _not_scored("الطلب ده قديم، ومفيهوش كل البيانات اللي الموديل محتاجها.")
    if reason := out_of_scope(app):
        return _not_scored(f"{reason}. القرار محتاج مراجعة الموظف.")
    result = score_application(app, bundle)
    return {
        "pd": round(result["pd"], 4),
        "level": result["level"],
        "reasons": build_reasons(app, result["effects"]),
        "note": None,
        "benchmark": round(bundle["benchmark"], 4),
        "low_up_to": round(bundle["low_up_to"], 4),
        "high_from": round(bundle["high_from"], 4),
        "average": round(bundle["summary"]["test_no_record_default_rate"], 4),
    }


def model_status() -> str:
    """One line for the terminal. Loading the model here also makes the first assessment faster."""
    bundle = load_website_model()
    return "missing (requests will need manual review)" if bundle is None else f"{bundle['library']}, loaded"

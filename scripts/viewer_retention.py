"""Source-bound opening selection and a separate, hash-bound viewing assessment."""
from __future__ import annotations

from functools import lru_cache
import json
import math
from pathlib import Path
import re

TARGETS = {"visual_aesthetics": 8.0, "curiosity": 9.0, "retention_potential": 8.0, "storytelling": 8.0}
DIMENSIONS = (*TARGETS, "first_three_seconds", "narration_visual_fit", "emotional_effect",
              "originality_and_accuracy", "share_or_save_value", "payoff_satisfaction")
GUIDANCE = {
    "hook": "İlk üç saniyede nesneyi veya uygulamayı göster. Açılış sorusunun yanıtını bu anda tüketme.",
    "story": "Cümleleri kanıt, ilerleme ve karşılık sırasıyla kur. Aynı bilgiyi tekrar eden geçişi çıkar.",
    "visual": "Her anlatım adımında okunur görsel kanıt göster. Karanlık bant yerine altyazı çevresine yerel kontrast ver.",
    "ending": "İlk sorunun karşılığını görünür biçimde ver. Konuya uygun bir gözlem sorusu veya işe yarar kısa özet bırak.",
    "review": "Başlangıcı, merakı, akışı, görsel uyumu, duyguyu, doğruluğu, tutma potansiyelini, paylaşım değerini ve kapanışı ayrı değerlendir.",
}
FAMILIES = {"question", "contrast", "mystery", "expectation"}
BAIT = re.compile(r"\b(şok|sansasyon|kesinlikle|mucize|kimse bilmiyor|saklanan gerçek|garanti)\b", re.I)
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


@lru_cache(maxsize=1)
def _read_lessons():
    path = Path(__file__).resolve().parents[1] / "data" / "viewer_editorial_lessons.json"
    evidence = json.loads(path.read_text(encoding="utf-8"))
    if evidence["schema_version"] != 1 or evidence["actual_instagram_metrics"] is not False:
        raise ValueError("Viewer lessons must be separate from audience performance")
    rows = evidence["history"]
    for row in rows:
        if (not SHA256.fullmatch(row["source_asset_sha256"]) or row["focus"] not in GUIDANCE
                or row["brand"] not in {"tarih", "bakim"} or not row["apply"].strip()):
            raise ValueError("Invalid durable viewer lesson")
    return rows


def learned_guidance(brand, focus=None):
    return [dict(row) for row in _read_lessons() if row["brand"] == brand
            and (focus is None or focus == row["focus"])]


def words(value):
    return re.findall(r"[^\W_]+", value.casefold(), re.UNICODE)


def _source_subject(topic):
    for value in [topic.get("hook_subject"), *(topic.get("instagram_keywords") or []), topic["title"]]:
        if isinstance(value, str) and 1 <= len(words(value)) <= 5 and 2 <= len(value) <= 36:
            return value.strip().rstrip(".!?")
    return "Bu ayrıntı"


def default_candidates(topic, brand, line_count):
    subject = _source_subject(topic)
    image = "kaynaklı eserin ilk okunur ayrıntısı" if brand == "tarih" else "kaynaklı uygulamanın gerçek yakın planı"
    return [
        {"family": family, "line": line, "first_image": image, "payoff_line": line_count,
         "promise": "Anlatıda verilen kanıt veya uygulama özeti", "early_answer": False}
        for family, line in (
            ("question", f"{subject} bize ne gösterir?"),
            ("mystery", f"{subject} içinde hangi ipucu var?"),
            ("expectation", f"{subject} hakkında neyi gözden kaçırıyoruz?"),
        )
    ]


def plan(topic, brand, narration, *, sources, fixed_recording=False):
    """Rank distinct screen hooks with an explicit line for their promised payoff."""
    lines = [line.strip() for line in narration if isinstance(line, str) and line.strip()]
    if not lines or brand not in {"tarih", "bakim"}:
        raise ValueError("A known brand and narration are required")
    supplied = topic.get("viewer_hooks")
    candidates = supplied if supplied is not None else default_candidates(topic, brand, len(lines))
    if not isinstance(candidates, list) or not 3 <= len(candidates) <= 8:
        raise ValueError("Supply between three and eight viewer openings")
    results, used = [], set()
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("Viewer hook must be an object")
        line = candidate.get("line")
        family, picture, promise = (candidate.get(field) for field in ("family", "first_image", "promise"))
        payoff = candidate.get("payoff_line")
        if (family not in FAMILIES or not isinstance(line, str) or not line.strip() or len(line) > 100
                or not isinstance(picture, str) or not picture.strip() or len(picture) > 200
                or not isinstance(promise, str) or not promise.strip() or len(promise) > 220
                or type(payoff) is not int or not 1 <= payoff <= len(lines)
                or type(candidate.get("early_answer")) is not bool):
            raise ValueError("Invalid viewer hook, visual, or payoff line")
        key = tuple(words(line))
        if key in used:
            raise ValueError("Viewer openings must be distinct")
        used.add(key)
        seconds = round(len(key) / 2.9, 2)
        blockers = []
        if not sources:
            blockers.append("source_missing")
        if BAIT.search(line):
            blockers.append("unsupported_clickbait")
        if not 1 <= seconds <= 3:
            blockers.append("opening_read_time")
        if candidate["early_answer"] or payoff <= 1:
            blockers.append("early_answer")
        criteria = {
            "screen_read_speed": int(1 <= seconds <= 2.55),
            "open_question": int(line.rstrip().endswith("?")),
            "thematic_specificity": int(bool(set(key).intersection(words(_source_subject(topic))))),
            "audience_payoff_line": int(payoff > 1),
        }
        results.append({**candidate, "estimated_read_seconds": seconds, "rank_signals": criteria,
                        "rank_index": sum(criteria.values()), "blockers": blockers,
                        "payoff_text": lines[payoff - 1]})
    selected = max((x for x in results if not x["blockers"]), key=lambda x: x["rank_index"], default=None)
    return {"method": "offline_editorial_candidate_rank", "candidates": results, "selected": selected,
            "status": "selected_for_review" if selected else "needs_opening_revision",
            "opening_delivery": "screen_title_keep_recording" if fixed_recording else "screen_or_existing_narration_workflow",
             "source_alignment_review_required": True, "actual_instagram_metrics": False,
            "learned_guidance": learned_guidance(brand),
            "human_approval_required": True, "media_review_targets": TARGETS.copy()}


def scene_prompts(index, count, opening, *, payoff=False):
    if index == 1:
        return {"phase": "opening", "shown_within_frames": 90, "hook": opening, "check": GUIDANCE["hook"]}
    if index == count:
        return {"phase": "ending", "check": GUIDANCE["ending"]}
    return {"phase": "payoff" if payoff else "evidence",
            "check": GUIDANCE["ending"] if payoff else GUIDANCE["story"] + " " + GUIDANCE["visual"]}


def assess(asset_sha256, observation, *, technical_passed=False):
    """Do not infer aesthetic approval or audience traces from technical checks."""
    if observation is None:
        return {"status": "awaiting_asset_bound_editorial_review", "targets": TARGETS.copy(),
                "metrics": None, "technical_passed": technical_passed, "human_approval_required": True,
                "actual_instagram_metrics": False}
    if (not isinstance(asset_sha256, str) or not SHA256.fullmatch(asset_sha256)
            or observation.get("asset_sha256") != asset_sha256
            or observation.get("method") != "editorial_viewing_estimate"):
        raise ValueError("Viewer quality observations must belong to the reviewed media")
    ratings = observation.get("ratings")
    if not isinstance(ratings, dict) or set(ratings) != set(DIMENSIONS):
        raise ValueError("Report every viewer quality dimension")
    for row in ratings.values():
        score, reason = row.get("score"), row.get("reason")
        if (type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 10
                or not isinstance(reason, str) or not reason.strip() or len(reason) > 700):
            raise ValueError("A bounded editorial score requires a concrete observation")
    below = [name for name, target in TARGETS.items() if ratings[name]["score"] < target]
    return {"status": "below_targets" if below else "editorial_targets_met" if technical_passed else "technical_review_pending",
            "asset_sha256": asset_sha256, "method": observation["method"], "metrics": ratings,
            "targets": TARGETS.copy(), "below_targets": below, "technical_passed": technical_passed,
            "human_approval_required": True, "actual_instagram_metrics": False}

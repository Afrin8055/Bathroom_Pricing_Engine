import json, os, re, math
from typing import Dict, Any, List
from Pricing_Logic.Material_db import material_cost
from Pricing_Logic.Labor_Calc import  labor_cost, city_multiplier
from Pricing_Logic.Vat_Rules import vat_for_task

MIN_MARGIN = 0.15  # minimum gross margin
TARGET_MARGIN = 0.25  # desired margin

TASK_KEYS = {
    "tile_removal": ["remove old tiles", "remove tiles", "tile removal", "demolish tiles", "old tiles"],
    "plumbing_shower_redo": ["redo the plumbing for the shower", "redo plumbing", "shower plumbing", "plumbing shower"],
    "toilet_replace": ["replace the toilet", "toilet replace", "new toilet"],
    "vanity_install": ["install a vanity", "vanity install", "install vanity"],
    "wall_repaint": ["repaint the walls", "paint walls", "repaint walls", "painting"],
    "floor_tile_install": ["lay new ceramic floor tiles", "tile the floor", "floor tiles install", "ceramic floor tiles"]
}

def parse_area_m2(text: str) -> float:
    m = re.search(r'(\d+(?:\.\d+)?)\s*m[²2]\b', text, re.IGNORECASE)
    if m:
        return float(m.group(1))
    if re.search(r'\bsmall\b', text, re.IGNORECASE):
        return 4.0
    if re.search(r'\bmedium\b', text, re.IGNORECASE):
        return 6.0
    if re.search(r'\blarge\b', text, re.IGNORECASE):
        return 8.0
    return 4.0

def parse_units(text: str) -> Dict[str, float]:
    units = {}
    units["toilet_replace"] = 1.0 if any(phrase in text.lower() for phrase in ["toilet"]) else 0.0
    units["vanity_install"] = 1.0 if any(phrase in text.lower() for phrase in ["vanity"]) else 0.0
    return units

def parse_city(text: str) -> str:
    m = re.search(r'\b(located in|in)\s+([A-Z][a-zéèêàùïç-]+)\b', text)
    if m:
        return m.group(2)
    for c in ["Paris", "Marseille", "Lyon", "Nice", "Bordeaux", "Toulouse"]:
        if re.search(r'\b'+re.escape(c)+r'\b', text, re.IGNORECASE):
            return c
    return ""

def detect_tasks(text: str) -> List[str]:
    hits = []
    low = text.lower()
    for key, phrases in TASK_KEYS.items():
        for ph in phrases:
            if ph in low:
                hits.append(key)
                break
    if "tile" in low and "floor" in low and "floor_tile_install" not in hits:
        hits.append("floor_tile_install")
    if "paint" in low or "repaint" in low and "wall_repaint" not in hits:
        hits.append("wall_repaint")
    if "remove" in low and "tile" in low and "tile_removal" not in hits:
        hits.append("tile_removal")
    if "toilet" in low and "replace" in low and "toilet_replace" not in hits:
        hits.append("toilet_replace")
    if "vanity" in low and ("install" in low or "fit" in low) and "vanity_install" not in hits:
        hits.append("vanity_install")
    if "plumbing" in low and "shower" in low and "plumbing_shower_redo" not in hits:
        hits.append("plumbing_shower_redo")
    return hits

def compute_confidence(text: str, tasks: List[str], area: float) -> float:
    score = 0.6
    if tasks: score += 0.2
    if area > 0: score += 0.1
    if re.search(r'\b(?:budget|price|quote)\b', text, re.IGNORECASE): score += 0.05
    if parse_city(text): score += 0.05
    if re.search(r'\b(?:maybe|not sure|approximately|around)\b', text, re.IGNORECASE):
        score -= 0.1
    return max(0.0, min(1.0, round(score, 2)))

def ensure_margin(cost_ex_vat: float, target_margin: float = TARGET_MARGIN) -> float:
    desired = 1.0 / (1.0 - max(target_margin, MIN_MARGIN))
    absolute_min = 1.0 / (1.0 - MIN_MARGIN)
    return max(desired, absolute_min)

def build_task_line(task_key: str, qty: float, city: str) -> Dict[str, Any]:
    mat = material_cost(task_key, qty)
    lab = labor_cost(task_key, qty, city)
    cost = mat + lab
    margin_multiplier = ensure_margin(cost, TARGET_MARGIN)
    price_ex_vat = cost * margin_multiplier
    vat_rate = vat_for_task(task_key)
    vat_amount = price_ex_vat * vat_rate
    total_price = price_ex_vat + vat_amount
    return {
        "task": task_key,
        "quantity": qty,
        "city": city or "N/A",
        "labor_cost": round(lab, 2),
        "materials_cost": round(mat, 2),
        "cost_ex_vat": round(cost, 2),
        "margin_applied": round((margin_multiplier - 1.0) / margin_multiplier, 2),
        "price_ex_vat": round(price_ex_vat, 2),
        "vat_rate": vat_rate,
        "vat_amount": round(vat_amount, 2),
        "total_price": round(total_price, 2)
    }

def parse_transcript(text: str) -> Dict[str, Any]:
    area = parse_area_m2(text)
    city = parse_city(text)
    tasks = detect_tasks(text)
    units = parse_units(text)
    qty = {
        "tile_removal": area,
        "plumbing_shower_redo": 1.0 if "plumbing_shower_redo" in tasks else 0.0,
        "toilet_replace": units.get("toilet_replace", 0.0),
        "vanity_install": units.get("vanity_install", 0.0),
        "wall_repaint": area * 2.2,
        "floor_tile_install": area
    }
    qty = {k: v for k, v in qty.items() if k in tasks and v > 0}
    lines = [build_task_line(k, v, city) for k, v in qty.items()]
    subtotal_ex_vat = round(sum(l["price_ex_vat"] for l in lines), 2)
    vat_total = round(sum(l["vat_amount"] for l in lines), 2)
    total_with_vat = round(subtotal_ex_vat + vat_total, 2)
    confidence = compute_confidence(text, tasks, area)
    return {
        "system": "T",
        "zone": "bathroom",
        "city": city or "Unknown",
        "area_m2": area,
        "tasks": lines,
        "subtotal_ex_vat": subtotal_ex_vat,
        "total_vat": vat_total,
        "total_price": total_with_vat,
        "margin_target": TARGET_MARGIN,
        "margin_minimum": MIN_MARGIN,
        "confidence_score": confidence
    }

def generate_quote(transcript: str, output_path: str) -> Dict[str, Any]:
    quote = parse_transcript(transcript)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(quote, f, indent=2)
    return quote

if __name__ == "__main__":
    from pprint import pprint  # Optional: for better print formatting

    #  Change the transcript to anything you want
    transcript = "Medium 4m² bathroom in Paris, remove tiles, replace toilet, repaint walls"

    #  Change output file name if desired
    output_file = "output/my_quote.json"

    # Run the quote generator
    from Pricing_Engine import generate_quote  # only needed if not in same file
    quote = generate_quote(transcript, output_file)

    pprint(quote)  # or use print(quote)

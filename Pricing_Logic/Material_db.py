import json
import os

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "materials.json")

def load_materials():
    with open(DATA_PATH, "r") as f:
        return json.load(f)

def material_cost(task_key: str, quantity: float) -> float:
    """Return material cost for a given task and quantity, including wastage."""
    db = load_materials()
    if task_key not in db:
        return 0.0
    entry = db[task_key]
    base = entry["cost_per_unit"] * max(quantity, 0)
    wastage = base * entry.get("wastage_pct", 0.0)
    return base + wastage


def get_material_cost():
    return None
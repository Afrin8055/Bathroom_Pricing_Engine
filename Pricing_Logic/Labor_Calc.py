CITY_MULTIPLIERS = {
    "paris": 1.25,
    "marseille": 1.05,
    "lyon": 1.10,
    "default": 1.00
}

HOURLY_RATE_EUR = 45.0  # base technician cost per hour

BASELINE_HOURS = {
    "tile_removal": {"per": "m2", "hours": 0.35},
    "plumbing_shower_redo": {"per": "job", "hours": 6.0},
    "toilet_replace": {"per": "unit", "hours": 3.0},
    "vanity_install": {"per": "unit", "hours": 2.5},
    "wall_repaint": {"per": "m2", "hours": 0.12},
    "floor_tile_install": {"per": "m2", "hours": 0.6}
}

def city_multiplier(city: str) -> float:
    if not city:
        return CITY_MULTIPLIERS["default"]
    return CITY_MULTIPLIERS.get(city.strip().lower(), CITY_MULTIPLIERS["default"])

def labor_hours(task_key: str, quantity: float) -> float:
    spec = BASELINE_HOURS.get(task_key)
    if not spec:
        return 0.0
    if spec["per"] in ("m2", "unit"):
        return max(quantity, 0) * spec["hours"]
    elif spec["per"] == "job":
        return spec["hours"]
    return 0.0

def labor_cost(task_key: str, quantity: float, city: str) -> float:
    hrs = labor_hours(task_key, quantity)
    return hrs * HOURLY_RATE_EUR * city_multiplier(city)
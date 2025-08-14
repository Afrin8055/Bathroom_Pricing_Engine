TASK_VAT = {
    "tile_removal": 0.20,
    "plumbing_shower_redo": 0.20,
    "toilet_replace": 0.20,
    "vanity_install": 0.20,
    "wall_repaint": 0.20,
    "floor_tile_install": 0.20
}

def vat_for_task(task_key: str) -> float:
    return TASK_VAT.get(task_key, 0.20)


def get_vat_rate():
    return None
# Bathroom Pricing Engine

A minimal, modular **smart pricing engine** that converts a messy renovation transcript into a structured bathroom quote.

## What it does
- Parses a freeform transcript (e.g. "small 4m² bathroom in Marseille, remove tiles, redo shower plumbing, replace toilet, install vanity, repaint walls, lay ceramic floor tiles").
- Detects tasks, area, city.
- Computes **materials** and **labor** costs per task.
- Applies **margin protection** (target 25% / minimum 15%) and **VAT** (20% default).
- Outputs a structured JSON quote at `output/sample_quote.json` with a global `confidence_score`.
- Includes a **city-based pricing** multiplier.

## How to run
```bash
python pricing_engine.py
This writes output/sample_quote.json.

Or:

from pricing_engine import generate_quote
quote = generate_quote("...transcript...", "output/my_quote.json")
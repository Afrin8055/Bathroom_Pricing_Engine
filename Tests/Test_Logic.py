import json, os, sys, unittest

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from Pricing_Engine import generate_quote


class TestPricingEngine(unittest.TestCase):
    def test_basic_transcript(self):
        transcript = (
            "Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, "
            "redo the plumbing for the shower, replace the toilet, install a vanity, "
            "repaint the walls, and lay new ceramic floor tiles. Budget-conscious. Located in Marseille."
        )
        out = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "test_quote.json")
        quote = generate_quote(transcript, out)

        self.assertIn("tasks", quote)
        self.assertGreater(len(quote["tasks"]), 0)

        plumbing = [t for t in quote["tasks"] if t["task"] == "plumbing_shower_redo"]
        self.assertTrue(plumbing and plumbing[0]["labor_cost"] > 0)
        self.assertEqual(quote["city"], "Marseille")

        subtotal = quote["subtotal_ex_vat"]
        vat = quote["total_vat"]
        total = quote["total_price"]
        self.assertAlmostEqual(round(subtotal + vat, 2), round(total, 2))


if __name__ == "__main__":
    unittest.main()

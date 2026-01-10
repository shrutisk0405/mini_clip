from .base import PaletteReasoner


class MockPaletteReasoner(PaletteReasoner):
    """
    Temporary stand-in for Gemini.
    Used for testing CLIP pipeline.
    """

    def analyze_user(self, user_input: dict) -> dict:
        # user_input is ignored for now
        return {
            "palette_type": "Warm Autumn",
            "accepted_colors": [
                "olive green",
                "rust orange",
                "mustard yellow"
            ],
            "rejected_colors": [
                "cool grey",
                "icy blue"
            ]
        }

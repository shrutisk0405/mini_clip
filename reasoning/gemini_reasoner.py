from .base import PaletteReasoner


class GeminiPaletteReasoner(PaletteReasoner):
    def __init__(self, gemini_client):
        self.client = gemini_client

    def analyze_user(self, user_input: dict) -> dict:
        """
        Later:
        - Send user_input (image analysis, skin tone, etc.) to Gemini
        - Parse structured JSON response
        """

        raise NotImplementedError(
            "Gemini integration not implemented yet."
        )

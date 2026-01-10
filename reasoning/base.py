from abc import ABC, abstractmethod
from typing import Dict, List


class PaletteReasoner(ABC):
    """
    Contract for any palette reasoning engine (Gemini, GPT, rules, etc.)
    """

    @abstractmethod
    def analyze_user(self, user_input: Dict) -> Dict:
        """
        Must return a palette reasoning dict with:
        {
            "palette_type": str,
            "accepted_colors": List[str],
            "rejected_colors": List[str]
        }
        """
        pass

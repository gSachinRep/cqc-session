from typing import Any


class ScoringService:
    """Unified scorer for tests, style, complexity, and AI usage quality."""

    def score_submission(self, payload: dict[str, Any]) -> dict[str, Any]:
        tests_pass_rate = float(payload.get("tests_pass_rate", 0))
        code_quality = float(payload.get("code_quality", 0))
        ai_usage = float(payload.get("ai_usage_quality", 0))
        style = float(payload.get("style", 0))
        final = round(0.45 * tests_pass_rate + 0.25 * code_quality + 0.2 * ai_usage + 0.1 * style, 4)

        return {
            "final_score": final,
            "dimensions": {
                "tests_pass_rate": tests_pass_rate,
                "code_quality": code_quality,
                "ai_usage_quality": ai_usage,
                "style": style,
            },
            "feedback": [
                "Prioritize failing edge-case tests first.",
                "Reduce complexity in one hotspot function.",
            ],
        }


scoring_service = ScoringService()

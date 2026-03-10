from typing import Any


class AutoGraderService:
    def grade_quiz(self, answers: dict[str, Any]) -> dict[str, Any]:
        total = max(1, len(answers))
        correct = sum(1 for _, value in answers.items() if bool(value))
        score = correct / total
        return {
            "score": score,
            "feedback": {
                "summary": f"{correct}/{total} answers marked correct by baseline checker.",
                "next_actions": ["Review incorrect responses", "Attempt the adaptive retry"],
            },
        }


autograder_service = AutoGraderService()

from typing import Any


class LearningPathRecommender:
    def recommend(self, quiz_score: float, time_on_task_minutes: float, engagement_score: float) -> dict[str, Any]:
        difficulty = "review"
        if quiz_score > 0.85 and engagement_score > 0.7:
            difficulty = "harder"
        elif quiz_score < 0.6 or time_on_task_minutes > 2.0 * max(1.0, engagement_score * 10):
            difficulty = "easier"

        return {
            "next_difficulty": difficulty,
            "recommendations": [
                "Run one targeted practice challenge.",
                "Review feedback and retry one missed concept.",
            ],
        }


recommender = LearningPathRecommender()

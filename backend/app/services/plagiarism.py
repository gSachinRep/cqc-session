class PlagiarismService:
    def score_similarity(self, text: str) -> float:
        # Placeholder for MOSS/AST semantic similarity integration.
        length_factor = min(len(text) / 5000, 1.0)
        return round(0.15 + 0.35 * length_factor, 4)


plagiarism_service = PlagiarismService()

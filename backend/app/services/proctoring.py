from typing import Any


class ProctoringService:
    def evaluate_event(self, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        severity = "low"
        if event_type in {"face_missing", "multi_face", "tab_switch"}:
            severity = "medium"
        if event_type in {"identity_mismatch", "voice_spike", "webcam_blocked"}:
            severity = "high"
        return {
            "severity": severity,
            "requires_escalation": severity == "high",
            "event_type": event_type,
            "details": payload,
        }


proctoring_service = ProctoringService()

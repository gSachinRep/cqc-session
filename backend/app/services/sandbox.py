from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any

from app.core.config import settings


@dataclass(frozen=True)
class RuntimeSpec:
    image: str
    filename: str
    command: list[str]


class SandboxService:
    """Isolated code execution via Docker with strict runtime limits."""

    specs = {
        "python": RuntimeSpec("python:3.12-alpine", "main.py", ["python", "/workspace/main.py"]),
        "javascript": RuntimeSpec("node:22-alpine", "main.js", ["node", "/workspace/main.js"]),
        "sql": RuntimeSpec(
            "python:3.12-alpine",
            "main.sql",
            [
                "python",
                "-c",
                (
                    "import sqlite3;"
                    "con=sqlite3.connect(':memory:');"
                    "script=open('/workspace/main.sql').read();"
                    "con.executescript(script);"
                    "print('SQL script executed successfully')"
                ),
            ],
        ),
    }

    def run(self, language: str, code: str, stdin: str = "") -> dict[str, Any]:
        lang = language.lower()
        if settings.sandbox_provider == "docker":
            try:
                return self._run_docker(lang, code, stdin)
            except Exception as exc:
                if not settings.sandbox_allow_mock_fallback:
                    raise
                return self._mock_result(lang, code, stdin, error=str(exc))

        return self._mock_result(lang, code, stdin)

    def _run_docker(self, language: str, code: str, stdin: str) -> dict[str, Any]:
        spec = self.specs.get(language)
        if not spec:
            raise ValueError(f"Unsupported language: {language}")

        if not shutil.which("docker"):
            raise RuntimeError("Docker CLI not found in PATH")

        with tempfile.TemporaryDirectory(prefix="lms-sandbox-") as temp_dir:
            workdir = Path(temp_dir)
            source_path = workdir / spec.filename
            source_path.write_text(code, encoding="utf-8")

            cmd = [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--cpus",
                "0.50",
                "--memory",
                "256m",
                "--pids-limit",
                "128",
                "--read-only",
                "--tmpfs",
                "/tmp:rw,noexec,nosuid,size=64m",
                "-v",
                f"{workdir}:/workspace:ro",
                "--workdir",
                "/workspace",
                spec.image,
                *spec.command,
            ]

            proc = subprocess.run(
                cmd,
                input=stdin,
                text=True,
                capture_output=True,
                timeout=8,
                check=False,
            )

            status = "completed" if proc.returncode == 0 else "failed"
            return {
                "language": language,
                "status": status,
                "exit_code": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "stdin": stdin,
                "runtime": "docker",
            }

    def _mock_result(self, language: str, code: str, stdin: str, error: str = "") -> dict[str, Any]:
        preview = code[:120]
        return {
            "language": language,
            "status": "mocked",
            "stdout": f"[mock-exec] accepted {language} program: {preview}",
            "stderr": error,
            "stdin": stdin,
            "runtime": "mock",
        }


sandbox_service = SandboxService()

"""Morvat's local static-analysis core."""
from pathlib import Path
from typing import Any
from morvat.persona import get_morvat_commentary
from morvat.tools import perform_code_autopsy, scan_security_risks

WEIGHTS = {"critical": 35, "high": 20, "medium": 10, "low": 3}
MAX_SOURCE_BYTES = 1_000_000


class MorvatAgent:
    def __init__(self, memory: Any | None = None) -> None:
        self.memory = memory

    def audit_source(self, target: str, source_code: str, *, persist: bool = True) -> dict[str, Any]:
        size = len(source_code.encode("utf-8"))
        if size > MAX_SOURCE_BYTES:
            raise ValueError(f"Amostra acima do limite de {MAX_SOURCE_BYTES // 1_000_000} MB.")
        autopsy = perform_code_autopsy(source_code)
        security = scan_security_risks(source_code)
        findings = autopsy["findings"] + security
        score = min(100, sum(WEIGHTS.get(item["severity"], 0) for item in findings))
        findings.sort(key=lambda item: (WEIGHTS.get(item["severity"], 0), -item.get("line", 0)), reverse=True)
        report = {
            "target": target,
            "entropy_score": score,
            "status": "critico" if score >= 70 else "alto" if score >= 40 else "moderado" if score >= 15 else "estavel",
            "commentary": get_morvat_commentary(score),
            "valid_syntax": autopsy["valid_syntax"],
            "stats": autopsy["stats"],
            "findings": findings,
            "security_count": len(security),
            "autopsy_count": len(autopsy["findings"]),
        }
        if persist and self.memory:
            self.memory.record(report)
        return report

    def audit_file(self, file_path: str, *, persist: bool = True) -> dict[str, Any]:
        path = Path(file_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")
        if path.suffix.lower() != ".py":
            raise ValueError("A autópsia AST desta versão aceita arquivos Python (.py).")
        if path.stat().st_size > MAX_SOURCE_BYTES:
            raise ValueError("Arquivo acima do limite de 1 MB.")
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("O arquivo precisa usar codificação UTF-8.") from exc
        return self.audit_source(str(path), source, persist=persist)

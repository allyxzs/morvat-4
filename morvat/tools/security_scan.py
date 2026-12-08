"""Conservative Python AST security heuristics with secret-safe output."""
import ast
import re
from typing import Any

SENSITIVE = re.compile(r"(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key)")
PLACEHOLDER = re.compile(r"(?i)(?:example|placeholder|your[_ -]|change[_ -]?me|replace[_ -]?me|<[^>]+>|\*{3,}|^$)")


def _names(target: ast.AST) -> list[str]:
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        return [name for item in target.elts for name in _names(item)]
    if isinstance(target, ast.Attribute):
        return [target.attr]
    return []


def _snippet(source_lines: list[str], line: int, redact: bool = False) -> str:
    if not (1 <= line <= len(source_lines)):
        return ""
    raw = source_lines[line - 1].strip()
    if redact:
        left = raw.split("=", 1)[0].strip() if "=" in raw else "credential"
        return f'{left} = "[valor ocultado]"'
    # Mask string contents in every flagged line so another pattern cannot leak a secret.
    return re.sub(r"(?s)(['\"]).*?\1", '"[texto ocultado]"', raw)[:120]


def _finding(line: int, severity: str, category: str, title: str, detail: str, source_lines: list[str], redact: bool = False, points: int = 0) -> dict[str, Any]:
    return {"line": line, "severity": severity, "category": category, "title": title, "detail": detail, "snippet": _snippet(source_lines, line, redact), "points": points}


class SecurityVisitor(ast.NodeVisitor):
    def __init__(self, source_lines: list[str]) -> None:
        self.source_lines = source_lines
        self.findings: list[dict[str, Any]] = []

    def _secret_assignment(self, target: ast.AST, value: ast.AST) -> None:
        names = _names(target)
        if not any(SENSITIVE.search(name) for name in names):
            return
        if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
            return
        secret = value.value.strip()
        if len(secret) < 6 or PLACEHOLDER.search(secret):
            return
        line = getattr(target, "lineno", getattr(value, "lineno", 1))
        self.findings.append(_finding(line, "critical", "segredos", "Possível segredo no código", "Remova o valor do fonte e use um gerenciador de segredos ou variável de ambiente. O conteúdo foi ocultado.", self.source_lines, redact=True, points=35))

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            self._secret_assignment(target, node.value)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value:
            self._secret_assignment(node.target, node.value)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ""
        full_name = ""
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            full_name = f"{node.func.value.id}.{node.func.attr}"
        if name in {"eval", "exec"}:
            self.findings.append(_finding(node.lineno, "high", "injeção", f"Uso de `{name}()`", "Evite executar texto dinâmico. Prefira uma operação explícita com entradas validadas.", self.source_lines, points=22))
        elif full_name == "os.system":
            self.findings.append(_finding(node.lineno, "high", "processos", "Comando via `os.system`", "Considere `subprocess.run` com lista de argumentos e sem shell.", self.source_lines, points=20))
        elif name in {"run", "Popen", "call", "check_call", "check_output"} and node.args:
            shell_true = any(keyword.arg == "shell" and isinstance(keyword.value, ast.Constant) and keyword.value.value is True for keyword in node.keywords)
            if shell_true:
                self.findings.append(_finding(node.lineno, "high", "processos", "Processo com `shell=True`", "Comandos concatenados podem permitir injeção. Passe os argumentos em uma lista sem shell.", self.source_lines, points=20))
        elif full_name in {"pickle.load", "pickle.loads"}:
            self.findings.append(_finding(node.lineno, "high", "desserialização", "Desserialização não confiável", "Dados pickle podem executar código ao serem carregados. Aceite apenas fontes confiáveis ou use formato seguro.", self.source_lines, points=22))
        elif full_name == "yaml.load":
            safe_loader = any(keyword.arg in {"Loader", "loader"} and isinstance(keyword.value, ast.Attribute) and keyword.value.attr == "SafeLoader" for keyword in node.keywords)
            if not safe_loader:
                self.findings.append(_finding(node.lineno, "high", "desserialização", "`yaml.load` sem loader seguro", "Use `yaml.safe_load` ou configure explicitamente `SafeLoader`.", self.source_lines, points=20))
        self.generic_visit(node)


def scan_security_risks(source_code: str) -> list[dict[str, Any]]:
    lines = source_code.splitlines()
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        # Keep the secret scan useful even when parsing fails by examining assignment-shaped lines.
        findings = []
        pattern = re.compile(r"(?i)(password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key)\s*=\s*(['\"])([^'\"]{6,})\2")
        for number, line in enumerate(lines, 1):
            match = pattern.search(line)
            if match and not PLACEHOLDER.search(match.group(3).strip()):
                findings.append(_finding(number, "critical", "segredos", "Possível segredo no código", "Remova o valor do fonte e use um gerenciador de segredos ou variável de ambiente. O conteúdo foi ocultado.", lines, redact=True, points=35))
        return findings
    visitor = SecurityVisitor(lines)
    visitor.visit(tree)
    return visitor.findings

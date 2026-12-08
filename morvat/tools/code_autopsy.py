"""AST-based maintainability checks for Python source. The input is never executed."""
import ast
from typing import Any


def _finding(line: int, severity: str, category: str, title: str, detail: str, points: int) -> dict[str, Any]:
    return {"line": line, "severity": severity, "category": category, "title": title, "detail": detail, "points": points}


class CodeAutopsy(ast.NodeVisitor):
    def __init__(self) -> None:
        self.findings: list[dict[str, Any]] = []
        self.function_count = 0
        self.class_count = 0
        self.branch_count = 0

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.function_count += 1
        self._inspect_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.function_count += 1
        self._inspect_function(node)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.class_count += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.findings.append(_finding(node.lineno, "high", "robustez", "Captura de exceção ampla", "Prefira capturar os tipos de erro esperados para não ocultar falhas inesperadas.", 18))
        if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            self.findings.append(_finding(node.lineno, "medium", "robustez", "Bloco de exceção vazio", "O erro é descartado. Registre, trate ou propague a exceção.", 10))
        self.generic_visit(node)

    def visit_Global(self, node: ast.Global) -> None:
        self.findings.append(_finding(node.lineno, "medium", "arquitetura", "Estado global mutável", "Considere injetar o estado como dependência ou mantê-lo em um objeto explícito.", 9))
        self.generic_visit(node)

    def visit_If(self, node: ast.If) -> None:
        self.branch_count += 1
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        self.branch_count += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> None:
        self.branch_count += 1
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        self.branch_count += 1
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:
        self.branch_count += 1
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        self.branch_count += max(1, len(node.values) - 1)
        self.generic_visit(node)

    def _inspect_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        args = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
        if node.args.vararg:
            args.append(node.args.vararg)
        if node.args.kwarg:
            args.append(node.args.kwarg)
        if node.name != "__init__" and node.returns is None:
            self.findings.append(_finding(node.lineno, "low", "tipagem", "Retorno sem anotação", f"Adicione uma anotação de retorno em `{node.name}` para tornar o contrato mais claro.", 3))
        if any(arg.arg != "self" and arg.annotation is None for arg in args):
            self.findings.append(_finding(node.lineno, "low", "tipagem", "Parâmetro sem anotação", f"Revise as anotações de tipo da função `{node.name}`.", 2))
        body_size = len(node.body)
        if body_size > 30:
            self.findings.append(_finding(node.lineno, "medium", "manutenibilidade", "Função extensa", f"`{node.name}` contém {body_size} instruções diretas; dividir etapas pode facilitar revisão e manutenção.", 8))
        for default, arg in zip(node.args.defaults, node.args.args[-len(node.args.defaults):] if node.args.defaults else []):
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.findings.append(_finding(default.lineno, "high", "robustez", "Valor mutável como padrão", f"O padrão de `{arg.arg}` é compartilhado entre chamadas. Use `None` e crie o valor dentro da função.", 15))


def perform_code_autopsy(source_code: str) -> dict[str, Any]:
    """Parse and inspect Python source without importing or executing it."""
    line_count = len(source_code.splitlines())
    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        finding = _finding(exc.lineno or 1, "high", "sintaxe", "Erro de sintaxe", exc.msg, 20)
        return {"valid_syntax": False, "findings": [finding], "stats": {"lines": line_count, "functions": 0, "classes": 0, "branches": 0}}
    visitor = CodeAutopsy()
    visitor.visit(tree)
    return {
        "valid_syntax": True,
        "findings": visitor.findings,
        "stats": {"lines": line_count, "functions": visitor.function_count, "classes": visitor.class_count, "branches": visitor.branch_count},
    }

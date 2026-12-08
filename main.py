"""Command-line entry point for Morvat 2."""
import argparse
import sys
from morvat import __version__
from morvat.agent import MorvatAgent
from morvat.config import config
from morvat.memory import EpisodicCrypt


def _agent() -> MorvatAgent:
    return MorvatAgent(EpisodicCrypt(config.memory_path))


def _print_report(report: dict) -> None:
    score = report["entropy_score"]
    shade = "\033[91m" if score >= 70 else "\033[93m" if score >= 40 else "\033[96m"
    reset = "\033[0m"
    print(f"\n  MORVAT {__version__}  /  AUTÓPSIA ESTÁTICA")
    print("  " + "─" * 56)
    print(f"  alvo          {report['target']}")
    print(f"  entropia      {shade}{score:>3}/100{reset}  ·  {report['status'].upper()}")
    print(f"  sintaxe       {'válida' if report['valid_syntax'] else 'inválida'}")
    print(f"  achados       {len(report['findings'])}  ·  {report['security_count']} segurança")
    print(f"  linhas        {report['stats']['lines']}  ·  funções {report['stats']['functions']}  ·  classes {report['stats']['classes']}")
    print(f"\n  {report['commentary']}")
    for item in report["findings"]:
        marker = {"critical": "✹", "high": "▲", "medium": "◆", "low": "·"}.get(item["severity"], "·")
        print(f"\n  {marker} [{item['severity'].upper()}] L{item['line']} · {item['title']}")
        print(f"    {item['detail']}")
        if item.get("snippet"):
            print(f"    {item['snippet']}")


def _history() -> None:
    rows = _agent().memory.recent(20)
    if not rows:
        print("A cripta ainda está vazia. Inicie uma auditoria para guardar o primeiro registro.")
        return
    print(f"\n  CRIPTA DE MEMÓRIA  /  {len(rows)} registros recentes")
    print("  " + "─" * 74)
    for row in rows:
        print(f"  #{row['id']:<4} {row['timestamp'][:19]:<20} {row['target'][:34]:<35} {row['entropy_score']:>3}/100  {row['findings_count']} achados")


def _chat() -> None:
    print("Morvat / guia local. Digite 'sair' para encerrar.")
    print("Pergunte sobre uso, segurança ou o significado do índice de entropia.\n")
    while True:
        try:
            message = input("Você > ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\nMorvat encerrou a vigília.")
            return
        if message in {"sair", "exit", "quit"}:
            print("Morvat encerrou a vigília.")
            return
        if "segurança" in message or "senha" in message or "segredo" in message:
            answer = "Mantenha credenciais fora do fonte. O scanner oculta o valor detectado; revise o histórico de exposição e rotacione qualquer segredo real."
        elif "entropia" in message or "pontuação" in message:
            answer = "A entropia é um indicador heurístico de prioridade, ponderado pela gravidade dos achados. Não é uma nota de qualidade nem substitui uma revisão humana."
        elif "interface" in message or "web" in message or "painel" in message:
            answer = "Abra o painel local com python main.py web; ele fica ligado a 127.0.0.1 por padrão."
        else:
            answer = "Posso explicar a auditoria estática, a pontuação de entropia ou os sinais de segurança. Para analisar um arquivo, use python main.py audit caminho.py."
        print(f"Morvat > {answer}\n")


def cli() -> int:
    parser = argparse.ArgumentParser(prog="morvat", description="Morvat — auditor estático local de código Python")
    parser.add_argument("--version", action="version", version=f"Morvat {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="analisa um arquivo Python")
    audit.add_argument("file", help="caminho para um arquivo .py (máximo 1 MB)")
    sub.add_parser("history", help="mostra as auditorias guardadas localmente")
    web = sub.add_parser("web", help="abre o dashboard local")
    web.add_argument("--host", default=None, help="interface de rede; o padrão é 127.0.0.1")
    web.add_argument("--port", type=int, default=None, help="porta local; o padrão é 8765")
    sub.add_parser("chat", help="guia rápido por comandos")
    args = parser.parse_args()
    try:
        if args.command == "audit":
            _print_report(_agent().audit_file(args.file))
        elif args.command == "history":
            _history()
        elif args.command == "chat":
            _chat()
        elif args.command == "web":
            from morvat.web import serve
            serve(host=args.host or config.host, port=args.port or config.port)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())

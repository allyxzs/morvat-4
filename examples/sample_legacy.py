import subprocess

# Valor demonstrativo e fictício: o verificador nunca revela strings sensíveis.
password = "morvat-demo-credential-123"


def restore(path):
    try:
        return eval(path)
    except:
        pass


def run_backup(command):
    subprocess.run(command, shell=True)

"""O Chrome da Central: o Chrome instalado na máquina, com perfil próprio (só o login do Studio) e depuração só em
127.0.0.1. Fica aberto entre uma demanda e outra; cada rodada do agente se conecta a ele e usa a própria aba."""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

PORTA_PADRAO = 9333
RAIZ = Path(__file__).resolve().parent.parent
PERFIL_PADRAO = RAIZ / "dados" / "navegador-studio"


def caminho_chrome() -> str | None:
    candidatos = [
        os.environ.get("CENTRAL_CHROME", ""),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        str(Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe"),
    ]
    for c in candidatos:
        if c and Path(c).is_file():
            return c
    return shutil.which("chrome") or shutil.which("google-chrome")


def esta_aberto(porta: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", porta)) == 0


def abrir(perfil: Path, porta: int, sem_janela: bool = False) -> subprocess.Popen:
    exe = caminho_chrome()
    if not exe:
        raise RuntimeError("Não encontrei o Google Chrome instalado. Instale o Chrome ou defina CENTRAL_CHROME.")
    Path(perfil).mkdir(parents=True, exist_ok=True)
    args = [exe, f"--user-data-dir={perfil}", f"--remote-debugging-port={porta}",
            "--remote-debugging-address=127.0.0.1", "--no-first-run", "--no-default-browser-check",
            "--disable-features=ChromeWhatsNewUI"]
    if sem_janela:
        args += ["--headless=new", "--window-size=1400,900"]
    else:
        args += ["--new-window", "--window-size=1400,900", "about:blank"]
    flags = 0
    if os.name == "nt":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
    for _ in range(100):
        if esta_aberto(porta):
            return proc
        time.sleep(0.2)
    proc.kill()
    raise RuntimeError(f"O Chrome da Central não abriu a porta {porta}.")


def garantir(perfil: Path = PERFIL_PADRAO, porta: int = PORTA_PADRAO) -> subprocess.Popen | None:
    """Abre o Chrome da Central se ele não estiver aberto. Devolve o processo novo, ou None se já estava aberto."""
    if esta_aberto(porta):
        return None
    return abrir(perfil, porta)

"""Installe tout puis démarre l'application : python lancer.py"""
import os, secrets, shutil, subprocess, sys, venv
from pathlib import Path

os.chdir(Path(__file__).parent)
py = Path("venv") / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not py.exists():
    venv.create("venv", with_pip=True)
if not Path(".env").exists():
    Path(".env").write_text(f"SECRET_KEY={secrets.token_urlsafe(48)}\nDEBUG=1\nHOTEL_NOM=Mon Hôtel\nHOTEL_ADRESSE=Dakar\nHOTEL_TEL=\n", encoding="utf-8")
if Path("db.sqlite3").exists():  # sauvegarde à chaque démarrage
    Path("sauvegardes").mkdir(exist_ok=True)
    from datetime import date
    shutil.copy("db.sqlite3", f"sauvegardes/db-{date.today()}.sqlite3")
for commande in (["-m", "pip", "install", "-q", "-r", "requirements.txt"], ["manage.py", "makemigrations"],
                 ["manage.py", "migrate"], ["manage.py", "demo"], ["manage.py", "runserver"]):
    subprocess.run([str(py), *commande], check=True)

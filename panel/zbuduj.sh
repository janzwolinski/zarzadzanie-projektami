#!/bin/sh
# Składa panel projektu (jedna strona HTML) z plików repozytorium projektu: zadania.md (z archiwum zrobionych epików),
# pytania.md i decyzje.md teczek z kierownik.yaml (bez niego: klienci/*) oraz wspolne/plan-pracy-zespolu.md.
# Czyta tylko kierownik.yaml i pliki .md, nic poza nimi.
# Użycie: panel/zbuduj.sh <repozytorium_projektu> [plik_wyjściowy]
set -e
[ -n "$1" ] || { echo "Użycie: $0 <repozytorium_projektu> [plik_wyjściowy]" >&2; exit 1; }
TU="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$1" && pwd)"
WYJ="${2:-/tmp/panel-projektu/panel.html}"
mkdir -p "$(dirname "$WYJ")"
TMP="$(mktemp -d)"
python3 "$TU/odczyt.py" "$REPO" "$TMP/stan.json"
REPO="$REPO" TU="$TU" TMP="$TMP" WYJ="$WYJ" python3 - <<'PY'
import json, os, subprocess
repo, tu, tmp, wyj = (os.environ[k] for k in ("REPO", "TU", "TMP", "WYJ"))
st = json.load(open(os.path.join(tmp, "stan.json"), encoding="utf-8"))
git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()
log = lambda f: git("log", "-1", f"--format={f}", "--date=format:%d.%m.%Y %H:%M")
commit = log("%h")
adres = git("remote", "get-url", "origin")
st["repozytorium"] = os.path.basename(adres).removesuffix(".git") if adres else os.path.basename(repo)
st["odczyt"] = f"{log('%cd')}, commit {commit}"
dane = json.dumps(st, ensure_ascii=False).replace("</", "<\\/")
s = open(os.path.join(tu, "szablon.html"), encoding="utf-8").read()
s = s.replace("__DANE__", dane).replace("__COMMIT__", commit)
open(wyj, "w", encoding="utf-8").write(s)
print("panel:", wyj, "| repozytorium", st["repozytorium"], "| commit", commit)
PY
rm -rf "$TMP"

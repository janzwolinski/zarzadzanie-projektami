#!/usr/bin/env bash
# Kopiuje umiejętność „kierownik-projektu” do repozytorium projektu:
#   <repozytorium>/.claude/skills/kierownik-projektu/
# Użycie: ./skrypty/zainstaluj.sh <ścieżka-do-repozytorium> [--na-sucho]
# Nie zatwierdza zmian w gicie — to robisz sam, na osobnej gałęzi.
set -euo pipefail

zrodlo="$(cd "$(dirname "$0")/.." && pwd)/umiejetnosc/kierownik-projektu"
cel_repo="${1:-}"
na_sucho="${2:-}"

if [ -z "$cel_repo" ]; then
  echo "Użycie: $0 <ścieżka-do-repozytorium> [--na-sucho]" >&2
  exit 1
fi
if [ ! -d "$cel_repo/.git" ]; then
  echo "To nie jest repozytorium git: $cel_repo" >&2
  exit 1
fi

cel="$cel_repo/.claude/skills/kierownik-projektu"
echo "Źródło: $zrodlo"
echo "Cel:    $cel"

if [ -d "$cel" ]; then
  echo "Cel już istnieje — różnice (stara → nowa):"
  diff -ru "$cel" "$zrodlo" || true
else
  echo "Cel nie istnieje — zostanie utworzony."
fi

if [ "$na_sucho" = "--na-sucho" ]; then
  echo "Tryb na sucho: niczego nie zmieniono."
  exit 0
fi

mkdir -p "$cel"
cp -R "$zrodlo"/. "$cel"/
echo "Skopiowano. Sprawdź w repozytorium projektu: git status"

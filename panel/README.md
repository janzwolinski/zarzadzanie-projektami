# Panel projektu

Wersja tymczasowa, zanim powstanie portal projektów (`../portal/`). Jedna strona HTML ze stanem prac projektu:
przegląd z procentem ukończenia, epiki, tablica statusów historii, blokery, pytania, decyzje i plan zespołu.

Czyta wyłącznie pliki `.md` z repozytorium projektu (format: `../umiejetnosc/kierownik-projektu/SKILL.md`, część „Format”):
- `klienci/*/zadania.md`, `pytania.md`, `decyzje.md`;
- `wspolne/plan-pracy-zespolu.md`, jeśli istnieje.

Nie łączy się z żadną bazą danych ani z chmurą.

```
./panel/zbuduj.sh ~/Projects/claritwin-klienci /tmp/panel-projektu/panel.html
```

- `odczyt.py` — czyta pliki i zapisuje stan jako JSON. Teczka bez `zadania.md` jest pomijana, a brak sekcji
  (np. „Odłożone”) nie wyłącza teczki.
- `szablon.html` — wygląd strony. Dane trafiają w miejsce `__DANE__`, numer commita do `<meta name="panel-commit">`
  i pod nazwę w menu („Stan z …”).
- `zbuduj.sh` — składa jedno z drugim; nazwę repozytorium bierze z adresu `origin`.

Na razie panel zakłada układ `claritwin-klienci` (teczki w `klienci/`, osoby Jan i Daniel). Odczyt układu
z `kierownik.yaml` projektu to osobne zadanie (razem z portalem).

**To repozytorium jest publiczne.** W kodzie nie może być nazw klientów, osób z ich strony ani liczb z projektów;
dane trafiają do strony dopiero przy budowie. Zbudowanej strony nie wrzucamy do repozytorium ani na hosting —
publikujemy ją jako prywatny artefakt Jana w claude.ai („Projekty ClariTwin”). Odświeża ją zadanie zaplanowane
co godzinę w dni robocze 8–18, tylko gdy na `main` projektu jest nowy commit (decyzja Jana z 02.12.2026).

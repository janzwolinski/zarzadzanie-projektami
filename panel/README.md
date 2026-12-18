# Panel projektu

Wersja tymczasowa, zanim powstanie portal projektów (`../portal/`). Jedna strona HTML ze stanem prac projektu:
przegląd z procentem ukończenia, epiki, tablica statusów historii, blokery, pytania, decyzje i plan zespołu.

Czyta wyłącznie `kierownik.yaml` i pliki `.md` z repozytorium projektu (format: `../umiejetnosc/kierownik-projektu/SKILL.md`,
część „Format”):
- teczki z `kierownik.yaml` (`teczki` → `sciezka`; bez tego pliku `klienci/*`), a w każdej `zadania.md`, archiwum
  zrobionych epików (`zadania-archiwum.md` albo plik z pola `archiwum` teczki), `pytania.md`, `decyzje.md`;
- `wspolne/plan-pracy-zespolu.md`, jeśli istnieje.

Nie łączy się z żadną bazą danych ani z chmurą.

```
./panel/zbuduj.sh ~/Projects/claritwin-klienci /tmp/panel-projektu/panel.html
```

- `odczyt.py` — czyta pliki i zapisuje stan jako JSON. Teczka bez `zadania.md` jest pomijana, a brak sekcji
  (np. „Odłożone”) nie wyłącza teczki.
- Archiwum czyta tym samym parserem co `zadania.md`, ale bez wymogu „Gdzie jesteśmy”, i łączy oba pliki: inicjatywy
  po numerze, epiki i historie według numerów; każdy epik i historia pamięta plik (`zrodlo`). Brak archiwum to nie błąd.
  Numer E albo H w obu plikach: zostaje wersja z `zadania.md`, a ostrzeżenie widać przy budowie (`UWAGA …`) i w przeglądzie
  panelu. Ostrzega też, gdy w archiwum jest epik o statusie innym niż `zrobione`.
- `testy/test_odczyt.py` — testy odczytu na wymyślonej teczce: `python3 -m unittest discover -s panel/testy -v`.
- `szablon.html` — wygląd strony. Dane trafiają w miejsce `__DANE__`, numer commita do `<meta name="panel-commit">`
  i pod nazwę w menu („Stan z …”).
- `zbuduj.sh` — składa jedno z drugim; nazwę repozytorium bierze z adresu `origin`.

Teczki i plik archiwum panel bierze z `kierownik.yaml` (czyta tylko blok `teczki`, bez biblioteki YAML). Osoby (Jan i Daniel)
i sekcja „Czeka na Daniela” są jeszcze wpisane na sztywno — ich odczyt z `kierownik.yaml` to osobne zadanie (razem z portalem).

**To repozytorium jest publiczne.** W kodzie nie może być nazw klientów, osób z ich strony ani liczb z projektów;
dane trafiają do strony dopiero przy budowie. Zbudowanej strony nie wrzucamy do repozytorium ani na hosting —
publikujemy ją jako prywatny artefakt Jana w claude.ai („Projekty ClariTwin”). Odświeża ją zadanie zaplanowane
co godzinę w dni robocze 8–18, tylko gdy na `main` projektu jest nowy commit (decyzja Jana z 02.12.2026).

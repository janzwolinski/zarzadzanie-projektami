# Rejestr zmian

## Archiwum zrobionych epików w panelu · 18.12.2026

- Od decyzji U5 w `claritwin-klienci` zrobione epiki przy zamknięciu dnia przechodzą z `zadania.md` do `zadania-archiwum.md`
  i panel przestał je widzieć (znikały z liczników, pasków i widoku epików).
- `kierownik.yaml`: opcjonalne pole teczki `archiwum` (nazwa pliku obok `zadania.md`); bez niego panel czyta
  `zadania-archiwum.md`, jeśli jest. Panel czyta teraz listę `teczki` z `kierownik.yaml` (dotąd `klienci/*` na sztywno).
- `panel/odczyt.py`: archiwum tym samym parserem, bez wymogu „Gdzie jesteśmy”; łączenie inicjatyw po numerze, epiki
  i historie według numerów; powtórzony numer → ostrzeżenie, wersja z `zadania.md` zostaje.
- `panel/szablon.html`: epiki i historie z archiwum ze źródłem, archiwum w „Źródło” i stopce, ostrzeżenia w przeglądzie;
  „Czeka na: H12/Z3” wskazuje historię H12.
- `panel/testy/`: testy odczytu. `SKILL.md`: pole `archiwum` i plik archiwum w części „Format”.

## Panel projektu · 08.12.2026

- `panel/`: skrypty budujące stronę HTML ze stanem prac z `zadania.md`, `pytania.md`, `decyzje.md` (procent ukończenia, epiki, tablica, blokery, pytania, decyzje, plan zespołu). Przeniesione z `claritwin-klienci` (gałąź `jan/panel-projektu`, prośba #133 zamknięta bez scalania), bo narzędzia kierownika projektu żyją tutaj.
- `zbuduj.sh` przyjmuje ścieżkę repozytorium projektu jako argument; z kodu usunięte nazwy związane z klientami (repozytorium publiczne).

## Repozytorium · 03.12.2026

- Nazwa `zarzadzanie-projektami`: w jednym repozytorium umiejętność i portal projektów, bo łączy je format plików.
- Umiejętność w `umiejetnosc/kierownik-projektu/`, portal w `portal/` (na razie sam opis założeń).

## 0.1 · 02.12.2026

Pierwsza wersja (zapisana na koncie Claude 02.12.2026, przeniesiona do repozytorium 03.12.2026).

- Pliki projektu: `kierownik.yaml`, `zadania.md`, `pytania.md`, `decyzje.md`.
- Hierarchia zadań: inicjatywa (I) → epik (E) → historia użytkownika (H) → zadanie (Z); zadania jako kroki planu sesji.
- Statusy historii: do zrobienia · w toku · do przeglądu · czeka · zrobione; status epiku wynika z historii.
- Przebieg sesji: przed pracą (plan do akceptacji), w trakcie, na koniec sesji.
- Format tabel czytany przez portal projektów po nazwach kolumn.

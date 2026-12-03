# Kierownik projektu — umiejętność dla Claude

Umiejętność, która prowadzi projekt w plikach repozytorium: `zadania.md`, `pytania.md`, `decyzje.md` i `kierownik.yaml`.
Claude zakłada projekt, planuje sesję jako zadania, odhacza postęp, zamyka sesję i odpowiada na pytania o stan —
zawsze w tym samym formacie, który czyta portal projektów.

To repozytorium jest **jedynym źródłem umiejętności**. Kopie w innych repozytoriach i na koncie Claude aktualizujemy stąd.

## Co jest w środku

| Plik | Do czego |
|---|---|
| `kierownik-projektu/SKILL.md` | sama umiejętność — instrukcje dla Claude i format plików |
| `skrypty/zainstaluj.sh` | kopiuje umiejętność do innego repozytorium (`.claude/skills/kierownik-projektu/`) |
| `zmiany.md` | rejestr wersji: co i dlaczego się zmieniło |

## Jak użyć w repozytorium projektu

Claude Code (na komputerze i w aplikacji Claude, w sesji w chmurze) wczytuje umiejętności z folderu
`.claude/skills/` repozytorium. Umiejętność musi więc być **w repozytorium projektu**, a nie tylko na Twoim komputerze —
inaczej osoby pracujące w innych sesjach (np. Daniel) jej nie zobaczą.

1. Sprawdź, co skrypt zrobi (niczego nie zmienia):
   ```
   ./skrypty/zainstaluj.sh ~/Projects/claritwin-klienci --na-sucho
   ```
2. Zainstaluj:
   ```
   ./skrypty/zainstaluj.sh ~/Projects/claritwin-klienci
   ```
3. W repozytorium projektu: nowa gałąź, zatwierdzenie zmian, prośba o włączenie zmian — jak każda inna zmiana.
4. Sprawdzenie: w sesji Claude Code wpisz `/kierownik-projektu` albo zapytaj „gdzie jesteśmy?”. Claude powinien
   zacząć od `kierownik.yaml` (albo zaproponować założenie projektu, jeśli go nie ma).

## Jak użyć w rozmowie w aplikacji Claude

Umiejętność jest też zapisana na koncie Claude. Po zmianie w tym repozytorium zaktualizuj ją na koncie
(poproś Claude o propozycję zmiany umiejętności i zatwierdź kartę) — inaczej rozmowy będą korzystać ze starej wersji.

## Jak zmieniać umiejętność

1. Zmiana zawsze tutaj, na gałęzi `jan/<opis>`.
2. Wpis w `zmiany.md`: data, co, dlaczego.
3. **Zmiana formatu plików** (nagłówki, separator ` · `, nazwy kolumn tabel, statusy) = zmiana w portalu projektów
   w tej samej chwili. Portal czyta te pliki — bez tego przestanie je rozumieć.
4. Po scaleniu: `zainstaluj.sh` w każdym repozytorium, które jej używa, i aktualizacja na koncie Claude.

## Gdzie jest używana

| Repozytorium | Od kiedy | Uwagi |
|---|---|---|
| `claritwin-klienci` | — | do zainstalowania; zasady własne projektu w `CLAUDE.md` mają pierwszeństwo |

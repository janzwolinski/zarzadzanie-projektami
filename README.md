# Zarządzanie projektami

Jeden system do prowadzenia wszystkich projektów Jana (ClariTwin, OvocMalinovi i kolejne):

- **umiejętność „kierownik projektu”** — Claude prowadzi projekt w plikach repozytorium projektu
  (`zadania.md`, `pytania.md`, `decyzje.md`, `kierownik.yaml`): planuje sesję, odhacza postęp, zamyka sesję,
  odpowiada na pytania o stan;
- **portal projektów** (Firebase) — pulpit, który czyta te same pliki ze wszystkich repozytoriów projektów
  i pokazuje stan każdemu tylko w jego projektach.

Oba korzystają z tego samego formatu plików. Dlatego leżą w jednym repozytorium: zmiana formatu i dostosowanie portalu
idą w jednej prośbie o włączenie zmian i nie mogą się rozjechać.

## Co jest w środku

| Ścieżka | Do czego |
|---|---|
| `umiejetnosc/kierownik-projektu/SKILL.md` | umiejętność — instrukcje dla Claude; na razie zawiera też opis formatu plików |
| `portal/` | portal projektów (Firebase) — do zbudowania |
| `panel/` | panel projektu (strona HTML z plików projektu) — wersja tymczasowa przed portalem |
| `skrypty/zainstaluj.sh` | kopiuje umiejętność do repozytorium projektu (`.claude/skills/kierownik-projektu/`) |
| `zmiany.md` | rejestr wersji: co i dlaczego się zmieniło |

Format plików jest dziś opisany w `SKILL.md` (część „Format”). Gdy powstanie portal, przeniesiemy go do osobnego
`format.md`, do którego odwołają się umiejętność i portal — jedno miejsce na umowę.

## Jak użyć umiejętności w repozytorium projektu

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

Umiejętność jest też zapisana na koncie Claude (do rozmów w aplikacji). Po zmianie tutaj zaktualizuj ją na koncie —
poproś Claude o propozycję zmiany umiejętności i zatwierdź kartę.

## Jak zmieniać

1. Zmiana zawsze tutaj, na gałęzi `jan/<opis>`.
2. Wpis w `zmiany.md`: data, co, dlaczego.
3. **Zmiana formatu plików** (nagłówki, separator ` · `, nazwy kolumn tabel, statusy) = zmiana w portalu w tej samej
   prośbie o włączenie zmian.
4. Po scaleniu: `zainstaluj.sh` w każdym repozytorium, które używa umiejętności, i aktualizacja na koncie Claude.

## Dostęp do portalu

Kto widzi który projekt (np. Janek tylko OvocMalinovi, Daniel tylko ClariTwin) **nie** jest zapisane w tym repozytorium
ani w kodzie strony. Lista dostępu leży w Firebase, a sprawdza ją serwer — przeglądarka niczego nie rozstrzyga.
Klucze i hasła tylko w sekretach, nigdy w repozytorium.

## Gdzie jest używana umiejętność

| Repozytorium | Od kiedy | Uwagi |
|---|---|---|
| `claritwin-klienci` | — | do zainstalowania; zasady własne projektu w `CLAUDE.md` mają pierwszeństwo |
| `OvocMalinovi` | — | do zainstalowania |

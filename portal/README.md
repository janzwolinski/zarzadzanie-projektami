# Portal projektów

Do zbudowania. Pulpit na Firebase, który czyta `kierownik.yaml`, `zadania.md`, `pytania.md` i `decyzje.md`
z repozytoriów projektów i pokazuje stan prac.

Założenia (z rozmowy 02.12.2026):
- Firebase, nie artefakt.
- Każdy projekt w osobnym repozytorium.
- Każda osoba widzi tylko swoje projekty; lista dostępu w Firebase, sprawdzana po stronie serwera.
- Format plików — `../umiejetnosc/kierownik-projektu/SKILL.md`, część „Format” (docelowo `../format.md`).

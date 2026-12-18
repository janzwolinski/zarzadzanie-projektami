"""Testy odczytu zadania.md z archiwum zrobionych epików (panel/odczyt.py).

Uruchomienie: python3 -m unittest discover -s panel/testy -v
Dane są wymyślone (repozytorium publiczne).
"""
import sys, tempfile, textwrap, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import odczyt  # noqa: E402

ZADANIA = """\
# Przykład — zadania

## Gdzie jesteśmy (18.12.2026)
- Etap: budowa.
- Najbliższy krok: E4.

## I1 · Wdrożenie Przykład

### E2 · Chmura · w toku
Cel: zasoby w dev.

#### H4 · Konto usługi · w toku
- Osoba: Jan

### E4 · Dane · czeka
Cel: pierwsza paczka.

#### H9 · Paczka w raw · czeka
- Osoba: Jan · Czeka na: H2/Z1
- [ ] Z1. Załadować

#### H6 · Arkusz ustawień · do zrobienia
- Osoba: Daniel

## I2 · Utrzymanie

### E5 · Comiesięczna obsługa · do zrobienia
Cel: paczka co miesiąc.

#### H10 · Pierwszy miesiąc · do zrobienia
"""

ARCHIWUM = """\
# Przykład — zadania: archiwum

Zrobione epiki przeniesione z `zadania.md`. Numery bez zmian.

## I1 · Wdrożenie Przykład

### E1 · Start · zrobione
Cel: umowa i teczka.

#### H1 · Umowa · zrobione
- Osoba: Jan · Zrobione: 01.12.2026

#### H5 · Karta klienta (z H1) · zrobione
- Osoba: Daniel

#### H2 · Identyfikator · zrobione
- Osoba: Jan
- [x] Z1. Wpis w rejestrze

### E3 · Kod wspólny · zrobione
Cel: jeden kod dla wielu klientów.

#### H3 · Wspólne kontrole · zrobione
"""


class Teczka(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        self.teczka = self.repo / "klienci" / "przyklad"
        self.teczka.mkdir(parents=True)
        self.pisz("zadania.md", ZADANIA)
        self.pisz("pytania.md", "# Przykład — pytania\n\n## Otwarte\n\n## Zamknięte\n")
        self.pisz("decyzje.md", "# Przykład — rejestr decyzji\n")

    def tearDown(self):
        self._tmp.cleanup()

    def pisz(self, nazwa, tekst, folder=None):
        (folder or self.teczka).joinpath(nazwa).write_text(textwrap.dedent(tekst), encoding="utf-8")

    def stan(self):
        return odczyt.czytaj_repozytorium(self.repo)["klienci"][0]


class Polaczenie(Teczka):
    def setUp(self):
        super().setUp()
        self.pisz("zadania-archiwum.md", ARCHIWUM)

    def test_inicjatywy_laczone_po_numerze(self):
        k = self.stan()
        self.assertEqual([(i["nr"], i["nazwa"]) for i in k["inicjatywy"]],
                         [("I1", "Wdrożenie Przykład"), ("I2", "Utrzymanie")])
        self.assertEqual({e["nr"] for e in k["epiki"] if e["inicjatywa"] == "I1"}, {"E1", "E2", "E3", "E4"})

    def test_epiki_i_historie_wedlug_numerow(self):
        k = self.stan()
        self.assertEqual([e["nr"] for e in k["epiki"]], ["E1", "E2", "E3", "E4", "E5"])
        self.assertEqual([z["nr"] for z in k["zadania"]], ["H1", "H2", "H5", "H4", "H3", "H6", "H9", "H10"])

    def test_zrodlo_i_liczniki(self):
        k = self.stan()
        self.assertEqual(k["archiwum"], "zadania-archiwum.md")
        self.assertEqual({e["nr"]: e["zrodlo"] for e in k["epiki"]},
                         {"E1": "zadania-archiwum.md", "E2": "zadania.md", "E3": "zadania-archiwum.md",
                          "E4": "zadania.md", "E5": "zadania.md"})
        self.assertEqual(sum(z["status"] == "zrobione" for z in k["zadania"]), 4)
        self.assertEqual(len(k["zadania"]), 8)
        self.assertEqual(k["ostrzezenia"], [])

    def test_historia_z_czeka_na_jest_w_archiwum(self):
        k = self.stan()
        h2 = next(z for z in k["zadania"] if z["nr"] == "H2")
        self.assertEqual((h2["status"], h2["zrodlo"], h2["epik"]), ("zrobione", "zadania-archiwum.md", "E1"))

    def test_archiwum_bez_gdzie_jestesmy_i_bez_pol_w_wynikach(self):
        k = self.stan()
        self.assertEqual(k["data_stanu"], "18.12.2026")
        self.assertEqual(k["gdzie_jestesmy"], ["Etap: budowa.", "Najbliższy krok: E4."])


class Ostrzezenia(Teczka):
    def test_powtorzony_numer_epiku_i_historii(self):
        self.pisz("zadania-archiwum.md", ARCHIWUM + textwrap.dedent("""
            ### E4 · Dane (stara kopia) · zrobione

            #### H6 · Arkusz ustawień (stara kopia) · zrobione

            #### H11 · Paczka próbna · zrobione
            """))
        k = self.stan()
        e4 = [e for e in k["epiki"] if e["nr"] == "E4"]
        h6 = [z for z in k["zadania"] if z["nr"] == "H6"]
        self.assertEqual(len(e4), 1)
        self.assertEqual((e4[0]["nazwa"], e4[0]["zrodlo"]), ("Dane", "zadania.md"))
        self.assertEqual(len(h6), 1)
        self.assertEqual((h6[0]["status"], h6[0]["zrodlo"]), ("do zrobienia", "zadania.md"))
        tekst = " | ".join(k["ostrzezenia"])
        self.assertIn("E4 jest w zadania.md i w zadania-archiwum.md", tekst)
        self.assertIn("H6 jest w zadania.md (E4) i w zadania-archiwum.md (E4)", tekst)
        # historia z niepowtórzonym numerem nie ginie
        self.assertIn("H11", [z["nr"] for z in k["zadania"]])

    def test_epik_niezrobiony_w_archiwum(self):
        self.pisz("zadania-archiwum.md", ARCHIWUM.replace("### E3 · Kod wspólny · zrobione", "### E3 · Kod wspólny · w toku"))
        k = self.stan()
        self.assertIn("E3", [e["nr"] for e in k["epiki"]])
        self.assertTrue(any("E3 w zadania-archiwum.md ma status „w toku”" in o for o in k["ostrzezenia"]))

    def test_inna_nazwa_inicjatywy(self):
        self.pisz("zadania-archiwum.md", ARCHIWUM.replace("## I1 · Wdrożenie Przykład", "## I1 · Wdrożenie"))
        k = self.stan()
        self.assertEqual(k["inicjatywy"][0]["nazwa"], "Wdrożenie Przykład")
        self.assertTrue(any(o.startswith("I1: inna nazwa inicjatywy") for o in k["ostrzezenia"]))


class BezArchiwum(Teczka):
    def test_teczka_bez_archiwum_jak_dotad(self):
        k = self.stan()
        self.assertIsNone(k["archiwum"])
        self.assertEqual(k["ostrzezenia"], [])
        self.assertEqual([e["nr"] for e in k["epiki"]], ["E2", "E4", "E5"])
        self.assertEqual([z["nr"] for z in k["zadania"]], ["H4", "H9", "H6", "H10"])  # kolejność z pliku, bez zmian

    def test_teczka_bez_gdzie_jestesmy_dalej_pomijana(self):
        self.pisz("zadania.md", ZADANIA.replace("## Gdzie jesteśmy (18.12.2026)", "## Stan"))
        self.assertEqual(odczyt.czytaj_repozytorium(self.repo)["klienci"], [])


class Ustawienia(Teczka):
    def kierownik(self, teczki):
        self.pisz("kierownik.yaml", "# ustawienia\nprojekt: przyklad\nnazwa: Przykład\nteczki:\n" + teczki +
                  "osoby:\n  jan: programista\nzasady: CLAUDE.md\n", folder=self.repo)

    def test_pole_archiwum_z_inna_nazwa(self):
        self.kierownik("  - sciezka: klienci/*   # teczki klientów\n    archiwum: zrobione.md\n")
        self.pisz("zrobione.md", ARCHIWUM)
        self.pisz("zadania-archiwum.md", ARCHIWUM.replace("E3 ·", "E7 ·"))  # bez znaczenia, bo ustawienie wskazuje inny plik
        k = self.stan()
        self.assertEqual(k["archiwum"], "zrobione.md")
        self.assertEqual([e["nr"] for e in k["epiki"]], ["E1", "E2", "E3", "E4", "E5"])
        self.assertEqual(odczyt.teczki_z_ustawien(self.repo), [{"sciezka": "klienci/*", "archiwum": "zrobione.md"}])

    def test_pole_archiwum_bez_pliku_to_nie_blad(self):
        self.kierownik("  - sciezka: klienci/*\n    archiwum: zadania-archiwum.md\n")
        k = self.stan()
        self.assertIsNone(k["archiwum"])
        self.assertEqual(k["ostrzezenia"], [])
        self.assertEqual(len(k["zadania"]), 4)

    def test_bez_pola_archiwum_czyta_plik_domyslny(self):
        self.kierownik("  - sciezka: klienci/*\n")
        self.pisz("zadania-archiwum.md", ARCHIWUM)
        self.assertEqual(self.stan()["archiwum"], "zadania-archiwum.md")

    def test_sciezka_z_ustawien(self):
        inne = self.repo / "projekty" / "drugi"
        inne.mkdir(parents=True)
        for plik in ("zadania.md", "pytania.md", "decyzje.md"):
            (inne / plik).write_text((self.teczka / plik).read_text(encoding="utf-8"), encoding="utf-8")
        self.kierownik("  - sciezka: projekty/*\n")
        self.assertEqual([k["id"] for k in odczyt.czytaj_repozytorium(self.repo)["klienci"]], ["drugi"])

    def test_bez_kierownik_yaml_klienci(self):
        self.assertEqual(odczyt.teczki_z_ustawien(self.repo), [{"sciezka": "klienci/*"}])


if __name__ == "__main__":
    unittest.main()

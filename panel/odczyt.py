"""Czyta zadania.md (z archiwum zrobionych epików), pytania.md i decyzje.md teczek projektu i zapisuje stan jako JSON.

Teczki i nazwę pliku archiwum bierze z kierownik.yaml projektu (lista `teczki`, pola `sciezka` i `archiwum`);
bez kierownik.yaml czyta klienci/*. Użycie: python3 odczyt.py <repozytorium_projektu> <plik.json>
"""
import json, re, sys
from pathlib import Path

GLOWNY = "zadania.md"
ARCHIWUM = "zadania-archiwum.md"  # nazwa domyślna, gdy teczka w kierownik.yaml nie ma pola `archiwum`


def czysc(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"~~(.+?)~~", r"\1", t)
    return t.strip()


def sekcje(tekst, poziom):
    """Dzieli markdown na sekcje według nagłówków danego poziomu."""
    wynik, nazwa, linie = {}, None, []
    znacznik = "#" * poziom + " "
    for l in tekst.splitlines():
        if l.startswith(znacznik):
            if nazwa is not None:
                wynik[nazwa] = linie
            nazwa, linie = l[len(znacznik):].strip(), []
        elif nazwa is not None:
            linie.append(l)
    if nazwa is not None:
        wynik[nazwa] = linie
    return wynik


def tabela(linie):
    wiersze = [l for l in linie if l.startswith("|")]
    if len(wiersze) < 3:
        return []
    naglowki = [c.strip() for c in wiersze[0].strip("|").split("|")]
    dane = []
    for w in wiersze[2:]:
        komorki = [czysc(c) for c in w.strip().strip("|").split("|")]
        dane.append(dict(zip(naglowki, komorki)))
    return dane


def numer(nr):
    """Klucz sortowania numeru: E5 → ('E', 5), H44 → ('H', 44)."""
    m = re.match(r"^([A-Z]+)(\d+)$", nr)
    return (m.group(1), int(m.group(2))) if m else (nr, 0)


# --- kierownik.yaml

def teczki_z_ustawien(repo):
    """Lista teczek z kierownik.yaml: [{"sciezka": "klienci/*", "archiwum": "zadania-archiwum.md"}, …].

    Czyta tylko blok `teczki` (lista słowników z prostymi wartościami), bez biblioteki YAML.
    Bez pliku albo bez teczek — dotychczasowy układ klienci/*.
    """
    domyslne = [{"sciezka": "klienci/*"}]
    plik = repo / "kierownik.yaml"
    if not plik.exists():
        return domyslne
    wynik, w_teczkach, biezaca = [], False, None
    for l in plik.read_text(encoding="utf-8").splitlines():
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        l = re.sub(r"\s+#.*$", "", l)
        if not l.startswith((" ", "\t", "-")):  # klucz najwyższego poziomu
            w_teczkach = l.split(":")[0].strip() == "teczki"
            continue
        if not w_teczkach:
            continue
        m = re.match(r"^\s*(-\s+)?([\w-]+):\s*(.*)$", l)
        if not m:
            continue
        if m.group(1):
            biezaca = {}
            wynik.append(biezaca)
        if biezaca is not None:
            biezaca[m.group(2)] = m.group(3).strip().strip("\"'")
    return [t for t in wynik if t.get("sciezka")] or domyslne


def foldery(repo, sciezka):
    if any(c in sciezka for c in "*?["):
        return sorted(p for p in repo.glob(sciezka) if p.is_dir())
    p = repo / sciezka
    return [p] if p.is_dir() else []


# --- zadania.md i archiwum

def czytaj_liste(tekst, zrodlo):
    """Inicjatywy, epiki i historie z pliku w układzie zadania.md; każdy epik i historia pamięta plik (`zrodlo`)."""
    inicjatywy, epiki, zadania = [], [], []
    ini = ep = za = None
    for l in tekst.splitlines():
        m = re.match(r"^## (I\d+) · (.+)$", l)
        if m:
            ini = {"nr": m.group(1), "nazwa": m.group(2).strip()}; inicjatywy.append(ini); ep = za = None; continue
        m = re.match(r"^### (E\d+) · (.+) · ([^·]+)$", l)
        if m and ini:
            ep = {"nr": m.group(1), "nazwa": m.group(2).strip(), "status": m.group(3).strip(), "inicjatywa": ini["nr"],
                  "cel": "", "termin": "", "zrodlo": zrodlo}
            epiki.append(ep); za = None; continue
        m = re.match(r"^#### ([HZ]\d+) · (.+) · ([^·]+)$", l)
        if m and ep:
            za = {"nr": m.group(1), "tytul": m.group(2).strip(), "status": m.group(3).strip(), "epik": ep["nr"],
                  "pola": {}, "notatki": [], "kroki": [], "zrodlo": zrodlo}
            zadania.append(za); continue
        if l.startswith("## "):
            ini = ep = za = None; continue
        if za:
            k = re.match(r"^- \[([ x])\] (.+)", l)
            if k:
                za["kroki"].append({"zrobione": k.group(1) == "x", "tekst": czysc(k.group(2))})
            elif l.startswith("- ") and not za["pola"] and not za["notatki"] and re.match(r"^- [A-ZŁŚŻ][\wąęółżźćń ]+: ", l):
                for cz in l[2:].split(" · "):
                    kl, _, w = cz.partition(": ")
                    za["pola"][kl.strip()] = w.strip()
            elif l.startswith("- ") or re.match(r"^\s+- ", l):
                za["notatki"].append({"wciecie": l.startswith(" "), "tekst": czysc(re.sub(r"^\s*- ", "", l))})
        elif ep and not za:
            if l.startswith("Cel: "): ep["cel"] = l[5:].strip()
            elif l.startswith("Termin: "): ep["termin"] = l[8:].strip()
            elif l.startswith("Warunek: "): ep["cel"] += " " + l.strip()
    for za in zadania:
        za["osoba"] = za["pola"].get("Osoba", "")
    return inicjatywy, epiki, zadania


def polacz(glowny, archiwum, plik_arch):
    """Łączy dane zadania.md z archiwum. Zwraca (inicjatywy, epiki, zadania, ostrzeżenia).

    Inicjatywy łączy po numerze, epiki i historie układa według numerów. Numer obecny w obu plikach:
    zostaje wersja z zadania.md, kopia z archiwum jest pomijana z ostrzeżeniem.
    """
    ini_g, ep_g, za_g = glowny
    ini_a, ep_a, za_a = archiwum
    ostrz = []

    inicjatywy = {i["nr"]: i for i in ini_g}
    for i in ini_a:
        if i["nr"] not in inicjatywy:
            inicjatywy[i["nr"]] = i
        elif inicjatywy[i["nr"]]["nazwa"] != i["nazwa"]:
            ostrz.append(f"{i['nr']}: inna nazwa inicjatywy w {plik_arch} („{i['nazwa']}”) niż w {GLOWNY} "
                         f"(„{inicjatywy[i['nr']]['nazwa']}”); panel pokazuje nazwę z {GLOWNY}")

    epiki = list(ep_g)
    nr_ep = {e["nr"] for e in ep_g}
    for e in ep_a:
        if e["nr"] in nr_ep:
            ostrz.append(f"{e['nr']} jest w {GLOWNY} i w {plik_arch}; panel pokazuje epik z {GLOWNY}, kopię z archiwum pomija")
            continue
        if e["status"] != "zrobione":
            ostrz.append(f"{e['nr']} w {plik_arch} ma status „{e['status']}”; w archiwum powinny być tylko epiki zrobione")
        epiki.append(e)

    zadania = list(za_g)
    gdzie = {z["nr"]: z["epik"] for z in za_g}
    for z in za_a:
        if z["nr"] in gdzie:
            ostrz.append(f"{z['nr']} jest w {GLOWNY} ({gdzie[z['nr']]}) i w {plik_arch} ({z['epik']}); "
                         f"panel pokazuje historię z {GLOWNY}, kopię z archiwum pomija")
            continue
        zadania.append(z)

    epiki.sort(key=lambda e: numer(e["nr"]))
    kolej = {e["nr"]: i for i, e in enumerate(epiki)}
    zadania.sort(key=lambda z: (kolej.get(z["epik"], len(kolej)), numer(z["nr"])))
    return sorted(inicjatywy.values(), key=lambda i: numer(i["nr"])), epiki, zadania, ostrz


def klient(teczka, archiwum=None):
    """Stan jednej teczki. `archiwum` — nazwa pliku archiwum z kierownik.yaml (None: zadania-archiwum.md, jeśli jest)."""
    # --- zadania.md (+ archiwum zrobionych epików)
    z = (teczka / GLOWNY).read_text(encoding="utf-8")
    glowne = sekcje(z, 2)

    gdzie_naglowek = next(k for k in glowne if k.startswith("Gdzie jesteśmy"))
    gdzie = [czysc(l[2:]) for l in glowne[gdzie_naglowek] if l.startswith("- ")]
    data_stanu = re.search(r"\((.+?)\)", gdzie_naglowek).group(1)

    dane = czytaj_liste(z, GLOWNY)
    ostrzezenia, plik_arch = [], None
    nazwa_arch = archiwum or ARCHIWUM
    if (teczka / nazwa_arch).is_file():
        # archiwum nie ma „Gdzie jesteśmy” — tego nie sprawdzamy
        try:
            arch = czytaj_liste((teczka / nazwa_arch).read_text(encoding="utf-8"), nazwa_arch)
        except Exception as e:
            arch = ([], [], [])
            ostrzezenia.append(f"nie udało się przeczytać {nazwa_arch} ({e!r}); panel pokazuje tylko {GLOWNY}")
        else:
            plik_arch = nazwa_arch
            if not arch[1]:
                ostrzezenia.append(f"w {nazwa_arch} nie ma żadnego epiku w układzie „### E1 · <nazwa> · zrobione”")
        inicjatywy, epiki, zadania, o = polacz(dane, arch, nazwa_arch)
        ostrzezenia += o
    else:
        inicjatywy, epiki, zadania = dane

    # --- pytania.md
    p = (teczka / "pytania.md").read_text(encoding="utf-8")
    pg = sekcje(p, 2)
    pytania = []
    for grupa, linie in sekcje("\n".join(pg.get("Otwarte", [])), 3).items():  # grupa pytań (nagłówek ###) = adresat
        for w in tabela(linie):
            pytania.append({"nr": w.get("Nr", ""), "do": grupa, "pytanie": w.get("Pytanie", ""), "stan": w.get("Stan", "")})
    klucz_odl = next((k for k in pg if k.startswith("Odłożone")), None)
    odlozone = [{"nr": w.get("Nr", ""), "do": "odłożone", "pytanie": w.get("Pytanie", ""), "stan": "odłożone"} for w in tabela(pg[klucz_odl])] if klucz_odl else []
    zamkniete = len(tabela(pg.get("Zamknięte", [])))

    # --- decyzje.md
    d = (teczka / "decyzje.md").read_text(encoding="utf-8")
    dg = sekcje(d, 2)
    czeka = []
    for w in tabela(dg.get("Czeka na Daniela", [])):
        czeka.append({"nr": w.get("Nr", ""), "decyzja": w.get("Decyzja", ""), "pytanie": w.get("Pytanie", "")})

    karta = teczka / "README.md"
    nazwa = teczka.name
    if karta.exists():
        m = re.search(r"^# (.+)$", karta.read_text(encoding="utf-8"), re.M)
        if m:
            nazwa = czysc(m.group(1)).split(" — ")[0]
    return {
        "id": teczka.name, "klient": nazwa, "data_stanu": data_stanu, "gdzie_jestesmy": gdzie,
        "archiwum": plik_arch, "ostrzezenia": ostrzezenia,
        "inicjatywy": inicjatywy, "epiki": epiki, "zadania": zadania, "pytania_otwarte": pytania,
        "pytania_odlozone": odlozone, "pytania_zamkniete": zamkniete, "decyzje_czeka_na_daniela": czeka,
    }


# --- plan pracy zespołu (wspólny dla klientów) i plany z sesji

def lista_krokow(linie):
    wynik = []
    for l in linie:
        m = re.match(r"^- \[([ x])\] (.+)", l)
        if m:
            wynik.append({"zrobione": m.group(1) == "x", "tekst": czysc(m.group(2))})
    return wynik


def plan_zespolu(repo):
    wynik = []
    pz = repo / "wspolne" / "plan-pracy-zespolu.md"
    if pz.exists():
        for rozdzial, linie in sekcje(pz.read_text(encoding="utf-8"), 2).items():
            pod = sekcje("\n".join(linie), 3)
            if not pod:
                pod = {rozdzial: linie}
            else:
                pod = {f"{rozdzial} · {k}": v for k, v in pod.items()}
            for nazwa, l in pod.items():
                k = lista_krokow(l)
                if k:
                    wynik.append({"nazwa": nazwa, "kroki": k})
    return wynik


def plany(repo):
    """Plany pracy z sesji (plany/*.md): nagłówek, pola "- Osoba:", "- Gałąź:", "- Stan:", kroki z polami wyboru."""
    wynik = []
    for plik in sorted((repo / "plany").glob("*.md")) if (repo / "plany").exists() else []:
        t = plik.read_text(encoding="utf-8")
        tytul = re.search(r"^# (.+)$", t, re.M)
        pole = lambda n: (re.search(rf"^- {n}:\s*(.+)$", t, re.M) or [None, ""])[1].strip()
        wynik.append({
            "plik": f"plany/{plik.name}",
            "tytul": czysc(tytul.group(1)) if tytul else plik.stem,
            "klient": pole("Klient"), "osoba": pole("Osoba"), "galaz": pole("Gałąź"), "stan": pole("Stan"),
            "kroki": lista_krokow(t.splitlines()),
        })
    return wynik


def czytaj_repozytorium(repo):
    klienci, widziane = [], set()
    for ust in teczki_z_ustawien(repo):
        for teczka in foldery(repo, ust["sciezka"]):
            if teczka in widziane or not (teczka / GLOWNY).exists():
                continue
            widziane.add(teczka)
            try:
                klienci.append(klient(teczka, ust.get("archiwum") or None))
            except Exception as e:  # teczka w innym układzie nie psuje panelu pozostałych
                print("pominięta teczka", teczka.name, "-", repr(e))
    return {"klienci": klienci, "plan_zespolu": plan_zespolu(repo), "plany": plany(repo)}


def main(repo, wyjscie):
    stan = czytaj_repozytorium(repo)
    wyjscie.write_text(json.dumps(stan, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in stan["klienci"]:
        st = {}
        for za in k["zadania"]: st[za["status"]] = st.get(za["status"], 0) + 1
        arch = sum(e["zrodlo"] != GLOWNY for e in k["epiki"])
        print(k["id"], "| epiki", len(k["epiki"]), f"(z archiwum {arch})" if k["archiwum"] else "(bez archiwum)",
              "| zadania", len(k["zadania"]), st,
              "| podzadania", sum(len(z["kroki"]) for z in k["zadania"]), "| pytania", len(k["pytania_otwarte"]))
        for o in k["ostrzezenia"]:
            print(f"UWAGA {k['id']}: {o}", file=sys.stderr)
    pz = stan["plan_zespolu"]
    print("plan zespołu:", sum(x["zrobione"] for s_ in pz for x in s_["kroki"]), "/", sum(len(s_["kroki"]) for s_ in pz),
          "| plany:", len(stan["plany"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

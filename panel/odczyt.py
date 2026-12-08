"""Czyta zadania.md, pytania.md i decyzje.md teczki klienta i zapisuje stan projektu jako JSON."""
import json, re, sys
from pathlib import Path

repo = Path(sys.argv[1])
wyjscie = Path(sys.argv[2])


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


def osoba(t):
    p = t[:60]
    if re.match(r"^(\*\*)?Jan\b", t) or "(Jan)" in p or "Porządki (Jan)" in p:
        return "Jan"
    if re.match(r"^(\*\*)?Daniel\b", t) or "Uwagi Daniela" in p:
        return "Daniel"
    if t.startswith(("Doradca", "Log ", "Repozytorium")):
        return "Jan"
    return "Jan i Daniel"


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


def klient(teczka):
    # --- zadania.md
    z = (teczka / "zadania.md").read_text(encoding="utf-8")
    glowne = sekcje(z, 2)

    gdzie_naglowek = next(k for k in glowne if k.startswith("Gdzie jesteśmy"))
    gdzie = [czysc(l[2:]) for l in glowne[gdzie_naglowek] if l.startswith("- ")]
    data_stanu = re.search(r"\((.+?)\)", gdzie_naglowek).group(1)

    # inicjatywy → epiki → zadania → podzadania
    inicjatywy, epiki, zadania = [], [], []
    ini = ep = za = None
    for l in z.splitlines():
        m = re.match(r"^## (I\d+) · (.+)$", l)
        if m:
            ini = {"nr": m.group(1), "nazwa": m.group(2).strip()}; inicjatywy.append(ini); ep = za = None; continue
        m = re.match(r"^### (E\d+) · (.+) · ([^·]+)$", l)
        if m and ini:
            ep = {"nr": m.group(1), "nazwa": m.group(2).strip(), "status": m.group(3).strip(), "inicjatywa": ini["nr"], "cel": "", "termin": ""}
            epiki.append(ep); za = None; continue
        m = re.match(r"^#### ([HZ]\d+) · (.+) · ([^·]+)$", l)
        if m and ep:
            za = {"nr": m.group(1), "tytul": m.group(2).strip(), "status": m.group(3).strip(), "epik": ep["nr"],
                  "pola": {}, "notatki": [], "kroki": []}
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

    # --- pytania.md
    p = (teczka / "pytania.md").read_text(encoding="utf-8")
    pg = sekcje(p, 2)
    adresaci = {}  # grupa pytań (nagłówek ###) = adresat
    pytania = []
    for grupa, linie in sekcje("\n".join(pg.get("Otwarte", [])), 3).items():
        for w in tabela(linie):
            nr = w.get("Nr", "")
            kto = adresaci.get(grupa, grupa)
            pytania.append({"nr": nr, "do": kto, "pytanie": w.get("Pytanie", ""), "stan": w.get("Stan", "")})
    klucz_odl = next((k for k in pg if k.startswith("Odłożone")), None)
    odlozone = [{"nr": w.get("Nr", ""), "do": "odłożone", "pytanie": w.get("Pytanie", ""), "stan": "odłożone"} for w in tabela(pg[klucz_odl])] if klucz_odl else []
    zamkniete = len(tabela(pg.get("Zamknięte", [])))

    # --- decyzje.md
    d = (teczka / "decyzje.md").read_text(encoding="utf-8")
    dg = sekcje(d, 2)
    czeka = []
    for w in tabela(dg.get("Czeka na Daniela", [])):
        czeka.append({"nr": w.get("Nr", ""), "decyzja": w.get("Decyzja", ""), "pytanie": w.get("Pytanie", "")})
    wszystkie_decyzje = sum(len(tabela(l)) for l in sekcje(d, 3).values()) + sum(
        len(tabela(l)) for k, l in dg.items() if k not in ("Czeka na Daniela", "Zasady"))

    karta = teczka / "README.md"
    nazwa = teczka.name
    if karta.exists():
        m = re.search(r"^# (.+)$", karta.read_text(encoding="utf-8"), re.M)
        if m:
            nazwa = czysc(m.group(1)).split(" — ")[0]
    return {
        "id": teczka.name, "klient": nazwa, "data_stanu": data_stanu, "gdzie_jestesmy": gdzie,
        "inicjatywy": inicjatywy, "epiki": epiki, "zadania": zadania, "pytania_otwarte": pytania,
        "pytania_odlozone": odlozone, "pytania_zamkniete": zamkniete, "decyzje_czeka_na_daniela": czeka,
    }


# --- plan pracy zespołu (wspólny dla klientów)
def lista_krokow(linie):
    wynik = []
    for l in linie:
        m = re.match(r"^- \[([ x])\] (.+)", l)
        if m:
            wynik.append({"zrobione": m.group(1) == "x", "tekst": czysc(m.group(2))})
    return wynik

plan_zespolu = []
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
                plan_zespolu.append({"nazwa": nazwa, "kroki": k})

# --- plany pracy z sesji (plany/*.md): nagłówek, pola "- Osoba:", "- Gałąź:", "- Stan:", kroki z polami wyboru
plany = []
for plik in sorted((repo / "plany").glob("*.md")) if (repo / "plany").exists() else []:
    t = plik.read_text(encoding="utf-8")
    tytul = re.search(r"^# (.+)$", t, re.M)
    pole = lambda n: (re.search(rf"^- {n}:\s*(.+)$", t, re.M) or [None, ""])[1].strip()
    plany.append({
        "plik": f"plany/{plik.name}",
        "tytul": czysc(tytul.group(1)) if tytul else plik.stem,
        "klient": pole("Klient"), "osoba": pole("Osoba"), "galaz": pole("Gałąź"), "stan": pole("Stan"),
        "kroki": lista_krokow(t.splitlines()),
    })

klienci = []
for teczka in sorted((repo / "klienci").iterdir()):
    if (teczka / "zadania.md").exists():
        try:
            klienci.append(klient(teczka))
        except Exception as e:  # teczka w innym układzie nie psuje panelu pozostałych
            print("pominięta teczka", teczka.name, "-", repr(e))

stan = {"klienci": klienci, "plan_zespolu": plan_zespolu, "plany": plany}
wyjscie.write_text(json.dumps(stan, ensure_ascii=False, indent=1), encoding="utf-8")

for k in klienci:
    st = {}
    for za in k["zadania"]: st[za["status"]] = st.get(za["status"], 0) + 1
    print(k["id"], "| epiki", len(k["epiki"]), "| zadania", len(k["zadania"]), st,
          "| podzadania", sum(len(z["kroki"]) for z in k["zadania"]), "| pytania", len(k["pytania_otwarte"]))
print("plan zespołu:", sum(x["zrobione"] for s_ in plan_zespolu for x in s_["kroki"]), "/", sum(len(s_["kroki"]) for s_ in plan_zespolu), "| plany:", len(plany))

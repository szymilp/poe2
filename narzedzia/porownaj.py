"""Lokalny odczyt eksportów PoB 2 z poe.ninja. Skrypt nie zapisuje plików."""

import argparse
import base64
import json
import re
import sys
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime
from pathlib import Path


BUILDS = Path(__file__).resolve().parents[1] / "builds"
STATYSTYKI = """Life EnergyShield Mana Spirit SpiritUnreserved Str Dex Int Armour
                Evasion FireResist ColdResist LightningResist ChaosResist
                LifeRegenRecovery ManaRegenRecovery MainHandAccuracy HitChance""".split()
SEKCJE = ("postac", "statystyki", "konfiguracja", "umiejetnosci", "sprzet", "drzewko")
CZAS = "%Y%m%d%H%M"


def nazwa_postaci(folder):
    indeks = folder / "README.md"
    with indeks.open(encoding="utf-8-sig") as plik:
        naglowek = plik.readline().strip()
    wynik = re.fullmatch(r"#\s+(.+?)\s+·\s+(\S+)", naglowek)
    if not wynik:
        raise ValueError(f'{indeks} powinien zaczynać się od "# Nazwa buildu · Nazwa_postaci"')
    return wynik[2]


def katalog(folder, postac):
    """Indeksuj po czasie z nazwy. Nie rozpakowuj zrzutów podczas sprawdzania wpisów."""
    wzor = re.compile(re.escape(postac) + r"_(\d{12})(?:\.txt)?$")
    pliki = {}
    for plik in sorted(folder.iterdir()):
        if not plik.is_file() or plik.name.startswith("."):
            continue
        wynik = wzor.fullmatch(plik.name)
        if not wynik:
            print(f"Sprawdź nazwę pominiętego pliku: {plik.name}", file=sys.stderr)
            continue
        try:
            data = datetime.strptime(wynik[1], CZAS)
        except ValueError as blad:
            raise ValueError(f"Niepoprawna data w nazwie {plik.name}") from blad
        if data in pliki and plik.read_bytes() != pliki[data][0].read_bytes():
            raise ValueError(f"Dwa różne eksporty z tej samej minuty: {pliki[data][0].name} i {plik.name}")
        pliki.setdefault(data, []).append(plik)
    return dict(sorted(pliki.items()))


def eksporty(folder, postac, sesja=None):
    """Zwróć wskazany lub ostatni zrzut i, jeśli istnieje, jego poprzednika."""
    pliki = katalog(folder, postac)
    if not pliki:
        raise ValueError(f"Brak eksportów postaci {postac} w {folder}")
    daty = list(pliki)
    indeks = len(daty) - 1
    if sesja is not None:
        try:
            indeks = [data.strftime(CZAS) for data in daty].index(sesja)
        except ValueError as blad:
            raise ValueError(f"Nie znaleziono sesji {sesja} dla {postac}. Sprawdź --lista.") from blad
    return [pliki[d][0] for d in daty[max(0, indeks - 1):indeks + 1]]


def lista(build):
    folder = BUILDS / build
    pliki = katalog(folder / "poe_ninja_exports", nazwa_postaci(folder))
    dziennik = folder / "FEEDBACK.md"
    tekst = dziennik.read_text(encoding="utf-8") if dziennik.exists() else ""
    wpisy = re.split(r"^## +", tekst, flags=re.MULTILINE)[1:]
    print(build)
    if not pliki:
        print("  Brak eksportów")
    for data, kopie in pliki.items():
        czas = data.strftime("%Y-%m-%d %H:%M")
        powiazane = [w for w in wpisy if w.startswith(czas)]
        if any(f"](poe_ninja_exports/{p.name})" in w for w in powiazane for p in kopie):
            status = "OK" if len(powiazane) == 1 else "SPRAWDŹ DUPLIKAT"
        else:
            status = "SPRAWDŹ LINK" if powiazane else "BRAK WPISU"
        print(f"  {data.strftime(CZAS)}  {status}  {', '.join(p.name for p in kopie)}")


def aktywny(xml, sekcja, pole, zestaw):
    element = xml.find(sekcja)
    if element is not None:
        opcje = element.findall(zestaw)
        for opcja in opcje:
            if opcja.get("id") == element.get(pole, "1"):
                return opcja
        if zestaw == "Spec":
            indeks = int(element.get(pole, "1"))
            if 1 <= indeks <= len(opcje):
                return opcje[indeks - 1]
    raise ValueError(f"Brak aktywnego zestawu w sekcji {sekcja}")


def rozpakuj(plik):
    """Zachowaj oryginalne bajty XML również dla trybu --xml."""
    try:
        kod = b"".join(plik.read_bytes().strip().removeprefix(b"\xef\xbb\xbf").split())
        dane = base64.b64decode(kod + b"=" * (-len(kod) % 4), altchars=b"-_", validate=True)
        oryginal = zlib.decompress(dane)
        xml = ET.fromstring(oryginal)
        if xml.tag != "PathOfBuilding2" or xml.find("Build") is None:
            raise ValueError("Oczekiwano eksportu Path of Building 2")
        return oryginal, xml
    except (ValueError, zlib.error, ET.ParseError, LookupError) as blad:
        raise ValueError(f"{plik.name}: {blad}") from blad


def przedmiot(item, slot):
    linie = (item.text or "").strip().splitlines()
    koniec = 3 if linie and linie[0] in ("Rarity: RARE", "Rarity: UNIQUE") else 2
    if len(linie) < koniec:
        raise ValueError(f"Niepełny opis przedmiotu w {slot.get('name')}")
    return {
        "nazwa": " · ".join(linie[1:koniec]),
        "slot": slot.attrib,
        "opis": linie,
        "ModRange": [m.attrib for m in item.findall("ModRange")],
    }


def szczegoly(plik):
    """Aktywne zestawy. Wartości PoB zachowują zapis tekstowy z XML."""
    _, xml = rozpakuj(plik)
    postac = xml.find("Build")
    try:
        konfig = aktywny(xml, "Config", "activeConfigSet", "ConfigSet")
        skille = aktywny(xml, "Skills", "activeSkillSet", "SkillSet")
        ekwipunek = aktywny(xml, "Items", "activeItemSet", "ItemSet")
        drzewko = aktywny(xml, "Tree", "activeSpec", "Spec")
        pula = {p.get("id"): p for p in xml.findall("Items/Item")}
        sprzet = {}
        for slot in ekwipunek.findall("Slot"):
            ident = slot.get("itemId", "0")
            if ident == "0":
                continue
            if ident not in pula:
                raise ValueError(f"Brak opisu przedmiotu {ident} w {slot.get('name')}")
            sprzet[slot.attrib["name"]] = przedmiot(pula[ident], slot)
        wezly = {"Drzewko": drzewko.get("nodes", "")}
        for zestaw in drzewko:
            if zestaw.tag.startswith("WeaponSet"):
                wezly[zestaw.tag] = zestaw.get("nodes", "")
        for wybor in drzewko.findall("Overrides/AttributeOverride"):
            wezly.update(wybor.attrib)
        return {
            "plik": plik.name,
            "postac": postac.attrib,
            "statystyki": {s.get("stat"): s.get("value") for s in postac.findall("PlayerStat")},
            "konfiguracja": {
                "weaponSet": ekwipunek.get("weaponSet", xml.find("Items").get("weaponSet")),
                "Input": [x.attrib for x in konfig.findall("Input")],
                "Placeholder": [x.attrib for x in konfig.findall("Placeholder")],
                "Calcs": [x.attrib for x in xml.findall("Calcs/Input")],
            },
            "umiejetnosci": [
                {"grupa": s.attrib, "gemy": [g.attrib for g in s.findall("Gem")]}
                for s in skille.findall("Skill")
            ],
            "sprzet": sprzet,
            "drzewko": {
                "treeVersion": drzewko.get("treeVersion", "?"),
                "wezly": {k: [int(n) for n in v.split(",") if n] for k, v in wezly.items()},
                "warianty": [x.attrib for x in drzewko.findall("Overrides/VariantOverride")],
                "gniazda": [x.attrib for x in drzewko.findall("Sockets/*")],
            },
        }
    except (ValueError, KeyError) as blad:
        raise ValueError(f"{plik.name}: {blad}") from blad


def opis_gemu(gem, glowny):
    tekst = "" if glowny else gem["nameSpec"]
    if glowny or gem.get("level") != "1":
        tekst += " poz. " + gem.get("level", "?")
    if gem.get("quality", "0") != "0":
        tekst += " Q" + gem["quality"]
    if gem.get("enabled") == "false":
        tekst += " (wył.)"
    return tekst.strip()


def skrot(dane):
    stan = {k: dane["postac"].get(k, "?") for k in ("className", "ascendClassName", "level")}
    stan.update({k: dane["statystyki"].get(k, "?") for k in STATYSTYKI})
    konfig = dane["konfiguracja"]
    stan["resistancePenalty"] = next(
        (x.get("number", "?") for x in konfig["Input"] if x.get("name") == "resistancePenalty"), "?"
    )
    stan["weaponSet"] = konfig["weaponSet"] or "?"
    for grupa in dane["umiejetnosci"]:
        gemy = [g for g in grupa["gemy"] if g.get("nameSpec")]
        if not gemy:
            continue
        nazwa = "Gem · " + gemy[0]["nameSpec"]
        klucz = nazwa
        numer = 1
        while klucz in stan:
            numer += 1
            klucz = f"{nazwa} ({numer})"
        opis = " + ".join(opis_gemu(g, i == 0) for i, g in enumerate(gemy))
        stan[klucz] = opis + (" [grupa wył.]" if grupa["grupa"].get("enabled") == "false" else "")
    for slot, item in dane["sprzet"].items():
        dodatki = [l for l in item["opis"] if l.startswith(("Rune:", "Quality:"))]
        stan[slot] = " / ".join([item["nazwa"]] + dodatki)
        if item["slot"].get("active") == "false":
            stan[slot] += " (wył.)"
    drzewko = dane["drzewko"]
    stan["treeVersion"] = drzewko["treeVersion"]
    return stan, {k: set(v) for k, v in drzewko["wezly"].items()}


def odczytaj(plik):
    return skrot(szczegoly(plik))


def raport(pomiary):
    stan, wezly = pomiary[-1]
    poprzedni, stare = pomiary[0]
    for klucz in dict.fromkeys([*stan, *poprzedni]):
        teraz, przed = stan.get(klucz, "—"), poprzedni.get(klucz, "—")
        print(f"{klucz}: " + (f"{przed} → " if teraz != przed else "") + teraz)
    if poprzedni["treeVersion"] != stan["treeVersion"]:
        print("Zmieniona wersja drzewka. Porównaj nazwy węzłów osobno.")
        return
    print("ID PoB, w tym znaczniki startu i nagród. To nie jest liczba punktów.")
    for grupa in dict.fromkeys([*wezly, *stare]):
        teraz, przed = wezly.get(grupa, set()), stare.get(grupa, set())
        print(grupa, ", ".join(map(str, sorted(teraz))) or "—")
        for znak, roznica in [("+", teraz - przed), ("-", przed - teraz)]:
            if roznica:
                print(" ", znak, ", ".join(map(str, sorted(roznica))))


def zmiany_przedmiotow(przed, teraz):
    for slot, item in teraz.items():
        stary = przed.get(slot)
        if not stary or stary["nazwa"] != item["nazwa"]:
            continue
        if stary["opis"] != item["opis"] or stary["ModRange"] != item["ModRange"]:
            print(f"Zmiana mimo tej samej nazwy: {slot} · {item['nazwa']} (sprawdź --przedmiot)")


def main():
    buildy = sorted(p.name for p in BUILDS.iterdir() if p.is_dir() and not p.name.startswith("."))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", nargs="?", choices=buildy)
    parser.add_argument("--sesja", metavar="RRRRMMDDGGmm", help="wybierz sesję, domyślnie najnowsza")
    tryb = parser.add_mutually_exclusive_group()
    tryb.add_argument("--lista", action="store_true", help="wszystkie eksporty i pokrycie w FEEDBACK.md")
    tryb.add_argument("--json", nargs="?", const="calosc", choices=("calosc", *SEKCJE),
                      help="wybrany eksport jako JSON, opcjonalnie tylko jedna sekcja")
    tryb.add_argument("--xml", action="store_true", help="pełny XML wybranego eksportu")
    tryb.add_argument("--przedmiot", metavar="SLOT", help='opis i ModRange z obu pomiarów, np. "Weapon 1"')
    args = parser.parse_args()
    if args.lista:
        if args.sesja:
            parser.error("--lista obejmuje wszystkie sesje")
        bledy = []
        for build in ([args.build] if args.build else buildy):
            try:
                lista(build)
            except (OSError, ValueError) as blad:
                bledy.append(f"{build} — {blad}")
        if bledy:
            raise ValueError("\n".join(bledy))
        return
    if not args.build:
        parser.error("Podaj build lub użyj --lista")
    folder = BUILDS / args.build
    pliki = eksporty(folder / "poe_ninja_exports", nazwa_postaci(folder), args.sesja)
    if args.xml:
        sys.stdout.buffer.write(rozpakuj(pliki[-1])[0])
    elif args.json:
        dane = szczegoly(pliki[-1])
        if args.json != "calosc":
            dane = {"plik": dane["plik"], args.json: dane[args.json]}
        print(json.dumps(dane, ensure_ascii=False, indent=2))
    else:
        dane = [szczegoly(p) for p in pliki]
        if args.przedmiot is not None:
            slot = args.przedmiot
            if not any(slot in d["sprzet"] for d in dane):
                parser.error(f"Brak slotu {slot!r}. Dostępne sloty znajdziesz w --json sprzet.")
            for d in dane:
                print(d["plik"], slot)
                item = d["sprzet"].get(slot)
                if item is None:
                    print("Brak przedmiotu w eksporcie")
                else:
                    print(*item["opis"], sep="\n")
                    print("ModRange", {m["id"]: m["range"] for m in item["ModRange"]})
            return
        print(*(d["plik"] for d in dane), sep="\n")
        raport([skrot(d) for d in dane])
        if len(dane) == 2:
            zmiany_przedmiotow(dane[0]["sprzet"], dane[1]["sprzet"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as blad:
        sys.exit(f"Błąd odczytu: {blad}")

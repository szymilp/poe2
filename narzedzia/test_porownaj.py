"""Uruchom z katalogu projektu przez python3 -B -m unittest narzedzia.test_porownaj."""

import base64
import io
import json
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from narzedzia import porownaj as pob


class Indeksy(unittest.TestCase):
    def test_nawigacja_do_aktywnych_buildow(self):
        indeks = (pob.BUILDS.parent / "README.md").read_text(encoding="utf-8")
        for folder in pob.BUILDS.iterdir():
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            with self.subTest(build=folder.name):
                link = f"](builds/{folder.name}/README.md)"
                wiersze = [w for w in indeks.splitlines() if link in w]
                self.assertEqual(len(wiersze), 1, link)
                postac = pob.nazwa_postaci(folder)
                self.assertIn(postac, wiersze[0])
                opis = (folder / "README.md").read_text(encoding="utf-8")
                self.assertIn(f"{postac}_RRRRMMDDGGmm.txt", opis)
                plany = list(folder.glob("*.build"))
                self.assertEqual(len(plany), 1, plany)
                plan = plany[0]
                for nazwa in (plan.name, plan.with_suffix(".md").name, "FILOZOFIA.md", "FEEDBACK.md"):
                    self.assertTrue((folder / nazwa).is_file(), nazwa)
                    self.assertIn(f"]({nazwa})", opis)
                self.assertTrue((folder / "poe_ninja_exports").is_dir())
                self.assertIn("](poe_ninja_exports/)", opis)


class Eksporty(unittest.TestCase):
    def setUp(self):
        katalog = tempfile.TemporaryDirectory()
        self.addCleanup(katalog.cleanup)
        self.root = Path(katalog.name)
        self.build = "kusznik_burzy"
        self.folder = self.root / self.build / "poe_ninja_exports"
        self.folder.mkdir(parents=True)
        (self.folder.parent / "README.md").write_text("# Kusznik Burzy · WilhelmThePrecise\n", encoding="utf-8")
        self.dziennik = self.folder.parent / "FEEDBACK.md"
        self.a = self.folder / "WilhelmThePrecise_202612211000"
        self.b = self.folder / "WilhelmThePrecise_202612221000.txt"
        self.c = self.folder / "WilhelmThePrecise_202612222000"

    def uruchom(self, *args):
        self.wynik = io.StringIO()
        with patch.object(pob, "BUILDS", self.root), patch.object(pob.sys, "argv", ["test", *args]):
            with redirect_stdout(self.wynik):
                pob.main()
        return self.wynik.getvalue()

    def zapisz(self, plik, poziom, bonus=10):
        xml = f"""<PathOfBuilding2>
          <Build level="{poziom}"><PlayerStat stat="Life" value="700"/></Build>
          <Config activeConfigSet="1"><ConfigSet id="1"/></Config>
          <Skills activeSkillSet="2"><SkillSet id="1"/><SkillSet id="2">
            <Skill><Gem nameSpec="Wind Dancer" level="10"/><Gem nameSpec="Maim" level="1"/></Skill>
          </SkillSet></Skills>
          <Tree activeSpec="2"><Spec nodes="1"/><Spec treeVersion="1_0" nodes="3,5">
            <WeaponSet1 nodes="5"/><Overrides><AttributeOverride dexNodes="3"/></Overrides>
          </Spec></Tree>
          <Items activeItemSet="1"><Item id="2">Rarity: RARE
Example
Crossbow
+{bonus} to Accuracy Rating
<ModRange id="1" range="0.5"/></Item>
          <ItemSet id="1"><Slot name="Weapon 1" itemId="2"/></ItemSet></Items>
        </PathOfBuilding2>""".encode()
        kod = base64.urlsafe_b64encode(zlib.compress(xml)).rstrip(b"=")
        plik.write_bytes(b"\xef\xbb\xbf" + kod[:20] + b"\n" + kod[20:])
        return xml

    def test_nowy_build_od_pustego_folderu_do_pierwszego_wpisu(self):
        nowy = self.root / "nowy_build"
        folder = nowy / "poe_ninja_exports"
        folder.mkdir(parents=True)
        (nowy / "README.md").write_text("# Nowy build · Nowa_Postac\n\nOpis.\n", encoding="utf-8")
        self.assertIn("nowy_build\n  Brak eksportów", self.uruchom("--lista"))
        plik = folder / "Nowa_Postac_202612221234.txt"
        self.zapisz(plik, 12)
        self.assertIn("202612221234  BRAK WPISU", self.uruchom("--lista"))
        self.assertIn(plik.name, self.uruchom(nowy.name))
        (nowy / "FEEDBACK.md").write_text(
            f"## 2026-12-22 12:34 · pierwszy pomiar\n[Eksport](poe_ninja_exports/{plik.name})\n",
            encoding="utf-8")
        self.assertIn("202612221234  OK", self.uruchom("--lista"))

    def test_blad_indeksu_nie_pomija_pozostalych_buildow(self):
        nowy = self.root / "bledny_build"
        nowy.mkdir()
        (nowy / "README.md").write_text("# Brak nazwy postaci\n", encoding="utf-8")
        self.a.touch()
        with self.assertRaisesRegex(ValueError, "bledny_build/README.md"):
            self.uruchom("--lista")
        self.assertIn(self.a.name, self.wynik.getvalue())

    def test_historia_i_poprzednik(self):
        for plik, poziom in [(self.c, 45), (self.a, 36), (self.b, 41)]:
            self.zapisz(plik, poziom)
        self.assertIn("level: 41 → 45", self.uruchom(self.build))
        raport = self.uruchom(self.build, "--sesja", "202612221000")
        self.assertIn("level: 36 → 41", raport)
        self.assertNotIn(self.c.name, raport)
        self.assertNotIn("→", self.uruchom(self.build, "--sesja", "202612211000"))
        with self.assertRaises(ValueError):
            self.uruchom(self.build, "--sesja", "202612221001")

    def test_jeden_eksport_i_aktywne_zestawy(self):
        xml = self.zapisz(self.b, 41)
        self.c.write_bytes(b"!")
        dane = json.loads(self.uruchom(self.build, "--sesja", "202612221000", "--json"))
        self.assertEqual(pob.rozpakuj(self.b)[0], xml)
        self.assertEqual(dane["umiejetnosci"][0]["gemy"][1]["nameSpec"], "Maim")
        self.assertEqual(dane["drzewko"]["wezly"], {"Drzewko": [3, 5], "WeaponSet1": [5], "dexNodes": [3]})
        self.assertEqual(dane["sprzet"]["Weapon 1"]["ModRange"][0]["range"], "0.5")
        with self.assertRaisesRegex(ValueError, self.c.name):
            self.uruchom(self.build)

    def test_ta_sama_nazwa_inny_modyfikator(self):
        self.zapisz(self.a, 36)
        self.zapisz(self.b, 41, bonus=35)
        self.assertIn("Zmiana mimo tej samej nazwy: Weapon 1", self.uruchom(self.build))
        detale = self.uruchom(self.build, "--przedmiot", "Weapon 1")
        self.assertIn("+10 to Accuracy", detale)
        self.assertIn("+35 to Accuracy", detale)

    def test_wpis_a_odwolanie_do_starszego_zrzutu(self):
        self.a.touch()
        self.b.touch()
        self.dziennik.write_text(f"## 2026-12-22 10:00\n[teraz](poe_ninja_exports/{self.b.name}) "
                                 f"[przedtem](poe_ninja_exports/{self.a.name})\n")
        raport = self.uruchom(self.build, "--lista")
        self.assertIn("202612211000  BRAK WPISU", raport)
        self.assertIn("202612221000  OK", raport)

    def test_literowka_i_konflikt_dat(self):
        self.a.touch()
        (self.folder / "WilhemlThePrecise_202612222131").touch()
        ostrzezenia = io.StringIO()
        with redirect_stderr(ostrzezenia):
            self.uruchom(self.build, "--lista")
            self.assertIn("Wilheml", ostrzezenia.getvalue())
            self.a.with_suffix(".txt").touch()
            self.assertEqual(self.uruchom(self.build, "--lista").count("BRAK WPISU"), 1)
            self.a.with_suffix(".txt").write_bytes(b"inne dane")
            with self.assertRaisesRegex(ValueError, "samej minuty"):
                self.uruchom(self.build, "--lista")

# Path of Exile 2 · Buildy postaci

Wybierz build, żeby otworzyć jego indeks.

| Build | Postać w grze | Klasa |
| --- | --- | --- |
| [Kusznik Burzy](builds/kusznik_burzy/README.md) | WilhelmThePrecise | Mercenary → Witchhunter |
| [Rycerz Burzy](builds/rycerz_burzy/README.md) | Zbyszek_z_Bogdanca | Duelist → Knight |

## Od czego zacząć

- **Zaczynasz postać?** Poradnik prowadzi przez kolejne etapy. Plik `.build` zawiera ten sam plan do importu.
- **Wracasz po przerwie?** Otwórz najnowszy wpis w `FEEDBACK.md`. Znajdziesz tam wnioski i propozycje na następny wieczór.
- **Masz za sobą kolejną sesję?** Zapisz eksport z poe.ninja zgodnie z opisem w indeksie postaci i napisz, jak się grało. Wystarczy jedno zdanie.

> Zrób przegląd Kusznika po nowym eksporcie. Grupy padają szybko, ale po zmianie rękawic na bossie kończy mi się mana.

Wrażenia i zalecenia zostają przy konkretnym eksporcie. Jeśli zmiana ma wejść do buildu na stałe, aktualizujemy razem poradnik i plan do importu. Przy podejmowaniu decyzji wracamy do założeń z `FILOZOFIA.md`.

## Jak dodać build

Podaj nazwę postaci w grze, klasę i kilka zdań o tym, jak chcesz grać. Możesz dołączyć pierwszy eksport albo zacząć od samego pomysłu. Agent przygotuje katalog według [instrukcji dodawania buildu](AGENTS.md#jak-dodać-build).

## Samodzielne porównanie sesji

[Skrypt](narzedzia/porownaj.py) działa lokalnie i tylko odczytuje pliki. Wystarczy Python 3.9 lub nowszy. W głównym katalogu projektu możesz sprawdzić, które eksporty mają wpis w dzienniku, a następnie porównać dwie ostatnie sesje wybranej postaci.

```sh
python3 narzedzia/porownaj.py --lista
python3 narzedzia/porownaj.py kusznik_burzy
```

Zamiast `kusznik_burzy` wpisz nazwę katalogu z listy. Przy jednym eksporcie zobaczysz stan początkowy. Pozostałe opcje opisują `python3 narzedzia/porownaj.py --help` i [instrukcja odczytu eksportów](AGENTS.md#odczyt-eksportów).

# Praca nad buildami PoE 2

Na początku rozmowy uruchom z katalogu projektu `python3 narzedzia/porownaj.py --lista`. Jeśli brakuje wpisu, zastosuj procedurę poniżej. W [indeksie projektu](README.md) znajdź postać po nazwie buildu albo imieniu w grze. Pracuj w jej katalogu `builds/<build>/`. W sprawach bieżących korzystaj z aktywnych dokumentów. Do `archiwum/` sięgaj przy sprawdzaniu wcześniejszych wersji.

Pisz po polsku, zachowuj angielskie nazwy z gry. Sprawdź w indeksie postaci, jej filozofii i relacji gracza, jak chce grać i na jakiej platformie. Zacznij od posiadanych zasobów. Nie zakładaj budżetu, ligi ani dostępu do handlu.

## Pięć plików i folder eksportów

| Miejsce | Rola | Kiedy zmieniać |
| --- | --- | --- |
| `README.md` | Indeks dla gracza, nazwa postaci i sposób dodawania sesji | Gdy zmieniają się nazwy, linki lub sposób obsługi. Bez bieżących celów i statystyk. |
| `FILOZOFIA.md` | Fantazja postaci, preferowany styl gry i kryteria oceny zmian | Czytaj przed rekomendacją. Zmieniaj wyłącznie po wyraźnej zmianie preferencji gracza. |
| `<Nazwa>-vN.build` | Docelowa ścieżka w planerze gry | Przy trwałej zmianie planu wraz z poradnikiem. |
| `<Nazwa>-vN.md` | Samodzielny poradnik prowadzący przez tę samą ścieżkę | Razem z planem lub samodzielnie przy zmianie wyłącznie redakcyjnej. |
| `poe_ninja_exports/` | Oryginalne pomiary rzeczywistej konfiguracji | Dodawaj kolejne zrzuty bez nadpisywania. |
| `FEEDBACK.md` | Historia sesji, relacje gracza, analiza, zalecenia i decyzje | Dodawaj wpisy od najnowszego do najstarszego. Zachowuj historię. |

Po zwykłej sesji **jedynym aktualizowanym dokumentem jest FEEDBACK.md**. Stan odtwarzaj z właściwego eksportu i późniejszych potwierdzeń gracza. Nie zakładaj osobnych plików na stan, postępy, cele, recenzje ani zakupy. Nie generuj PDF. Menu dokumentów utrzymuj tylko w indeksie postaci.

## Jak dodać build

1. Ustal nazwę buildu, dokładną nazwę postaci w grze i preferencje gracza. Jeśli to dopiero pomysł, dopracuj założenia w rozmowie. Nie wymyślaj nazwy postaci ani wyników sesji.
2. Dla nowej postaci utwórz katalog `builds/<build>/` (małe litery bez polskich znaków, słowa rozdzielone podkreśleniem) i podkatalog `poe_ninja_exports/`. W `builds/` trzymaj wyłącznie aktywne buildy.
3. Zacznij `README.md` od wiersza `# Nazwa buildu · Nazwa_postaci`. Skrypt odczytuje z niego nazwę po znaku `·`. Dodaj klasę, krótki opis, linki do pozostałych czterech plików i folderu eksportów oraz wzór nazwy pliku `Nazwa_postaci_RRRRMMDDGGmm.txt`. W głównym indeksie dodaj wiersz z linkiem do tego README, postacią i klasą.
4. Zapisz założenia w `FILOZOFIA.md`. Przygotuj jedną parę o wspólnej nazwie bazowej, np. `Nazwa-Buildu-v1.build` i `Nazwa-Buildu-v1.md`. W `FEEDBACK.md` zacznij od samego tytułu. Pierwszy eksport obsłuż jak pierwszy pomiar.
5. Uruchom `python3 -B -m unittest narzedzia.test_porownaj`, aby sprawdzić m.in. oba indeksy i nazwy plików. Powtórz `python3 narzedzia/porownaj.py --lista`. Nowy katalog pojawi się automatycznie. Przed pierwszą sesją zobaczysz `Brak eksportów`.

## Jak wykryć brakujące wpisy

Powtórz kontrolę dla właściwej postaci przed przeglądem, przed zmianą planu i po informacji o dodaniu zrzutu. Użyj `python3 narzedzia/porownaj.py <build> --lista`. W tej samej turze wystarczy jedna kontrola, jeśli nic się nie zmieniło.

1. Skrypt rozpoznaje wpis po czasie w nagłówku i linku do pliku. Przy `BRAK WPISU` sprawdź, czy gracz nie opisał sesji pod innym nagłówkiem. Przy błędnej nazwie, linku lub duplikacie najpierw ustal właściwy plik. Link w późniejszym wpisie nie wystarcza.
2. Przy braku wpisu **najpierw zapytaj gracza o wrażenia**, zanim przedstawisz własną ocenę. Przykład — „Jak grało się Kusznikiem 22.12 o 21:31? Co działało dobrze, a co najbardziej przeszkadzało?”. Przy kilku brakach wymień postacie i daty w jednym pytaniu, od najnowszej sesji. Jeśli masz już relację, od razu przejdź do analizy.
3. Poczekaj na odpowiedź przed zapisem. Możesz w tym czasie sprawdzać dane i wykonywać niezależne zadania. Nie twórz pustego wpisu ani nie ponawiaj pytania w tej samej rozmowie. Jeśli gracz nie pamięta sesji lub chce pominąć wrażenia, zaznacz to i dodaj samą analizę.
4. Przeprowadź przegląd każdej brakującej sesji. Połącz relację i analizę w jednym wpisie. Przed zapisem sprawdź, czy wpis już powstał. Jeśli gracz zapisał same wrażenia, dopisz analizę. Wpis z analizą i odnotowanym brakiem wrażeń jest kompletny.

## Jak obsłużyć przegląd

1. Wybierz eksport wskazany przez gracza lub domyślnie najnowszy. Porównaj go z bezpośrednim poprzednikiem według 12 cyfr czasu w nazwie (Europe/Warsaw, z rozszerzeniem `.txt` lub bez). Pierwszy pomiar potraktuj jako punkt odniesienia.
2. Przeczytaj filozofię, relację i wcześniejsze otwarte próby. Sprawdź odpowiedni etap planu. Użyj lokalnego skryptu zgodnie z sekcją „Odczyt eksportów”. Sprawdź nazwy w wyniku. Nie wysyłaj eksportów do zewnętrznych usług. Błąd odczytu zgłoś jawnie.
3. Sprawdź poziom, kampanię, próby, pasywy, zestawy broni, gemy, rangi wsparć, Spirit, manę, Life, odporności, sprzęt i wymagania po wymianie. Uwzględnij karę kampanii i chwilowe premie. Podaj tylko istotne różnice.
4. Rozróżnij odczyt, potwierdzenie z gry, hipotezę i zalecenie. Nie zakładaj wykonania poprzedniej rekomendacji. Brak pola, np. broni giermka, nie oznacza zdjęcia przedmiotu. Komfort oceń na podstawie relacji. Dopytuj o szczegóły tylko wtedy, gdy zmieniają decyzję.
5. Zapisz wnioski w dzienniku i odpowiedz graczowi. Samo pytanie o mechanikę lub dyskusja nad wariantem nie wymagają wpisu.

## Wpis w FEEDBACK.md

- **Z eksportem.** Zacznij nagłówek od `## RRRR-MM-DD GG:mm` według czasu z nazwy pliku. Dodaj bezpośredni link względny do dokładnego pliku, wraz z rozszerzeniem, jeśli je ma. Spóźniony eksport wstaw według czasu pomiaru, aby u góry pozostały aktualne zalecenia.
- **Bez nowego eksportu.** Użyj nagłówka `## RRRR-MM-DD · temat · bez nowego eksportu` z datą obserwacji. Podlinkuj ostatni znany zrzut z jego datą albo zaznacz brak pomiaru. Oddziel późniejsze potwierdzenia gracza od danych z pliku.
- **Uzupełnienie.** Relację lub korektę do opisanej sesji dopisz z datą przy właściwym wpisie. Zachowaj pierwotne zalecenia. Jeśli później dostaniesz zrzut z tej samej sesji, uzupełnij jej wpis o czas, link i analizę. Unikaj duplikatów.

Przykład wpisu z eksportem. Dostosuj treść do dostępnych informacji.

```md
## RRRR-MM-DD GG:mm · poziom N · temat sesji

[Eksport](poe_ninja_exports/nazwa_pliku) · wersja i data planu

**Na następną sesję.** Od jednego do trzech priorytetów. Zacznij od najbardziej odczuwalnej poprawy.

**Co się zmieniło.** Najważniejsze różnice względem poprzedniego zrzutu.

**Wrażenia gracza.** Co działało, co przeszkadzało i jak wypadł poprzedni test.

**Zalecenia.** Najbliższa gałąź od znanego punktu, gemy lub kolejność wymiany sprzętu. Podaj pożądane cechy, możliwe straty, koszt i sposób sprawdzenia efektu.

**Plan.** Bez zmian / do sprawdzenia / wdrożono. Zapisz powód i zakres.
```

Zapisuj tylko znane fakty. Nie kopiuj całej konfiguracji do wpisu. Próba powinna dać się ocenić w jednej sesji, najlepiej przez jedną odwracalną zmianę. Przy nowej umiejętności powiedz, kiedy jej użyć, po czym poznać efekt i jak wrócić do ataku po uniku.

## Kiedy zmieniać plan

- **Bez zmian.** Awans, znaleziony przedmiot, przejściowy brak odporności lub realizacja istniejącego etapu trafiają do dziennika.
- **Do sprawdzenia.** Zapisz hipotezę, próbę i kryterium decyzji w dzienniku. Sam fakt użycia gema w eksporcie nie przesądza, że stanie się częścią poradnika.
- **Wdrożono.** Gdy przyjmujemy trwałą korektę zgodną z filozofią lub poprawiamy zweryfikowany błąd, zaktualizuj oba pliki w tej samej iteracji. Zachowaj nazwy aktywnej pary przy zwykłych korektach. Oznacz wspólną datę rewizji, odnotuj w dzienniku powód, zmianę i ewentualny koszt przejścia. Nie twórz kolejnych kopii przy każdym przeglądzie. Nie zmieniaj historycznych zaleceń pod nowy plan.

W dzienniku podaj wersję i datę planu z czasu sesji, jeśli je znasz. Jeśli wskazujesz konkretną rewizję linkiem, użyj zachowanej kopii w `archiwum/<build>/`. Przy zastąpieniu całej wersji przenieś poprzednią parę do archiwum, zaktualizuj oba linki w indeksie postaci i sprawdź odnośniki historyczne.

## Jak utrzymać zgodność poradnika i planera

Poradnik ma być zrozumiały bez czytania historii. Prowadź od startu przez kolejne progi poziomu, Spirit, prób i gniazd. Opisz styl walki na grupach i bossach, pasywy, ascendancję, umiejętności, kolejność i rangi wsparć, wymagania atrybutów oraz najważniejsze cechy sprzętu w każdym slocie. Wyjaśnij, kiedy zmienić ustawienie i jaki jest tani wariant. Oddziel podstawę od opcji.

**Zakres poradnika.** Każda sekcja ma pomagać graczowi zrozumieć mechanikę, podjąć decyzję o rozwoju postaci lub skuteczniej walczyć. Opisuj np. wejście w Ready Stance, moment zmiany amunicji po Shock i powrót do ataku po uniku. Pomiń instrukcje importu i eksportu, logowania, obsługi narzędzi i plików, techniczne notatki o formacie, testach i historii edycji. O obsłudze narzędzi opowiadaj w rozmowie na życzenie gracza. W indeksie wystarczy link do pliku do importu.

W planerze utrzymuj tę samą kolejność i zalecenia w pasywach, grupach gemów i podpowiedziach `inventory_slots`. Używaj zweryfikowanych identyfikatorów. Sprawdź JSON, połączenia i kolejność pasywów, przypisania wsparć, zgodność sprzętu i linki. Ograniczenia techniczne istotne dla gracza zgłoś w odpowiedzi. Nie deklaruj udanego importu do gry bez potwierdzenia. Przy zmianie wyłącznie redakcyjnej poradnika pozostaw plik `.build` i dziennik sesji bez zmian.

## Odczyt eksportów

Używaj `python3 narzedzia/porownaj.py <build>` z katalogu projektu. W miejsce `<build>` wstaw nazwę katalogu z `--lista`, np. `kusznik_burzy`. Skrypt zawiera wspólny dekoder PoB 2. Nie pisz osobnego dekodera w trakcie analizy. Pracuj na wyniku w pamięci, bez zapisywania kopii JSON lub XML w katalogach postaci.

| Potrzeba | Argumenty po nazwie buildu |
| --- | --- |
| Przegląd najnowszej sesji i poprzednika | Bez dodatkowych argumentów |
| Przegląd starszej sesji i jej bezpośredniego poprzednika | `--sesja 202612220831` (czas z nazwy, także w trybach poniżej) |
| Wybrany pomiar jako JSON | `--json` albo tylko jedna sekcja, np. `--json umiejetnosci`. Dostępne też `postac`, `statystyki`, `konfiguracja`, `sprzet`, `drzewko` |
| Pełny opis przedmiotu w porównywanych sesjach | `--przedmiot "Weapon 1"` lub inna nazwa slotu z raportu |
| Oryginalny XML jednego pomiaru, gdy JSON nie zawiera potrzebnego pola | `--xml` |

Przy pierwszym zrzucie raport obejmuje tylko ten pomiar. JSON zachowuje tekstowe wartości statystyk i atrybutów z PoB. Do obliczeń konwertuj tylko potrzebne pola. W razie błędu nie podstawiaj innego eksportu. Opcje opisuje `python3 narzedzia/porownaj.py --help`. Po zmianie skryptu uruchom `python3 -B -m unittest narzedzia.test_porownaj`.

Porównuj modyfikatory również przy tej samej nazwie przedmiotu. Gdy raport sygnalizuje zmianę, sprawdź `--przedmiot`, w tym `ModRange`. Identyczna nazwa nie gwarantuje identycznego egzemplarza. DPS porównuj tylko dla tej samej umiejętności, celu i warunków. Sprawdź główną grupę, aktywność gemów i sekcję `konfiguracja`. Odróżniaj ustawienia `Input` od domyślnych wartości `Placeholder`.

W `--json drzewko` sprawdź wersję, numery węzłów, wybory atrybutów, zestawy broni, warianty i gniazda. Dopasuj ID węzła do `skill` w danych PoB zgodnych z `treeVersion` i powiąż `stringId` z `passives[].id` w planie. Oddziel start i nagrody od wydanych punktów. Gdy brakuje danych dla właściwej wersji, oznacz mapowanie jako niezweryfikowane.

## Źródła i zakres zaufania

| Pytanie | Gdzie sprawdzać |
| --- | --- |
| Co ma postać i jak się nią gra? | Lokalne eksporty, FEEDBACK.md, opis gracza i panel gry. Oznacz datę i warunki pomiaru. |
| Co zmienił patch? | [GGG · forum aktualizacji PoE 2](https://www.pathofexile.com/forum/view-forum/2212) i opisy w aktualnym kliencie. Sprawdź, czy wpis dotyczy PoE 2 i właściwej wersji. |
| Jak działa gem, przedmiot lub pasyw? | [PoE2DB](https://poe2db.tw/us/) i [PoE2 Wiki](https://www.poe2wiki.net/). Sprawdź rangę, tagi i wersję. Przy rozbieżności wróć do GGG i testu w grze. |
| Jak odczytać drzewko i policzyć wariant? | [Path of Building Community dla PoE 2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2). Dobierz dane do `treeVersion`, np. [drzewko 1.0](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/dev/src/TreeData/1_0/tree.lua). Podaj założenia symulacji. |
| Jak przygotować plik do importu? | [GGG · Build Planner](https://www.pathofexile.com/developer/docs/game). Rozróżniaj JSON planera i kod eksportu PoB. |
| Co grają inni i ile kosztuje ulepszenie? | [poe.ninja · PoE 2](https://poe.ninja/poe2/builds) do porównań z podobnym poziomem i ligą, [handel GGG](https://www.pathofexile.com/trade2) do ofert. Przy cenie zapisz datę, ligę, walutę i kryteria. Popularność nie przesądza o przydatności. |

Przy nowej poradzie zależnej od mechaniki zapisz link do konkretnego źródła, datę sprawdzenia i wersję, jeśli ją ustalono. Oznacz hipotezy. Nie przenoś automatycznie reguł z PoE 1, wcześniejszego patcha ani drogiego buildu endgame.

[English](README.md) | Polski

# electrical-installation-toolkit

![Maszyna na przedłużaczu 50 m ma zwarcie do metalowej obudowy. Płynie 71,5 A, a wyłącznik nadprądowy nie wyłącza przez 17 sekund. Z wyłącznikiem różnicowoprądowym prąd znika po 22 ms. Obok zdjęcia mierników z naszego laboratorium](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/electrical-installation-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/electrical-installation-toolkit/actions/workflows/ci.yml)
[![Licencja: MIT](https://img.shields.io/badge/license-MIT-000080)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.11%2B-008080)

**To narzędzie do nauki. Nie zastępuje uprawnionego projektanta, obowiązujących norm ani pomiaru. Prąd może zabić.**

W styczniu 2025 zaprojektowałem na zaliczenie instalację elektryczną domu. W projekcie napisałem, że przy zwarciu do obudowy w ostatnim gniazdku popłynie 321 A, więc wyłącznik zadziała od razu. W grudniu 2026 wróciłem do tych obliczeń. Współczynnik 2 za drogę powrotną zapisałem we wzorze, ale przez niego nie pomnożyłem, więc z tych samych liczb wychodzi 170 A, a przy ciepłych przewodach 143 A.

Wyłącznik potrzebuje 80 A, więc w obliczeniach ten obwód nadal spełnia warunek. Czy prawdziwy dom jest bezpieczny, pokaże dopiero pomiar. Wystarczy podłączyć do tego gniazdka przedłużacz 50 m i zostaje 71,5 A. Najwolniejszy wyłącznik, na jaki pozwala norma, wyłącza wtedy dopiero po około **17 s**. Wyłącznik różnicowoprądowy, zmierzony na zajęciach, potrzebuje **22 ms**.

## Zwarcie w ogrodzie

![Cztery przypadki po kolei: ostatnie gniazdko, przedłużacz z samym wyłącznikiem nadprądowym, ten sam przedłużacz z wyłącznikiem różnicowoprądowym, przedłużacz z przerwanym przewodem ochronnym. Pod nimi prąd jak na oscyloskopie i prąd płynący przez człowieka w czasie](docs/assets/fault.webp)

Przewód w środku maszyny dotyka metalowej obudowy. Ktoś trzyma lewą rękę na obudowie i stoi na metalowej kratce, która jest połączona z szyną ochronną w rozdzielnicy.

| | Wyłączenie | Prąd zwarcia | Na obudowie | Przez człowieka |
|---|---|---|---|---|
| 1. Ostatnie gniazdko, sam wyłącznik nadprądowy | wyłącznik nadprądowy po 10 ms | 143 A | 62 V | 62 mA |
| 2. Przedłużacz, sam wyłącznik nadprądowy | wyłącznik nadprądowy, nawet po 17 s. Wolno najwyżej 0,4 s | 71,5 A | 83 V | 83 mA |
| 3. Przedłużacz i wyłącznik różnicowoprądowy | wyłącznik różnicowoprądowy po 22 ms | 71,5 A | 83 V | 83 mA |
| 4. Przedłużacz z przerwanym przewodem ochronnym i wyłącznik różnicowoprądowy | wyłącznik różnicowoprądowy po 22 ms. Sam nadprądowy nie wyłączy nigdy | 0,2 A | 206 V | 206 mA |

W domu z 2025 roku wszystkie obwody mają wyłączniki różnicowoprądowe. W przypadkach 1 i 2 celowo ich nie ma, żeby było widać, co robi sam wyłącznik nadprądowy.

Im dłuższy przewód, tym mniejszy prąd zwarcia i tym wyższe napięcie na obudowie, bo większa część pętli leży między obudową a szyną ochronną. Obie zmiany działają na niekorzyść.

![Charakterystyka wyłącznika B16: pas między najszybszym a najwolniejszym dozwolonym wyłącznikiem. Przy 143 A każdy wyłącza od razu, a 71,5 A leży wewnątrz pasa](docs/assets/trip_curve.png)

Wyłącznik B16 może zadziałać od razu już przy 48 A, a musi od 80 A. Przy 71,5 A jeden sprawny wyłącznik wyłączy po kilku milisekundach, a inny poczeka, aż nagrzeje się jego bimetal. Projekt musi liczyć się z tym wolniejszym. Za tym gniazdkiem granicą jest przedłużacz 39 m o przekroju 1,5 mm² albo 65 m o przekroju 2,5 mm². To wynik obliczeń dla tego jednego gniazdka, a nie reguła dla innych domów.

Przy wolnym wyłączniku może się też przegrzać przewód przedłużacza: 71,5 A przez 17 s to około 87 000 A²s, a wzór na nagrzewanie przy zwarciu dopuszcza dla miedzi 1,5 mm² w PVC około 30 000. Powyżej 5 s jest to tylko przybliżenie, bo wzór pomija ciepło, które przewód oddaje.

Wszystko to dotyczy złych warunków, czyli przewodów nagrzanych do 70 stopni i napięcia obniżonego do 0,9. Przy zimnych przewodach i pełnych 230 V z tym samym przedłużaczem płynie 95 A i wyłącznik działa od razu, więc próba w chłodny poranek niczego by nie pokazała.

## Dom

![Jedenaście obwodów: prąd zwarcia na końcu każdego z nich i prąd, którego potrzebuje wyłącznik, oraz spadek napięcia w projekcie i teraz](docs/assets/circuits.png)

Wszystkie 11 obwodów spełnia warunki. Najmniejszy zapas mają gniazda ogólnego użytku: spadek napięcia wynosi 3,53 % przy dozwolonych 4 %, a w projekcie podałem 1,86 %. Przy 2300 W przewód może mieć 57 m, a ma 50 m.

Cały dom jest zapisany w jednym pliku, [design/house_2025.yaml](design/house_2025.yaml). Tabela wszystkich obwodów i lista 11 różnic względem projektu są w pliku [docs/house_2025.md](docs/house_2025.md) (po angielsku).

## Sześć wyłączników różnicowoprądowych

![Nasz odręczny protokół: sześć wyłączników, prądy i czasy zadziałania](docs/assets/rcd_sheet.webp)

W marcu 2025 we czterech mierzyliśmy, przy jakim prądzie i jak szybko działa sześć wyłączników. Według sprawozdania wszystkie mieszczą się w granicach, ale liczby w trzech miejscach mówią co innego:

![Zmierzone czasy sześciu wyłączników na tle dozwolonych przedziałów, wyłącznik 3 jest za wolny przy pięciokrotnym prądzie](docs/assets/rcd.png)

- **Wyłącznik 3 jest za wolny.** Przy pięciokrotnym prądzie różnicowym potrzebuje 52 ms, a z tego, co wiem, granicą jest 40 ms. Wszystkie czasy porównaliśmy wtedy z 300 ms, a to granica dla prądu jednokrotnego.
- **Wyłącznik 4 zadziałał za wcześnie**, i to dwa razy: przy 47 i 48,9 mA, a wolno od 50 do 100. Na stronie 7 sprawozdania jest napisane, że żaden tak nie zrobił, a na stronie 15, że ten wyłącznik może być uszkodzony.
- **Wyłącznik 5 to inne urządzenie.** W sprawozdaniu jest selektywny, na 30 mA, tymczasem zadziałał przy 224 mA. W protokole ma 300 mA i typ AC, więc pomiar się zgadza.

Jedna z kolumn sprawozdania to "rezystancja w omach" z wartościami 30, 60 i 150. Są to miliampery, czyli 1, 2 i 5 razy 30 mA. Większy rezystor dałby przecież mniejszy prąd.

## Wyświetlacz pokazuje 0,99

![Jedenaście zdjęć zielonej tablicy laboratoryjnej jako film: regulator przełącza kondensatory, mierniki pokazują prąd i współczynnik mocy](docs/assets/lab.webp)

W październiku 2024 mierzyliśmy we trzech kompensację mocy biernej. Film składa się z 11 zdjęć z naszego sprawozdania: obciążenie się zmienia, a regulator załącza i wyłącza kondensatory. W wierszu 10 sprawozdanie powtarza liczby z wiersza 11, a właściwe widać do dziś na zdjęciu.

Wcześniej przy stałym obciążeniu dokładaliśmy kondensatory po kolei. Na wyświetlaczu regulatora współczynnik mocy wzrósł z 0,23 do 0,99 i w sprawozdaniu napisaliśmy, że kompensacja działa dobrze.

![Współczynnik mocy z wyświetlacza oraz z watomierza i amperomierza, prąd z sieci zmierzony i oczekiwany](docs/assets/power_factor.png)

Amperomierz temu przeczy. Przy 0,99 to obciążenie o mocy 600 W potrzebuje 0,88 A, a miernik pokazał 2,48 A. Moc podzielona przez napięcie i prąd daje 0,35.

Nie wiem, skąd bierze się reszta prądu. Najpierw trzeba by sprawdzić harmoniczne, bo wyświetlacz i watomierze prawie ich nie widzą. Prąd kondensatorów zgadza się jednak ze wzorem z dokładnością do 2 %, a to zostawia na nie mało miejsca. Regulator potrafi pokazać harmoniczne, ale ich nie zapisaliśmy.

Przy wszystkich sześciu kondensatorach wskazówka drugiego watomierza wychyliła się poniżej zera, a prąd z sieci znowu był większy, 2,51 A po 2,43 A, czyli kondensatorów było za dużo. Dla współczynnika mocy 0,95 ze wzoru wychodzi 47 µF. Na tablicy 46,5 µF dało 0,86, a 52,5 µF dało 0,99.

![Tablica: cztery mierniki cyfrowe, regulator z wyświetlaczem, dwa watomierze wskazówkowe i dużo przewodów](docs/assets/board.webp)

## Jak liczony jest prąd zwarcia

```mermaid
flowchart LR
    Y[house_2025.yaml] --> L[pętla zwarcia]
    L --> B[wyłącznik nadprądowy: jak szybko]
    L --> V[napięcie na obudowie]
    M[czasy zmierzone na zajęciach] --> D[wyłącznik różnicowoprądowy]
    B --> P[prąd i czas dla człowieka]
    V --> P
    D --> P
    P --> C[krzywa c1]
```

Prąd płynie z transformatora przewodem fazowym do miejsca zwarcia i wraca przewodem ochronnym. Każdy przewód liczy się więc dwa razy, przy temperaturze 70 stopni:

```text
transformator 100 kVA i sieć                  0,033 om     oraz 0,065 om reaktancji
linia napowietrzna, 350 m, aluminium 70 mm2   2 x 0,182
przyłącze, 30 m, aluminium 25 mm2             2 x 0,044
WLZ, 20 m, miedź 10 mm2                       2 x 0,044
obwód 8, 50 m, miedź 2,5 mm2                  2 x 0,435
                                              ---------
pętla ze wszystkimi reaktancjami              1,447 om

0,9 x 230 V / 1,447 om = 143 A,  na obudowie 143 A x 0,435 om = 62 V
```

Przebieg prądu w czasie to dokładne rozwiązanie dla jednej rezystancji i jednej indukcyjności. Prawie cała ta pętla to rezystancja, dlatego pierwsza fala nie jest wyższa od następnych. Dla człowieka program przyjmuje 1000 omów i porównuje prąd oraz czas z krzywą c1 z normy IEC 60479-1, poniżej której migotanie komór serca jest mało prawdopodobne.

### Liczby z norm

Są wpisane z pamięci albo z katalogów, które były w moim projekcie. **Zanim ktokolwiek ich użyje, trzeba wszystkie porównać z obowiązującą normą.**

| Liczba | Tutaj | Gdzie sprawdzić |
|---|---|---|
| B16 wyłącza od razu | od 48 A może, od 80 A musi | PN-EN 60898-1 |
| Wolna część wyłącznika | od 1 do 60 s przy 2,55 prądu znamionowego, ponad godzina przy 1,13 | PN-EN 60898-1 |
| Wyłącznik różnicowoprądowy | 300, 150, 40 ms przy 1, 2, 5 razy, typ S 130-500, 60-200, 50-150 ms | PN-EN 61008-1 |
| Czas wyłączenia obwodu gniazd | 0,4 s | PN-HD 60364-4-41 |
| Obciążalność przewodów 1,5 i 2,5 mm² | 19,5 i 27 A, razy 0,75 za sposób ułożenia, jak w projekcie | PN-HD 60364-5-52 |
| Nagrzewanie przy zwarciu, miedź i aluminium w PVC | 115 i 76 A s½/mm², dla czasów do 5 s | PN-HD 60364-4-43 |
| Krzywa c1, lewa ręka do stóp | 500 mA przy 10 ms, 50 mA przy 1 s, 40 mA od 3 s | IEC 60479-1 |

## Co poszło nie tak i co zmieniłem

| Gdzie | Błąd | Teraz |
|---|---|---|
| Prąd zwarcia, 2025 | We wzorze jest "2(...)", ale suma powstała bez tej dwójki, a do reaktancji trafiła rezystancja jednego z kabli: 321 A | 170 A z tych samych liczb, 143 A przy ciepłych przewodach |
| Warunek, 2025 | "321 A < 680 A", więc w porządku | Prąd musi być większy niż 80 A |
| Spadek napięcia, 2025 | Policzony jeden przewód, a prąd potrzebuje dwóch | 3,53 % zamiast 1,86 % |
| Prąd udarowy, 2025 | R/X wynosi 1,458, w projekcie jest 0,1458: 2,55 kA | 1,60 kA |
| Zestawienie materiałów, 2025 | 7 wyłączników B16 na 8 obwodów, 110 m przewodu zamiast 162 m | Policzone z obwodów |
| Pierwszy film w tym repozytorium | Prąd płynął z ręki do ręki. Krzywa c1 dotyczy drogi od lewej ręki do stóp, a droga z ręki do ręki liczy się tylko w 0,4 | Człowiek stoi na kratce |
| Pierwsza tabela wyłączników | Dwa czasy i jeden prąd pochodziły ze sprawozdania | Są przepisane z protokołu |

## Uruchomienie

```bash
git clone https://github.com/hapole0n/electrical-installation-toolkit
cd electrical-installation-toolkit
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[pictures,dev]"
installkit check
installkit fault --length 50 --reel 50
installkit fault --length 50 --reel 50 --rcd
installkit compensation
installkit rcd
pytest
```

Polecenie `fault` zna też opcje `--cut-pe` (przerwany przewód ochronny), `--cold`, `--breaker C16` i `--reel-section 2.5`. Żeby policzyć inny dom, wystarczy skopiować plik z `design/` i uruchomić `installkit --house my.yaml check`. W systemie Windows środowisko włącza się poleceniem `.venv\Scripts\activate`.

`installkit results` zapisuje wszystkie liczby z tej strony w [results.json](results.json), `installkit report` tworzy stronę o domu, a `python tools/pictures.py fault` rysuje film od nowa. Filmy w pełnej jakości są w [wydaniu](https://github.com/hapole0n/electrical-installation-toolkit/releases/latest).

| Folder | Zawartość |
|---|---|
| `design/`, `data/` | dom i tabele zmierzone na obu zajęciach |
| `src/installkit/` | przewody, pętla zwarcia, wyłącznik, zwarcie w czasie, wyłączniki różnicowoprądowe, kompensacja, polecenia |
| `tests/` | 50 testów, przy każdym wzorze rozpisane obliczenie |
| `tools/` | filmy i wykresy |
| `docs/photos/` | zdjęcia ze sprawozdań |
| `coursework/` | trzy obrazki ze sprawozdania z października 2024, bez zmian |

## Ograniczenia

- Nic z tego nie było mierzone w prawdziwym domu. Prawdziwą pętlę zwarcia mierzy się przyrządem, zanim ktoś zacznie używać instalacji.
- Ciało ma tu 1000 omów. W rzeczywistości zależy to od napięcia, skóry, wody i butów, a rezystancja może być mniejsza.
- Zwinięty przedłużacz nagrzewa się pod obciążeniem mocniej niż przewód rozłożony na ziemi. Powyżej 70 stopni jego przewody mają większą rezystancję niż w tych obliczeniach, więc prąd zwarcia jest mniejszy.
- Wolna część wyłącznika to jeden bimetal z jedną stałą czasową, dopasowany do jednego punktu normy. Charakterystyka producenta jest dokładniejsza.
- 22 ms to średnia z trzech pomiarów jednego wyłącznika przy pięciokrotnym prądzie różnicowym.
- Transformator ma w obliczeniach tę samą impedancję dla każdego rodzaju zwarcia. Łuk w miejscu zwarcia zmniejszyłby prąd.
- Bezpiecznik linii napowietrznej nie jest sprawdzony dla zwarcia na samej linii.

## O projekcie

Prace z moich studiów inżynierskich na Politechnice Lubelskiej: projekt domu z przedmiotu Bezpieczeństwo Urządzeń Elektrycznych (styczeń 2025, mój własny), kompensacja mocy biernej z Projektowania urządzeń elektrycznych (październik 2024, z Illią Lipshą i Krzysztofem Liskiem), wyłączniki różnicowoprądowe z Instalacji i Oświetlenia Elektrycznego (marzec 2025, z Illią Lipshą, Krzysztofem Liskiem i Darem Ulasikiem). Symulacja, testy i filmy powstały w grudniu 2026.

Samych sprawozdań tu nie ma, bo jest w nich mój numer albumu i materiały uczelni. Tabele są z nich przepisane. Ze zdjęć usunięte są osoby w tle i numery aparatury. Trzy pliki w `coursework/` trafiły do gita w grudniu 2026, a ich commity mają datę sprawozdania. Wszystko inne nosi datę dnia, w którym powstało.

Kod, zdjęcia i rysunki: [MIT](LICENSE). Czcionki w `tools/style/fonts`: SIL Open Font License. Kontakt: mail@kropyva.com

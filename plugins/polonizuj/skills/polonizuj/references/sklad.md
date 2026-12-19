# Skład tekstu łamanego (PDF, ODT, druk)

Rozwinięcie reguły 15. Plik czytać, gdy wynikiem pracy jest PDF, ODT, DOCX, wydruk albo
plansza, czyli tekst łamany na wiersze i strony. Reguły dotyczą spacji, znaków i ustawień
składu; słowa zostają bez zmian.

Przy rozbieżności źródeł przyjęto wariant podany jako **domyślny**; drugi wariant wolno
wybrać ustawieniem projektu albo na prośbę użytkownika.

## 1. Sierotki (zawieszki)

Na końcu wiersza nie może zostać:

- jednoliterowy spójnik ani przyimek: `a, i, o, u, w, z` (także wielką literą);
- ciąg takich wyrazów: „i␣w␣związku”, „w␣I␣połowie”, „o␣8␣h”;
- skrót albo tytuł przed liczbą lub nazwiskiem: `np.`, `tzw.`, `tj.`, `ok.`, `nr`, `s.`,
  `§`, `art.`, `ust.`, `pkt`, `ul.`, `dr`, `prof.`, `mgr`, `inż.`;
- inicjał przed nazwiskiem: „J.␣Kowalski”.

**Domyślnie** wiązane są także dwuliterowe i krótkie przyimki oraz spójniki (`do, na, od,
po, ze, we, za, że, przy, pod, nad, bez, dla`) — praktyka wydawnicza, nie norma.

Spacja nierozdzielająca: U+00A0 w tekście, Markdown, HTML, Typst i ODT; `~` w LaTeX-u.

Źródła: [Wikipedia: Sierotka](https://pl.wikipedia.org/wiki/Sierotka_(typografia))
(za wycofaną PN-P-55366:1983), [ZPE](https://zpe.gov.pl/a/przeczytaj/DG2whzY8q),
[biblioteki.org](https://biblioteki.org/app/uploads/2023/01/07_wiszace_literki_bekarty_wdowy.pdf).

## 2. Połączenia nierozdzielne

| Połączenie | Zapis |
| --- | --- |
| liczba + jednostka | `230␣V`, `20␣°C`, `5␣kg` (spacja zawsze, przedrostek łącznie: `kJ`) |
| procent | **domyślnie** `50␣%` (SI, GUM); `50%` dopuszczalne w tekście ogólnym (praktyka PWN) |
| grupy tysięcy | **domyślnie** od 5 cyfr: `1000`, `10␣000` (ISWS, ZPE); w tabeli obok większych liczb także `1␣000`; GUM grupuje zawsze |
| data | `12␣XII␣2026␣r.`, `12␣grudnia␣2026␣r.` |
| numeracja i przywołania | `nr␣5`, `§␣3`, `art.␣12␣ust.␣2`, `s.␣45` |
| znak relacji + wartość | `≈␣5␣kJ`, `=␣3,6␣MJ` |
| symbol w objaśnieniu | `N␣– nacisk` |

Duże wartości — z przedrostkiem jednostki (`2,26␣MJ/kg`, nie `2␣260␣000␣J/kg`). Liczba nie
łamie się w środku.

Źródła: [GUM — zapis jednostek SI](https://www2.gum.gov.pl/download/1/7064/8ZasadyzapisuwielkosciwyrazonychwjednostkachSI.pdf),
[ISWS](https://isws.ms.gov.pl/pl/page-9636c200/download,3888,5.html),
[ZPE — liczby wielocyfrowe](https://zpe.gov.pl/a/zapisywanie-i-odczytywanie-liczb-wielocyfrowych/D1C3KtBki).

## 3. Wiersze na granicy strony

- **Bękart** — ostatni wiersz akapitu na początku łamu. Niedopuszczalny.
- **Szewc** — pierwszy wiersz akapitu na dole łamu (ang. *orphan*). Niedopuszczalny.
- **Wdowa** — bardzo krótki ostatni wiersz akapitu (jeden wyraz albo końcówka przeniesionego
  wyrazu). Należy jej unikać; część autorów nazywa tak bękarta.
- Akapit zostawia na każdej stronie co najmniej **2 wiersze**.
- Tytuł nie zostaje na dole łamu: wiązany z akapitem po nim („trzymaj z następnym”).
- Tabela, wzór z opisem i podpis rysunku nie łamią się między stronami, o ile się mieszczą.

Źródła: [Wikipedia: Bękart](https://pl.wikipedia.org/wiki/B%C4%99kart_(typografia)),
[biblioteki.org](https://biblioteki.org/app/uploads/2023/01/07_wiszace_literki_bekarty_wdowy.pdf).

## 4. Dzielenie wyrazów

Według [Zasad pisowni RJP 2024, rozdz. 5](https://rjp.pan.pl/app/uploads/2026/02/2_zalacznik-do-komunikatu-Zasady-pisowni-07-10-2024.pdf):

- nie dzieli się wyrazów jednosylabowych, skrótowców (`PKW`) ani dwuznaków (`sz, rz, cz, ch,
  dz, dż, dź`), chyba że oznaczają dwie głoski (`pod-zbiór`);
- nie oddziela się „i” zmiękczającego (`cia-ło`) ani „u” niezgłoskotwórczego (`au-torski`);
- złożenia dzieli się na granicy członów (`Biały-stok`), przedrostki się wydziela
  (`pod-ręcznik`).

Typografia zaostrza ortografię (**domyślnie**):

- co najmniej 2 litery przed podziałem i 2 po nim (RJP dopuszcza `i-mię`, skład — nie);
- najwyżej 2 dzielenia w kolejnych wierszach;
- bez dzielenia liczb, krótkich nazw własnych, adresów i kodu;
- łącznik w wyrazie złożonym powtarzany na początku nowego wiersza: `biało-` / `-czerwony`
  ([babel-polish](https://ctan.org/pkg/babel-polish), [Typst #3235](https://github.com/typst/typst/issues/3235)).

## 5. Znaki

- Dywiz `-` w złożeniach; półpauza `–` bez spacji w zakresach (`1989–1992`, `9:00–17:00`),
  ze spacjami jako myślnik; pauza `—` w dialogu.
- Cudzysłów „…”, wewnętrzny «…».
- Wielokropek jako jeden znak `…`; minus `−` (U+2212), nie dywiz.
- Nawias i cudzysłów przylegają do treści; ukośnik w parach bez spacji (`i/lub`).
- Odstępy równe, bez szerszego po kropce.

Źródło: [SGH — normy wydawnicze](https://www.sgh.waw.pl/sites/sgh.waw.pl/files/2021-08/procedury-wydawnicze-zasady-wspolpracy-oficyna-wydawnicza-sgh-normy-jezykowe.pdf).

## 6. Wdrożenie

Twarde spacje (pkt 1–2) wstawia skrypt `scripts/sklad.py`; ustawienia stron i dzielenia
(pkt 3–4) — narzędzie składu.

```bash
python3 scripts/sklad.py tekst.md            # U+00A0 w Markdown/HTML/Typst/TXT
python3 scripts/sklad.py tekst.tex           # ~ w LaTeX-u
python3 scripts/sklad.py dokument.odt        # treść + style akapitów ODT
python3 scripts/sklad.py --sprawdz plik      # tylko liczba miejsc do poprawy
python3 scripts/sklad.py --sprawdz-pdf dokument.pdf   # kontrola łamania w gotowym PDF
```

Skrypt pomija bloki kodu, znaczniki i wzory `$…$`. Separatorów tysięcy w liczbach 4-cyfrowych
nie dodaje; spacje między grupami zamienia na nierozdzielające.

**LaTeX/XeLaTeX**

```latex
\usepackage[polish]{babel}   % wzorce hyph-pl, \frenchspacing, "= dla biało"=czerwony
\widowpenalty=10000 \clubpenalty=10000
\lefthyphenmin=2 \righthyphenmin=2
```

**Typst**

```typst
#set text(lang: "pl", hyphenate: true)
#set par(justify: true)
#show heading: it => block(breakable: false, sticky: true, it)
```

**HTML → PDF (WeasyPrint, Chromium)**

```css
html { hyphens: auto; }              /* wymaga <html lang="pl"> */
p, li { widows: 2; orphans: 2; }
h1, h2, h3 { break-after: avoid; }
table, figure, .wzor { break-inside: avoid; }
```

U+202F — wąska twarda spacja (separator tysięcy), U+2060 — blokada łamania bez odstępu.
Powtórzenia łącznika CSS nie wymusi.

**ODT / LibreOffice / pandoc**

- Styl akapitu → Przepływ tekstu: kontrola bękartów i wdów (2 wiersze), dzielenie
  automatyczne (2 litery przed i po, maks. 2 kolejne), język polski; nagłówki — „trzymaj
  z następnym”. Skrypt ustawia to w `content.xml` i `styles.xml`.
- Writer nie usuwa sierotek sam ([Bugzilla 130721](https://www.libreoffice.org/bugzilla/show_bug.cgi?id=130721)):
  należy uruchomić skrypt albo Znajdź i zamień z wyrażeniem `\b([aiouwzAIOUWZ]) ` → `$1` +
  twarda spacja (Ctrl+Shift+Spacja).
- pandoc: ustawienia akapitów w `reference.odt` (`--reference-doc`), twarde spacje — skryptem
  w Markdown przed konwersją albo w ODT po niej.

## Kontrola gotowego PDF

`--sprawdz-pdf` czyta wiersze i ich współrzędne przez `pdftotext -bbox-layout` (pakiet
poppler-utils) i wypisuje każde złamanie z numerem strony:

- jednoliterowy wyraz, krótki przyimek albo spójnik, skrót lub inicjał na końcu wiersza;
- liczba oddzielona od jednostki, dzień od miesiąca, miesiąc od roku.

Kod wyjścia to 1, gdy coś znaleziono, więc tryb nadaje się do skryptu budującego.

Dwa przypadki skrypt przepuszcza, bo nie są błędem składu:

- **Przeniesienie wyrazu** („na-rzędzie”). pdftotext gubi niekiedy łącznik i zostawia na końcu
  wiersza samo „na”. W akapicie justowanym taki wiersz kończy się wyraźnie przed prawym
  marginesem, bo miejsce zajmuje niewidoczny łącznik. Gdy geometria nie rozstrzyga (blok
  dwuwierszowy), skrypt sprawdza, czy sklejenie z następnym wierszem daje wyraz z tego dokumentu.
- **Nagłówek działu indeksu** („A”) i liczebnik rzymski po dwukropku („film: I”).

Rzadki przenoszony wyraz w bardzo krótkim bloku może dać fałszywy alarm; wtedy wystarczy
rzut oka na wskazaną stronę.

## Lista kontrolna składu

- Czy żaden wyraz jednoliterowy, skrót ani inicjał nie kończy wiersza? (`--sprawdz-pdf`)
- Czy liczba trzyma się jednostki, daty i numeru, a grupy tysięcy się nie rozdzielają?
- Czy nie ma bękartów, szewców ani tytułu na dole strony?
- Czy dzielenie zostawia co najmniej 2 litery i nie trafia w liczbę, skrótowiec ani kod?
- Czy zakresy mają półpauzę bez spacji, a cudzysłowy są polskie?

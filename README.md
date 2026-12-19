# Polonizuj

Plugin Claude Code do redakcji polskiego tekstu. Rdzeniem jest [Miodkuj](https://github.com/bartekpucek/miodkuj) Bartka Pucka; na wierzchu leży czternaście reguł nadrzędnych, które wygrywają z Miodkujem przy każdej sprzeczności.

Reguły powstały przy redakcji tekstów interfejsu, pomocy i dokumentów aplikacji technicznej, stąd przykłady z instalacji elektrycznych. Przy liście, felietonie czy tekście naukowym działają tylko tam, gdzie nie łamią rejestru źródła.

Od wersji 1.1.5 plugin ma też wzorce gatunkowe: 373 reguły dla 47 rodzajów tekstu, od pisma urzędowego po powieść.

## Instalacja

```
/plugin marketplace add luna-vulpo/polonizuj
/plugin install polonizuj@polonizuj
```

## Użycie

- `/polonizuj <tekst albo plik>`: poprawiony tekst, bez listy zmian.
- `/polonizuj-audyt <tekst albo plik>`: wady z cytatem, wagą i kierunkiem poprawki, bez przepisywania.
- Albo zwykła prośba: „polonizuj”, „popraw styl”, „usuń slop”.

## Style (od 1.1.0)

Styl dopasowuje reguły nadrzędne do przeznaczenia tekstu: `interfejs`, `instruktarz`, `urzędowy`, `dokumentacja`, `ogólny`.

```
/polonizuj styl=interfejs limit=40 <tekst>
/polonizuj-audyt styl=urzędowy forma=państwo <tekst>
```

Bez `styl=` styl zostaje rozpoznany z tekstu albo prośby („w stylu urzędowym”); przy niepewności działa `ogólny`, czyli zachowanie 1.0.0. Macierz reguł i profile: `references/style.md`.

## Reguły gatunkowe (od 1.1.5)

Plik `references/reguly-gatunkowe.md` zawiera 373 wzorce dla 47 rodzajów tekstu, w tym pisma urzędowego, procesowego, e-maila, CV, tekstu interfejsu, artykułu naukowego, reportażu, powieści i scenariusza. Do tego dochodzą sekcje przekrojowe: gramatyka, ortografia, interpunkcja, słownictwo, formy adresatywne i hiperpoprawność.

Każdy wzorzec ma poprawkę i wyjątek, czyli sytuację, w której wzorca się nie poprawia. Wzorce pochodzą z polskich źródeł (PWN, RJP, WSJP, NCK, standard prostego języka). Sprawdzili je trzej recenzenci, a sporne przypadki zostały sprawdzone w korpusie NKJP. Dopisek „uwaga stylistyczna” albo „sugestia” oznacza propozycję, nie błąd.

Wzorce gatunkowe ustępują regułom nadrzędnym i stylom.

## Skład PDF i ODT (od 1.3.0)

Przy dokumencie łamanym na strony skill czyta `references/sklad.md`: sierotki, połączenia nierozdzielne (liczba z jednostką, data, numer), bękarty i szewce, dzielenie wyrazów według RJP 2024 oraz ustawienia LaTeX-a, Typsta, CSS i LibreOffice. Skrypt `scripts/sklad.py` wstawia twarde spacje w Markdown, HTML, Typst i LaTeX, a w ODT dodatkowo ustawia kontrolę wdów i sierot, dzielenie wyrazów i język polski.

```bash
python3 plugins/polonizuj/skills/polonizuj/scripts/sklad.py dokument.odt
python3 plugins/polonizuj/skills/polonizuj/scripts/sklad.py --sprawdz-pdf dokument.pdf
```

Od 1.4.0 `--sprawdz-pdf` sprawdza gotowy PDF: wypisuje z numerem strony każdy wyraz
jednoliterowy, krótki przyimek, skrót albo inicjał na końcu wiersza oraz liczbę oddzieloną od
jednostki lub daty. Odróżnia przeniesienie wyrazu od wiszącego przyimka. Wymaga `pdftotext`
(poppler-utils).

## Reguły nadrzędne w skrócie

1. Polecenie dla czytelnika w trybie rozkazującym.
2. W poleceniu wielozdaniowym każde zdanie zaczyna się od czasownika.
3. Opis: strona bierna albo „należy” przed formą z „się”; bez drugiej osoby.
4. Martwy obiekt (dokument, norma, przepis, ekran) nie wykonuje czynności; maszyna może.
5. Bez „nikt”.
6. Bez „po cichu”, „cicho”, „cichy sukces”.
7. Bez „stoi”, „stanie”, „leży” w znaczeniu położenia.
8. Zaimek wskazujący tylko wtedy, gdy coś odróżnia.
9. Zdanie z „być” zamienione na równoważnik albo inny czasownik, o ile się da.
10. Zdanie podrzędne skrócone do frazy.
11. Bez konstrukcji „Zrób raz … dla …”.
12. Bez redundancji.
13. Okolicznik zaraz po czasowniku.
14. Bez zbędnych zaimków osobowych.

Przykłady, wyjątki i lista kontrolna znajdują się w `references/nadpisania.md`.

## Układ

```
.claude-plugin/marketplace.json
plugins/polonizuj/
  .claude-plugin/plugin.json
  commands/polonizuj.md, polonizuj-audyt.md
  skills/polonizuj/SKILL.md
  skills/polonizuj/references/nadpisania.md     reguły nadrzędne
  skills/polonizuj/references/style.md          style i macierz reguł
  skills/polonizuj/references/reguly-gatunkowe.md  wzorce dla 47 rodzajów tekstu
  skills/polonizuj/references/sklad.md          skład PDF i ODT
  skills/polonizuj/scripts/sklad.py             twarde spacje, style akapitów ODT, kontrola PDF
  skills/polonizuj/references/*.md              pliki Miodkuja 2.1.1 bez zmian
```

## Licencja

MIT. Pliki `eval.md`, `examples.md`, `plain-polish.md`, `polish-patterns.md`, `registers.md` i `voice-calibration.md` pochodzą bez zmian z Miodkuja 2.1.1 (MIT, Bartek Pucek).

Plugin współpracuje z [stop-slop-plus](https://github.com/luna-vulpo/stop-slop-plus), który przy polskim tekście oddaje pracę Polonizujowi.

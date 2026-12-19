#!/usr/bin/env python3
"""Polski skład tekstu łamanego: twarde spacje i ustawienia akapitu.

Użycie:
  sklad.py plik.md|plik.txt|plik.html|plik.typ|plik.tex [-o wynik]   # wstawia U+00A0 (w .tex: ~)
  sklad.py dokument.odt [-o wynik.odt]                                # treść + style akapitów
  sklad.py --sprawdz plik                                             # tylko raport, bez zmian
  sklad.py --sprawdz-pdf dokument.pdf                                 # kontrola gotowego PDF (wymaga pdftotext)

Skrypt nie zmienia słów, tylko spacje między nimi (i ustawienia stylów w ODT).
Bloki kodu w Markdown (``` … ```, `…`) oraz znaczniki HTML/XML zostają nietknięte.
"""
import argparse
import re
import html
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

NBSP = "\u00a0"

# Wyrazy, po których nie wolno złamać wiersza (wiążą się z wyrazem następnym).
JEDNOLITEROWE = "aiouwzAIOUWZ"
KROTKIE = ("do na od po ze we za ku że to bo by co czy nie jak już ani albo lub oraz "
           "przy pod nad bez dla przez pod")
SKROTY = (r"np\.|tzw\.|tj\.|ok\.|ul\.|al\.|pl\.|nr|Nr|s\.|str\.|t\.|art\.|ust\.|pkt|"
          r"poz\.|rozdz\.|rys\.|tab\.|zob\.|por\.|dr|Dr|prof\.|Prof\.|mgr|inż\.|hab\.|"
          r"im\.|św\.|gen\.|płk|ks\.|§|ok\.|ca|godz\.|min\.|tel\.|fot\.|cyt\.|wg")
JEDNOSTKI = (r"%|‰|°C|°F|°|K|m|mm|cm|dm|km|µm|nm|m²|m³|cm²|cm³|km²|ha|l|ml|g|mg|kg|dag|t|"
             r"s|ms|µs|min|h|godz\.|Hz|kHz|MHz|GHz|N|kN|Pa|kPa|MPa|hPa|bar|J|kJ|MJ|kWh|Wh|"
             r"W|kW|MW|V|kV|mV|A|mA|kA|Ω|kΩ|MΩ|VA|kVA|var|lx|lm|cd|dB|B|kB|MB|GB|TB|"
             r"zł|gr|PLN|EUR|USD|€|\$|szt\.|egz\.|r\.|w\.|tys\.|mln|mld|lat|dni|osób|ludzi")
MIESIACE = r"I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia"

KROTKIE_RE = "|".join(sorted(set(KROTKIE.split()), key=len, reverse=True))

REGULY = [
    # 1. jednoliterowe spójniki/przyimki: „w domu” → „w␣domu”
    ("sierotka-1", re.compile(rf"(?<![\w\-])([{JEDNOLITEROWE}]) (?=\S)")),
    # 2. krótkie przyimki i spójniki
    ("sierotka-2", re.compile(rf"(?<![\w\-])({KROTKIE_RE}|{KROTKIE_RE.title()}) (?=\S)")),
    # 3. skróty i tytuły przed wyrazem: „np. Kraków”, „dr Nowak”, „art. 5”, „§ 3”
    ("skrot", re.compile(rf"(?<![\w\-])({SKROTY}) (?=\S)")),
    # 4. inicjał przed nazwiskiem: „J. Kowalski”, „J.K. Rowling”
    ("inicjal", re.compile(r"(?<![\w\-])((?:[A-ZĄĆĘŁŃÓŚŹŻ]\.){1,3}) (?=[A-ZĄĆĘŁŃÓŚŹŻ])")),
    # 5. liczba + jednostka / waluta / miesiąc
    ("jednostka", re.compile(rf"(\d) (?=(?:{JEDNOSTKI})(?![\wąćęłńóśźż]))")),
    ("data", re.compile(rf"(\d{{1,2}}) (?=(?:{MIESIACE})\b)")),
    ("data-rok", re.compile(rf"(\b(?:{MIESIACE})) (?=\d{{4}}\b)")),
    # 6. grupy tysięcy: „12 345” (spacja między grupami po 3 cyfry)
    ("tysiace", re.compile(r"(?<=\d) (?=\d{3}(?!\d))")),
    # 7. znak relacji i półpauza z liczbą/symbolem po niej: „≈ 5”, „N – nacisk”
    ("relacja", re.compile(r"([=≈<>≤≥±×·]) (?=\S)")),
    ("objasnienie", re.compile(r"(?<=\b\w) (?=– )")),
]


def popraw_tekst(tekst: str, licznik: dict, spacja: str = NBSP) -> str:
    for nazwa, wzor in REGULY:
        def zamien(m, nazwa=nazwa):
            licznik[nazwa] = licznik.get(nazwa, 0) + 1
            return m.group(0)[:-1] + spacja if m.group(0).endswith(" ") else m.group(0)
        # dwa przejścia: „w i z domu” – sąsiadujące dopasowania
        for _ in range(2):
            tekst = wzor.sub(zamien, tekst)
    return tekst


def popraw_poza_kodem(tekst: str, licznik: dict, spacja: str = NBSP) -> str:
    """Pomija bloki ```…```, `…`, znaczniki <…>, komentarze i polecenia TeX-a."""
    czesci = re.split(r"(```.*?```|`[^`\n]*`|<[^>]+>|\$[^$\n]*\$|\\[a-zA-Z]+)", tekst, flags=re.S)
    return "".join(c if i % 2 else popraw_tekst(c, licznik, spacja) for i, c in enumerate(czesci))


ODT_STYL = (
    'fo:widows="2" fo:orphans="2" fo:hyphenate="true" '
    'fo:hyphenation-remain-char-count="2" fo:hyphenation-push-char-count="3" '
    'fo:hyphenation-ladder-count="2" fo:language="pl" fo:country="PL"'
)


def popraw_odt(src: Path, dst: Path, licznik: dict, tylko_raport: bool) -> None:
    with zipfile.ZipFile(src) as zin:
        pliki = {i.filename: (i, zin.read(i.filename)) for i in zin.infolist()}
    for nazwa in ("content.xml", "styles.xml"):
        if nazwa not in pliki:
            continue
        info, dane = pliki[nazwa]
        xml = dane.decode("utf-8")
        # tekst między znacznikami
        xml = re.sub(r">([^<]+)<", lambda m: ">" + popraw_tekst(m.group(1), licznik) + "<", xml)
        # wdowy, sieroty, dzielenie wyrazów i język w każdym stylu akapitu
        def akapit(m):
            tag = m.group(0)
            for atr in ("fo:widows", "fo:orphans", "fo:hyphenate", "fo:language", "fo:country",
                        "fo:hyphenation-remain-char-count", "fo:hyphenation-push-char-count",
                        "fo:hyphenation-ladder-count"):
                tag = re.sub(rf'\s{atr}="[^"]*"', "", tag)
            licznik["styl-odt"] = licznik.get("styl-odt", 0) + 1
            return tag.replace("<style:paragraph-properties", "<style:paragraph-properties " + ODT_STYL, 1)
        xml = re.sub(r"<style:paragraph-properties\b[^>]*?/?>", akapit, xml)
        pliki[nazwa] = (info, xml.encode("utf-8"))
    if tylko_raport:
        return
    with tempfile.NamedTemporaryFile(delete=False, suffix=".odt") as tmp:
        with zipfile.ZipFile(tmp.name, "w") as zout:
            # mimetype pierwszy i bez kompresji (wymóg ODF)
            info, dane = pliki.pop("mimetype")
            zout.writestr(info, dane, compress_type=zipfile.ZIP_STORED)
            for info, dane in pliki.values():
                zout.writestr(info, dane, compress_type=zipfile.ZIP_DEFLATED)
        shutil.move(tmp.name, dst)


# --- Kontrola gotowego PDF -------------------------------------------------------------
# Wiersze odczytuje pdftotext (poppler-utils), strony rozdziela znak \f. Szuka miejsc, w których
# skład złamał wiersz tam, gdzie zabraniają tego reguły 1 i 2 z references/sklad.md.

KONIEC_WIERSZA = [
    ("sierotka-1", re.compile(rf"(?:^|\s)[„(\"]*([{JEDNOLITEROWE}])$")),
    ("sierotka-2", re.compile(rf"(?:^|\s)[„(\"]*({KROTKIE_RE}|{KROTKIE_RE.title()})$")),
    ("skrot", re.compile(rf"(?:^|\s)({SKROTY})$")),
    ("inicjal", re.compile(r"(?:^|\s)((?:[A-ZĄĆĘŁŃÓŚŹŻ]\.){1,3})$")),
]
POCZATEK_WIERSZA = [
    ("jednostka", re.compile(rf"^(?:{JEDNOSTKI})(?![\wąćęłńóśźż])"), re.compile(r"\d$")),
    ("data", re.compile(rf"^(?:{MIESIACE})\b"), re.compile(r"(?:^|\s)\d{1,2}$")),
    ("data-rok", re.compile(r"^\d{4}\b"), re.compile(rf"(?:^|\s)(?:{MIESIACE})$")),
]


def wiersze_pdf(pdf: Path) -> list:
    """Zwraca strony jako listy wierszy (tekst, prawa krawędź ostatniego słowa, margines bloku; pt)."""
    if not shutil.which("pdftotext"):
        sys.exit("Brak pdftotext: zainstaluj poppler-utils (apt install poppler-utils, brew install poppler).")
    out = subprocess.run(["pdftotext", "-enc", "UTF-8", "-bbox-layout", str(pdf), "-"],
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    strony = []
    for strona in re.findall(r"<page\b.*?</page>", out, re.S):
        wiersze = []
        for blok in re.findall(r"<block\b.*?</block>", strona, re.S):
            wb = []
            for linia in re.findall(r"<line\b[^>]*>(.*?)</line>", blok, re.S):
                slowa = re.findall(r'<word\b[^>]*xMax="([\d.]+)"[^>]*>([^<]*)</word>', linia)
                if slowa:
                    tekst = " ".join(html.unescape(s) for _, s in slowa).replace(NBSP, " ")
                    wb.append([tekst, float(slowa[-1][0]), 0.0])
            # prawy margines bloku: najdalsza krawędź wiersza zakończonego literą
            # (interpunkcja wysuwa się poza margines, łącznik przeniesienia go nie osiąga)
            krawedz = max((x for tx, x, _ in wb if tx[-1:].isalpha()), default=0.0)
            for w in wb:
                w[2] = krawedz
            wiersze.extend(wb)
        # margines strony; blok wyraźnie węższy (wcięcie, cytat) zachowuje własny
        strona_krawedz = max((w[2] for w in wiersze), default=0.0)
        for w in wiersze:
            if w[2] > strona_krawedz - 3:
                w[2] = strona_krawedz
        strony.append([tuple(w) for w in wiersze])
    return strony


def przeniesienie(w: tuple, nast: str, krawedz: float) -> bool:
    """Czy krótki wyraz na końcu wiersza to w istocie początek przeniesienia („na-rzędzie”).

    pdftotext gubi niekiedy łącznik dzielenia. W akapicie justowanym wiersz z przeniesieniem
    kończy się wtedy wyraźnie przed prawym marginesem (miejsce zajmuje niewidoczny łącznik),
    a wiersz zakończony prawdziwym przyimkiem — na marginesie."""
    if nast[:1].isalpha() and not nast[:1].islower():
        return False
    return krawedz - 6 < w[1] < krawedz - 0.5


def sprawdz_pdf(pdf: Path, licznik: dict, limit: int = 30) -> list:
    znalezione = []
    strony = wiersze_pdf(pdf)
    # słownik wyrazów dokumentu: drugi sprawdzian przeniesienia, gdy geometria nie rozstrzyga
    slownik = {s.lower() for st in strony for tx, *_ in st for s in re.findall(r"[^\W\d_]{4,}", tx)}
    for nr, s in enumerate(strony, 1):
        for i, w in enumerate(s):
            if i + 1 >= len(s):
                continue
            tekst, nast = w[0], s[i + 1][0].lstrip()
            for nazwa, wzor in KONIEC_WIERSZA:
                m = wzor.search(tekst)
                if not m:
                    continue
                if nazwa == "sierotka-2":
                    pierwsze = re.match(r"[^\W\d_]+", nast)
                    if przeniesienie(w, nast, w[2]) or (
                            pierwsze and nast[:1].islower()
                            and (m.group(1) + pierwsze.group(0)).lower() in slownik):
                        break
                # sama litera w wierszu (nagłówek działu indeksu) albo liczebnik rzymski
                # po dwukropku lub przecinku („film: I”) to nie spójnik
                if nazwa == "sierotka-1" and (tekst.strip() == m.group(1)
                                              or re.search(r"[:,;]\s*I$", tekst)):
                    break
                # inicjał tylko przed nazwiskiem; „sytuacja I.” na końcu zdania przepuszcza
                if nazwa == "inicjal" and not re.match(r"[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]", nast):
                    break
                licznik[nazwa] = licznik.get(nazwa, 0) + 1
                znalezione.append((nr, nazwa, f"{tekst[-40:]} ⏎ {nast[:30]}"))
                break
            for nazwa, wzor, przed in POCZATEK_WIERSZA:
                if wzor.search(nast) and przed.search(tekst):
                    licznik[nazwa] = licznik.get(nazwa, 0) + 1
                    znalezione.append((nr, nazwa, f"{tekst[-40:]} ⏎ {nast[:30]}"))
    for nr, nazwa, kontekst in znalezione[:limit]:
        print(f"  s. {nr}, {nazwa}: {kontekst}", file=sys.stderr)
    if len(znalezione) > limit:
        print(f"  … i {len(znalezione) - limit} kolejnych", file=sys.stderr)
    return znalezione


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plik", type=Path)
    p.add_argument("-o", "--wynik", type=Path, help="plik wynikowy (domyślnie nadpisuje źródło)")
    p.add_argument("--sprawdz", action="store_true", help="tylko policz miejsca do poprawy")
    p.add_argument("--sprawdz-pdf", action="store_true",
                   help="sprawdź łamanie wierszy w gotowym PDF (sierotki, rozdzielone daty i jednostki)")
    a = p.parse_args()
    licznik: dict = {}
    if a.sprawdz_pdf:
        znalezione = sprawdz_pdf(a.plik, licznik)
        print(f"Złamania do poprawy: {len(znalezione)}", file=sys.stderr)
        for k, v in sorted(licznik.items()):
            print(f"  {k}: {v}", file=sys.stderr)
        return 1 if znalezione else 0
    dst = a.wynik or a.plik
    if a.plik.suffix.lower() == ".odt":
        popraw_odt(a.plik, dst, licznik, a.sprawdz)
    else:
        tekst = a.plik.read_text(encoding="utf-8")
        spacja = "~" if a.plik.suffix.lower() == ".tex" else NBSP
        wynik = popraw_poza_kodem(tekst, licznik, spacja)
        if not a.sprawdz:
            dst.write_text(wynik, encoding="utf-8")
    razem = sum(v for k, v in licznik.items() if k != "styl-odt")
    print(f"{'Do poprawy' if a.sprawdz else 'Poprawiono'}: {razem} spacji", file=sys.stderr)
    for k, v in sorted(licznik.items()):
        print(f"  {k}: {v}", file=sys.stderr)
    return 1 if a.sprawdz and razem else 0


if __name__ == "__main__":
    sys.exit(main())

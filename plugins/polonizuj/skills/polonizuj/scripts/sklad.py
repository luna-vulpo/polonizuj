#!/usr/bin/env python3
"""Polski skład tekstu łamanego: twarde spacje i ustawienia akapitu.

Użycie:
  sklad.py plik.md|plik.txt|plik.html|plik.typ|plik.tex [-o wynik]   # wstawia U+00A0 (w .tex: ~)
  sklad.py dokument.odt [-o wynik.odt]                                # treść + style akapitów
  sklad.py --sprawdz plik                                             # tylko raport, bez zmian

Skrypt nie zmienia słów, tylko spacje między nimi (i ustawienia stylów w ODT).
Bloki kodu w Markdown (``` … ```, `…`) oraz znaczniki HTML/XML zostają nietknięte.
"""
import argparse
import re
import shutil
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


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plik", type=Path)
    p.add_argument("-o", "--wynik", type=Path, help="plik wynikowy (domyślnie nadpisuje źródło)")
    p.add_argument("--sprawdz", action="store_true", help="tylko policz miejsca do poprawy")
    a = p.parse_args()
    licznik: dict = {}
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

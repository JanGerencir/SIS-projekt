"""Pomoćni parser HTML-a za skripte napada (samo standardna biblioteka).

  html_util.py csrf            vrijednost skrivenog polja csrf_token (prazno ako ga nema)
  html_util.py field IME       vrijednost polja forme (input, textarea ili odabrana opcija)
  html_util.py links PREFIKS   href-ovi koji počinju prefiksom, svaki u svom retku
  html_util.py cells           ćelije tablica, red po red, odvojene znakom |
"""
import sys
from html.parser import HTMLParser


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields = {}
        self.links = []
        self.rows = []
        self._textarea = None
        self._select = None
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("name"):
            if a.get("type") not in ("checkbox", "radio") or "checked" in a:
                self.fields.setdefault(a["name"], a.get("value", ""))
        elif tag == "textarea" and a.get("name"):
            self._textarea = a["name"]
            self.fields[self._textarea] = ""
        elif tag == "select":
            self._select = a.get("name")
        elif tag == "option" and self._select and "selected" in a:
            self.fields[self._select] = a.get("value", "")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = ""

    def handle_endtag(self, tag):
        if tag == "textarea":
            self._textarea = None
        elif tag == "select":
            self._select = None
        elif tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append(self._cell.strip())
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._textarea:
            self.fields[self._textarea] += data
        if self._cell is not None:
            self._cell += data


def main():
    parser = Parser()
    parser.feed(sys.stdin.read())
    cmd = sys.argv[1]
    if cmd == "csrf":
        print(parser.fields.get("csrf_token", ""))
    elif cmd == "field":
        value = parser.fields.get(sys.argv[2], "")
        for prefix in ("\r\n", "\n"):              # WTForms textarea počinje novim retkom
            if value.startswith(prefix):
                value = value[len(prefix):]
                break
        sys.stdout.write(value)
    elif cmd == "links":
        for href in parser.links:
            if href.startswith(sys.argv[2]):
                print(href)
    elif cmd == "cells":
        for row in parser.rows:
            print("|".join(row))


if __name__ == "__main__":
    main()

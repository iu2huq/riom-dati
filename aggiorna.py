"""Scarica l'elenco EiBi della stagione in corso e lo mette in sito/ solo se e' valido e diverso.

Uso: python3 aggiorna.py [cartella]     Esce con 1, senza toccare niente, se qualcosa non va.
Solo libreria standard. Il sito di EiBi risponde solo in HTTP: per questo il file si controlla tutto.
"""
import datetime
import email.utils
import hashlib
import os
import re
import sys
import urllib.error
import urllib.request

BASE = "http://www.eibispace.de/dx/"
MAX_BYTES = 2 * 1024 * 1024
FIELDS = 11
MIN_ROWS = 3000          # un elenco completo ha circa 9000 righe
MIN_PART = 0.5           # e mai meno della meta' di quello gia' pubblicato
MAX_WRONG = 0.01         # righe sbagliate tollerate


def last_sunday(year, month):
    d = datetime.date(year, month, 31)
    return d - datetime.timedelta(days=(d.weekday() + 1) % 7)


def season(day):
    """a26 = estate 2026, b26 = inverno 2026/27: cambia l'ultima domenica di marzo e di ottobre."""
    if day < last_sunday(day.year, 3):
        return "b%02d" % ((day.year - 1) % 100)
    return ("a%02d" if day < last_sunday(day.year, 10) else "b%02d") % (day.year % 100)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(name):
    """Il file e la data del server. Nessun redirect, mai piu' di MAX_BYTES."""
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "riom-dati"})
    with urllib.request.build_opener(NoRedirect).open(req, timeout=60) as r:
        data = r.read(MAX_BYTES + 1)
        when = r.headers.get("Last-Modified")
    day = email.utils.parsedate_to_datetime(when).date() if when else datetime.date.today()
    return data, day


def good(line):
    f = line.split(";")
    if len(f) != FIELDS or not f[4].strip():
        return False
    if not re.fullmatch(r"\d{1,5}(\.\d{1,3})?", f[0].strip()) or not 10 <= float(f[0]) <= 30000:
        return False
    m = re.fullmatch(r"(\d\d)(\d\d)-(\d\d)(\d\d)", f[1].strip())
    return bool(m) and all(int(h) * 60 + int(n) <= 1440 and int(n) < 60 for h, n in (m.group(1, 2), m.group(3, 4)))


def check(data, before):
    """Numero di righe valide; ValueError se non e' un elenco credibile. before = righe di quello pubblicato."""
    if len(data) > MAX_BYTES:
        raise ValueError("piu' di 2 MB")
    if any(b < 32 and b not in (9, 10, 13) for b in data):
        raise ValueError("non e' solo testo")
    lines = [l for l in data.decode("latin-1").splitlines() if l.strip()]
    if not lines or not lines[0].startswith("kHz"):
        raise ValueError("manca la riga dei titoli")
    rows = sum(good(l) for l in lines[1:])
    wrong = len(lines) - 1 - rows
    if rows < max(MIN_ROWS, before * MIN_PART):
        raise ValueError("solo %d righe valide (prima %d)" % (rows, before))
    if wrong > rows * MAX_WRONG:
        raise ValueError("%d righe sbagliate su %d" % (wrong, rows + wrong))
    return rows


def published(folder):
    try:
        with open(os.path.join(folder, "info.txt"), encoding="ascii") as f:
            return dict(l.strip().split("=", 1) for l in f if "=" in l)
    except FileNotFoundError:
        return {}


def main(folder):
    info = published(folder)
    now = season(datetime.datetime.now(datetime.timezone.utc).date())
    try:
        data, day = download("sked-%s.csv" % now)
    except urllib.error.HTTPError as e:
        if e.code == 404 and info.get("stagione") not in (None, now):
            print("L'elenco %s non e' ancora uscito: resta %s." % (now, info["stagione"]))
            return 0
        print("ERRORE: EiBi risponde %d. Resta l'elenco di prima." % e.code)
        return 1
    except (OSError, ValueError) as e:
        print("ERRORE: scaricamento non riuscito (%s). Resta l'elenco di prima." % e)
        return 1
    sha = hashlib.sha256(data).hexdigest()
    if sha == info.get("sha256"):
        print("Nessuna novita': %s del %s." % (info["stagione"], info["data"]))
        return 0
    try:
        rows = check(data, int(info.get("righe", 0)))
    except ValueError as e:
        print("ERRORE: elenco non valido, %s. Resta quello di prima." % e)
        return 1
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "eibi.csv"), "wb") as f:
        f.write(data)
    with open(os.path.join(folder, "info.txt"), "w", encoding="ascii", newline="\n") as f:
        f.write("stagione=%s\ndata=%s\nrighe=%d\nsha256=%s\n" % (now, day, rows, sha))
    print("Elenco nuovo: %s del %s, %d righe." % (now, day, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "sito"))

"""Monitoring (Teil IV): einfache Flutungs-Erkennung aus events.log.

Verfolgt die openHAB-Logdatei events.log und meldet, wenn ein einzelnes Item
seinen Zustand oefter als eine Schwelle je Zeitfenster wechselt - das Muster der
Flutung aus Szenario C. Defensiv gedacht: als Ausgangspunkt fuer eine einfache
Angriffserkennung im eigenen Labor.
"""
import re
import time
from collections import defaultdict

from _lab import banner, cfg

MUSTER = re.compile(r"ItemStateChangedEvent\s+(\w+)")
FENSTER_S = 10          # Zeitfenster
GRENZE = 100            # mehr als so viele Wechsel je Item im Fenster -> Meldung


def zeilen(pfad):
    """Generator: folgt der Datei wie 'tail -f'."""
    with open(pfad, encoding="utf-8", errors="replace") as f:
        f.seek(0, 2)
        while True:
            zeile = f.readline()
            if not zeile:
                time.sleep(0.2)
                continue
            yield zeile


def main():
    banner("Monitoring - Flutung erkennen")
    pfad = cfg("EVENTS_LOG", "/var/log/openhab/events.log")
    print(f"  Verfolge: {pfad}  (Grenze: {GRENZE} Wechsel / {FENSTER_S} s)\n")

    zaehler = defaultdict(int)
    fenster_ende = time.monotonic() + FENSTER_S
    try:
        for zeile in zeilen(pfad):
            treffer = MUSTER.search(zeile)
            if treffer:
                zaehler[treffer.group(1)] += 1
            if time.monotonic() >= fenster_ende:
                for item, anzahl in zaehler.items():
                    if anzahl > GRENZE:
                        print(f"  [ALARM] {item}: {anzahl} Wechsel in {FENSTER_S} s")
                zaehler.clear()
                fenster_ende = time.monotonic() + FENSTER_S
    except FileNotFoundError:
        print("  Logdatei nicht gefunden - EVENTS_LOG in der .env setzen.")
    except KeyboardInterrupt:
        print("\n  Beendet.")


if __name__ == "__main__":
    main()

"""Gemeinsame Helfer fuer die Laborskripte.

Laedt Adressen und Token aus Umgebungsvariablen (.env), zeigt ein Banner und
erzwingt die Laborschranke: Es wird erst gearbeitet, wenn bestaetigt ist, dass das
Ziel ein eigenes, isoliertes Laborsystem ist. Nur im autorisierten Labor verwenden.
"""
import os
import sys


def _lade_env():
    """Liest eine .env-Datei im Projektwurzelverzeichnis, falls vorhanden."""
    pfad = os.path.join(os.path.dirname(__file__), "..", ".env")
    if not os.path.isfile(pfad):
        return
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            zeile = zeile.strip()
            if not zeile or zeile.startswith("#") or "=" not in zeile:
                continue
            schluessel, wert = zeile.split("=", 1)
            os.environ.setdefault(schluessel.strip(), wert.strip())


_lade_env()


def cfg(name, standard=""):
    """Gibt eine Umgebungsvariable zurueck (oder den Standardwert)."""
    return os.environ.get(name, standard)


def banner(titel):
    """Zeigt das Authorized-Testing-Banner und den Titel des Versuchs."""
    print("=" * 70)
    print("  SICHERHEITSLABOR openHAB - Authorized Testing Only")
    print("  Nur im eigenen, isolierten Labornetz an eigenen oder freigegebenen")
    print("  Systemen. Unbefugte Nutzung gegen fremde Netze ist strafbar.")
    print("-" * 70)
    print("  Versuch:", titel)
    print("=" * 70)


def bestaetige(ziel):
    """Laborschranke: ohne Bestaetigung wird nichts ausgefuehrt.

    LAB_BESTAETIGT=ja in der .env loest sie; sonst wird interaktiv gefragt.
    """
    print(f"  Ziel: {ziel}")
    if cfg("LAB_BESTAETIGT", "nein").lower() == "ja":
        return
    try:
        antwort = input("  Ist das ein eigenes Laborsystem? Dann 'ja' eingeben: ")
    except EOFError:
        antwort = ""
    if antwort.strip().lower() != "ja":
        print("  Abgebrochen. (Setze LAB_BESTAETIGT=ja fuer nicht-interaktive Laeufe.)")
        sys.exit(1)

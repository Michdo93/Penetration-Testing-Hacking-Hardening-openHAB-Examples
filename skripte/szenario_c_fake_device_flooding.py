"""Szenario C (vertieft): Fake-Geraet als Lastquelle (gedeckelte Messung).

Meldet per Homie ein Fake-Geraet ("Fake-Lampe") an und laesst es dann fuer kurze,
fest begrenzte Zeitfenster mit steigender Rate den Zustand wechseln. Gemessen wird,
wie viele Nachrichten effektiv durchgehen; parallel beobachtet man am Laborsystem
CPU-Last, das Wachsen von events.log und die Reaktionszeit der Regeln.

Dies ist bewusst KEIN fertiges Flutungswerkzeug: Rate und Dauer sind hart gedeckelt,
es wird nur ein einziges Labor-Topic bespielt. Ziel ist die Beobachtung, AB WANN das
System leidet - nicht moeglichst viel Schaden. Gegen die Flutung helfen Debouncing,
begrenzte Persistenz, ein eigenes IoT-VLAN und abgeschaltetes Discovery (Teil IV).

Nur im eigenen, isolierten Labor an eigenen oder freigegebenen Systemen verwenden.
"""
import time

from _lab import banner, bestaetige
from fakedevice import FakeDevice

TOPIC = "smarthome/labor/fakelampe"   # ein einziges Labor-Topic
RATEN = [10, 50, 100]                 # Nachrichten pro Sekunde
MAX_RATE = 200                        # harte Obergrenze
FENSTER_S = 3                         # Dauer je Rate (Sekunden)
MAX_FENSTER_S = 10                    # harte Obergrenze


def messe(dev, rate, dauer):
    """Sendet 'dauer' Sekunden lang mit 'rate' Nachrichten/s; gibt die Anzahl zurueck."""
    rate = min(rate, MAX_RATE)
    dauer = min(dauer, MAX_FENSTER_S)
    pause = 1.0 / rate
    gesendet = 0
    ende = time.monotonic() + dauer
    while time.monotonic() < ende:
        dev.pub(TOPIC, "ON" if gesendet % 2 == 0 else "OFF", retain=False)
        gesendet += 1
        time.sleep(pause)
    return gesendet


def main():
    banner("Szenario C - Fake-Geraet als Lastquelle (gedeckelt)")
    dev = FakeDevice("labor-fakelampe", "Fake-Lampe (FAKE)")
    bestaetige(f"mqtt://{dev.host}:{dev.port}  (Topic {TOPIC})")
    dev.verbinden()

    print("\n[1] Discovery: Fake-Lampe per Homie anmelden ...")
    dev.homie_anmelden([("zustand", "boolean")])

    print("\n  Rate/s   gesendet   effektiv/s")
    for rate in RATEN:
        anzahl = messe(dev, rate, FENSTER_S)
        print(f"  {rate:>6}   {anzahl:>8}   {anzahl / FENSTER_S:>8.1f}")
        time.sleep(1)

    dev.trennen()
    print("\nBeobachte parallel CPU-Last, events.log und die Regel-Reaktionszeit am")
    print("Laborsystem. Vergleiche verwundbar (10.42.0.10) vs. gehaertet (10.42.0.11).")


if __name__ == "__main__":
    main()

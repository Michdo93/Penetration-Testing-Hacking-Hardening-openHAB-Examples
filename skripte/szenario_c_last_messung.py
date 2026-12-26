"""Szenario C: Resilienz-Messung (State-Flooding).

Dies ist bewusst KEIN fertiges Flutungswerkzeug, sondern eine gedeckelte
Messung am eigenen Laborsystem: Das Skript sendet fuer kurze, fest begrenzte
Zeitfenster mit steigender Rate Zustandswechsel auf EIN Labor-Topic und misst,
wie viele Nachrichten tatsaechlich durchgehen. So wird sichtbar, ab welcher Rate
die Verarbeitung ins Stocken geraet (siehe Buch, Szenario C). Nur im eigenen Labor.

Harte Grenzen: max. Rate und Dauer sind gedeckelt, es wird nur ein einziges Topic
bespielt. Gegen die Flutung helfen Debouncing, begrenzte Persistenz, ein eigenes
IoT-VLAN und abgeschaltetes Discovery (siehe Teil IV).
"""
import time

import paho.mqtt.client as mqtt

from _lab import banner, bestaetige, cfg

TOPIC = "smarthome/labor/fakelampe"   # ein einziges Labor-Topic
RATEN = [10, 50, 100]                 # Nachrichten pro Sekunde (gedeckelt)
MAX_RATE = 200                        # harte Obergrenze
FENSTER_S = 3                         # Dauer je Rate (Sekunden)
MAX_FENSTER_S = 10                    # harte Obergrenze


def messe(client, rate, dauer):
    """Sendet 'dauer' Sekunden lang mit 'rate' Nachrichten/s. Gibt die Zahl zurueck."""
    rate = min(rate, MAX_RATE)
    dauer = min(dauer, MAX_FENSTER_S)
    pause = 1.0 / rate
    gesendet = 0
    ende = time.monotonic() + dauer
    while time.monotonic() < ende:
        client.publish(TOPIC, "ON" if gesendet % 2 == 0 else "OFF", qos=0)
        gesendet += 1
        time.sleep(pause)
    return gesendet


def main():
    banner("Szenario C - Resilienz-Messung (gedeckelt)")
    host = cfg("MQTT_HOST", "10.42.0.10")
    port = int(cfg("MQTT_PORT", "1883"))
    bestaetige(f"mqtt://{host}:{port}  (Topic {TOPIC})")

    client = mqtt.Client()
    client.connect(host, port, keepalive=10)
    client.loop_start()

    print("\n  Rate/s   gesendet   effektiv/s")
    for rate in RATEN:
        anzahl = messe(client, rate, FENSTER_S)
        print(f"  {rate:>6}   {anzahl:>8}   {anzahl / FENSTER_S:>8.1f}")
        time.sleep(1)

    client.loop_stop()
    client.disconnect()
    print("\nBeobachte parallel CPU-Last und events.log am Laborsystem sowie die")
    print("Reaktionszeit der Regeln. Vergleiche verwundbar vs. gehaertet.")


if __name__ == "__main__":
    main()

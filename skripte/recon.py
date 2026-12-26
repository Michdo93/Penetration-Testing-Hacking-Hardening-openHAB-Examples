"""Erkundung (Teil II): den eigenen Laborhost identifizieren.

Fragt den REST-Wurzelpunkt ab (zeigt Version und verlinkte Endpunkte) und prueft
eine kleine Liste bekannter openHAB-Ports am Laborhost auf Erreichbarkeit. Es werden
ausschliesslich die in der .env eingetragenen Labor-Adressen geprueft - kein Scannen
beliebiger Netze.
"""
import socket
from urllib.parse import urlparse

import requests

from _lab import banner, bestaetige, cfg

PORTS = [8080, 8443, 1883, 8101, 8787]  # HTTP, HTTPS, MQTT, Karaf, MCP (Beispiel)


def port_offen(host, port, timeout=1.0):
    """True, wenn am Host der TCP-Port eine Verbindung annimmt."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def main():
    banner("Erkundung des Laborhosts")
    url = cfg("OH_URL_VULN", "http://10.42.0.10:8080")
    host = urlparse(url).hostname or "10.42.0.10"
    bestaetige(f"{host} (aus OH_URL_VULN)")

    print("\n[1] REST-Wurzelpunkt (ohne Anmeldung):")
    try:
        r = requests.get(f"{url}/rest/", timeout=5)
        daten = r.json()
        laufzeit = daten.get("runtimeInfo", {})
        print("    Version:", laufzeit.get("version"),
              "Build:", laufzeit.get("buildString"))
    except Exception as fehler:  # noqa: BLE001 - im Labor Ausgabe genuegt
        print("    Keine Antwort:", fehler)

    print("\n[2] Bekannte Ports am Laborhost:")
    for port in PORTS:
        zustand = "offen" if port_offen(host, port) else "zu"
        print(f"    {host}:{port:<5} {zustand}")
    print("\nHinweis: Jeder offene Port ist ein Haertungsziel (siehe Teil IV).")


if __name__ == "__main__":
    main()

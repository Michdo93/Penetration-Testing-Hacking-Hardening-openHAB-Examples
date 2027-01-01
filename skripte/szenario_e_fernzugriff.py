"""Szenario E: Unsicherer Fernzugriff ueber einen Reverse Proxy.

Prueft am eigenen Labor-Proxy drei typische Fehler: laeuft der Zugriff ueber HTTP
(kein TLS)? Ist ein administrativer Pfad (/rest/rules) ohne Anmeldung erreichbar?
Wird HTTP auf HTTPS umgeleitet? Vergleicht verwundbar vs. gehaertet. Geprueft wird
nur die in der .env eingetragene Labor-Adresse - kein Scannen fremder Hosts.
Nur im eigenen Labor an eigenen oder freigegebenen Systemen.
"""
import requests
from urllib.parse import urlparse

from _lab import banner, bestaetige, cfg


def pruefe(url):
    """Prueft Transport und einen Admin-Pfad an einem Proxy."""
    schema = urlparse(url).scheme
    print(f"\n  Proxy: {url}")
    print("   - Transport:",
          "HTTP (unverschluesselt!)" if schema == "http" else "HTTPS")
    try:
        r = requests.get(f"{url}/rest/rules", timeout=5, verify=False,
                         allow_redirects=False)
    except requests.RequestException as fehler:
        print("   - /rest/rules: keine Antwort:", fehler)
        return
    if r.status_code == 200:
        print("   - /rest/rules ohne Anmeldung: ERREICHBAR (200) - Admin-Pfad offen!")
    elif r.status_code in (301, 302, 307, 308):
        print(f"   - /rest/rules: Umleitung ({r.status_code}) -> HTTPS erzwungen")
    else:
        print(f"   - /rest/rules ohne Anmeldung: abgewiesen ({r.status_code})")


def main():
    banner("Szenario E - Reverse-Proxy-Fehlkonfiguration pruefen")
    vuln = cfg("OH_URL_VULN", "http://10.42.0.10:8080")
    hard = cfg("OH_URL_HARD", "https://10.42.0.11")
    bestaetige(f"{vuln} (verwundbar) / {hard} (gehaertet)")
    requests.packages.urllib3.disable_warnings()  # Labor-Zertifikate selbstsigniert

    pruefe(vuln)
    pruefe(hard)
    print("\nVerwundbar: HTTP und offener /rest/rules. Gehaertet: HTTPS-Zwang,")
    print("/rest/rules nur intern und auth_basic vor openHAB (siehe netz/).")


if __name__ == "__main__":
    main()

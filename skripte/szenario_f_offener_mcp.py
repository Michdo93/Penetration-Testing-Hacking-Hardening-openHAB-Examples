"""Szenario F: Der offene MCP-Server.

Zeigt, dass ein ohne Authentifizierung im Netz stehender MCP-Server seine Werkzeuge
auflistet und (hier nur lesend) benutzen laesst - ein Generalschluessel fuers ganze
System. Das Skript fragt die Tool-Liste ab und ruft hoechstens ein LESENDES Tool
(get_items) auf; veraendernde Tools (create/delete/send ...) werden bewusst NICHT
aufgerufen - es geht nur um den Nachweis der Offenheit. Geprueft wird ausschliesslich
der in der .env eingetragene Laborhost. Nur im eigenen Labor an eigenen oder
freigegebenen Systemen.

Hinweis: Das Buch bildet den MCP-Server vereinfacht als HTTP-Endpunkt mit /tools und
/call ab. Echte MCP-Server koennen JSON-RPC ueber SSE/stdio nutzen; das Prinzip
(offen + weitreichendes Token = Generalschluessel) bleibt dasselbe.
"""
from urllib.parse import urlparse

import requests

from _lab import banner, bestaetige, cfg

MCP_PORT = 8787  # Beispielport aus dem Buch
VERAENDERND = ("create", "delete", "update", "send", "set", "remove")


def main():
    banner("Szenario F - offenen MCP-Server pruefen (nur lesend)")
    host = urlparse(cfg("OH_URL_VULN", "http://10.42.0.10:8080")).hostname or "10.42.0.10"
    basis = f"http://{host}:{MCP_PORT}"
    bestaetige(f"{basis} (MCP am Laborhost)")

    print("\n[1] Tool-Liste ohne Anmeldung abfragen:")
    try:
        tools = requests.get(f"{basis}/tools", timeout=5).json().get("tools", [])
    except requests.RequestException as fehler:
        print("    Kein offener MCP-Server erreichbar:", fehler)
        return
    namen = [t.get("name") for t in tools]
    print("    Angebotene Tools:", ", ".join(n for n in namen if n) or "(keine)")

    gefaehrlich = [n for n in namen if n and any(w in n for w in VERAENDERND)]
    if gefaehrlich:
        print("    Darunter VERAENDERNDE Tools:", ", ".join(gefaehrlich))
        print("    -> werden hier bewusst nicht aufgerufen (nur Nachweis der Offenheit).")

    print("\n[2] Ein LESENDES Tool beispielhaft aufrufen (get_items):")
    if "get_items" in namen:
        try:
            r = requests.post(f"{basis}/call",
                              json={"tool": "get_items", "arguments": {}}, timeout=5)
            anzahl = len(r.json()) if r.ok else "?"
            print(f"    get_items ohne Token -> HTTP {r.status_code}, {anzahl} Items")
        except requests.RequestException as fehler:
            print("    get_items nicht aufrufbar:", fehler)

    print("\nGegenprobe (gehaertet): Port zu (stdio/127.0.0.1), TLS+Auth davor,")
    print("und nur ein Least-Privilege-Token (siehe Buch, MCP-Haertung).")


if __name__ == "__main__":
    main()

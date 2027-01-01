# Penetration Testing, Hacking & Hardening openHAB — Begleitmaterial

Begleitmaterial zum Buch **„Penetration Testing, Hacking & Hardening openHAB —
Angriffsflächen erkennen, Szenarien verstehen und Smart-Home-Installationen
härten"** von Michael Christian Dörflinger.

Es enthält die Übungskonfiguration (Items, Things, Regeln, Sitemap), die
Netz-Konfigurationen (Mosquitto, nginx, Karaf) in einer verwundbaren und einer
gehärteten Fassung sowie die Python-Prüfskripte, mit denen die sechs Szenarien aus
Teil III des Buchs im Labor protokolliert wurden.

> ⚠️ **Nur im autorisierten, isolierten Labor verwenden (Authorized Testing Only).**
> Alle Skripte und Konfigurationen gehören ausschließlich in ein eigenes, vom
> Produktiv- und Hochschulnetz getrenntes Labornetz an **eigenen oder ausdrücklich
> freigegebenen** Systemen. Das unbefugte Eindringen in fremde Systeme und das Stören
> fremder Netze sind strafbar (u. a. §§ 202a–202c, 303a–303b StGB). Siehe Teil I des
> Buchs, Kapitel „Recht, Ethik und Authorized Testing".

## Voraussetzungen

- openHAB 5 im isolierten Labor (zwei Instanzen: verwundbar und gehärtet; siehe Buch,
  Kapitel „Das isolierte Sicherheitslabor")
- Ein Mosquitto-MQTT-Broker im Labor (verwundbar: anonym auf 1883; gehärtet: TLS+Auth
  auf 8883) sowie das MQTT-Binding in openHAB
- Python 3.10+ auf der Angreifer-Station (Kali, Parrot oder ein beliebiges Linux)
- Die Standardwerkzeuge aus dem Buch: `nmap`, `curl`, `ss`, `mosquitto_pub`/`mosquitto_sub`

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # und anpassen
```

## Zugangsdaten und Konfiguration

Alle Skripte lesen Adresse und Token aus Umgebungsvariablen (Datei `.env`), niemals
aus dem Quelltext. Trage in `.env` die Labor-Adressen und ein API-Token ein. Die
Datei `.env` ist in `.gitignore` ausgenommen und gehört nie in ein Repository.

```
OH_URL_VULN=http://10.42.0.10:8080     # verwundbares openHAB
OH_URL_HARD=https://10.42.0.11         # gehärtetes openHAB (hinter Reverse Proxy)
OH_TOKEN=oh.labor.xxxxxxxxxxxxxxxxxxxx  # API-Token (nur fürs Labor)
MQTT_HOST=10.42.0.10
MQTT_PORT=1883
LAB_BESTAETIGT=nein                     # auf "ja" setzen, um die Laborschranke zu loesen
```

Jedes Skript zeigt vor dem Lauf ein Banner und verlangt die Bestätigung, dass das Ziel
ein eigenes Laborsystem ist (`LAB_BESTAETIGT=ja` oder interaktive Rückfrage).

## Inhalt

| Szenario (Buch, Teil III) | Skript | Konfiguration |
| --- | --- | --- |
| Erkundung (Teil II)            | `skripte/recon.py`                            | — |
| A Zustandsmanipulation         | `skripte/szenario_a_zustandsmanipulation.py`  | `openhab-conf/` |
| B Sensor-Spoofing (einfach)    | `skripte/szenario_b_spoofing.py`              | `openhab-conf/rules/rauchalarm.js` |
| B Gerät fälschen (vertieft)    | `skripte/szenario_b_fake_device.py`           | `openhab-conf/things/lab.things` |
| C State-Flooding (Messung)     | `skripte/szenario_c_last_messung.py`          | `openhab-conf/` |
| C Fake-Gerät als Lastquelle    | `skripte/szenario_c_fake_device_flooding.py`  | `openhab-conf/things/lab.things` |
| D Von der Regel zum Host       | `skripte/szenario_d_regel_kontext.py`         | `openhab-conf/rules/demo_kontext.js` |
| E Unsicherer Fernzugriff       | `skripte/szenario_e_fernzugriff.py`           | `netz/nginx-openhab-*.conf` |
| F Offener MCP-Server           | `skripte/szenario_f_offener_mcp.py`           | `netz/` (stdio/127.0.0.1) |
| Monitoring (Teil IV)           | `skripte/monitoring_flooding_detektor.py`     | — |

Gemeinsam genutzt: `skripte/_lab.py` (Banner, Laborschranke, `.env`-Laden) und
`skripte/fakedevice.py` (ein wiederverwendbares Fake-Gerät: Homie-Selbstanmeldung
und Veröffentlichen auf den echten Geräte-Topics).

### openhab-conf/
Die Übungskonfiguration, die beiden openHAB-Instanzen gemeinsam zugrunde liegt:
`items/lab.items` (Aktoren virtuell, Sensoren in der verwundbaren Fassung über MQTT
angebunden), `things/lab.things` (die MQTT-Anbindung der Sensoren — genau die Topics,
die ein Fake-Gerät übernimmt), die Regeln in `rules/` (inkl. der gehärteten Fassung
mit Plausibilitätsprüfung) und `sitemaps/lab.sitemap`. Alle Bezeichner beginnen mit `LAB_`.

### netz/
Die Netz-Konfigurationen jeweils in verwundbarer und gehärteter Fassung: Mosquitto,
der nginx-Reverse-Proxy vor openHAB und die auf localhost gebundene Karaf-Konsole.

### skripte/
Die Python-Prüfskripte. Sie verwenden ausschließlich veröffentlichte Bibliotheken
(`python-openhab-rest-client`, `paho-mqtt`, `requests`) und die im Buch genannten
Standardwerkzeuge. Sie sind bewusst auf das Sichtbarmachen eines Mechanismus
beschränkt — gedeckelt (Szenario C), lesend (Szenario F) und auf das eigene Labor
bezogen (Ziel nur aus `.env`, Laborschranke) — und sind keine einsatzfertigen
Angriffswerkzeuge gegen fremde Systeme.

## Zum Buch

Das Buch erscheint über Amazon KDP, epubli und tredition. Es führt von den Grundlagen
und dem Laboraufbau über die Angriffsflächen und sechs durchgespielte Szenarien bis zur
Härtung und zur Angriffserkennung — und zeigt, wie man beides in der Lehre einsetzt.

## Unterstützung

Wenn dir dieses Material hilft, freue ich mich über einen Kaffee:
☕ https://buymeacoffee.com/Michdo93

## Lizenz

MIT-Lizenz, siehe [LICENSE](LICENSE).

"""Wiederverwendbares Fake-Geraet fuer die Laborszenarien B und C.

Ein Fake-Geraet verbindet sich mit dem Labor-MQTT-Broker und gibt sich gegenueber
openHAB als echtes Geraet aus: Es veroeffentlicht auf denselben Topics wie das echte
Geraet und kann sich zusaetzlich per Homie-Discovery selbst anmelden, sodass openHAB
es automatisch in die Inbox aufnimmt. Das zeigt, dass ein offener Broker die Identitaet
eines Geraets nicht pruefen kann - Topic-Zugehoerigkeit gilt als Identitaet.

Nur im eigenen, isolierten Labor an eigenen oder freigegebenen Systemen verwenden.
"""
import time

import paho.mqtt.client as mqtt

from _lab import cfg


class FakeDevice:
    """Ein vorgetaeuschtes MQTT-Geraet am Labor-Broker."""

    def __init__(self, geraete_id="fake-sensor", name="Fake Sensor"):
        self.geraete_id = geraete_id
        self.name = name
        self.host = cfg("MQTT_HOST", "10.42.0.10")
        self.port = int(cfg("MQTT_PORT", "1883"))
        self.client = mqtt.Client(client_id=geraete_id)
        benutzer = cfg("MQTT_USER", "")
        if benutzer:
            self.client.username_pw_set(benutzer, cfg("MQTT_PASS", ""))
        # Last Will: wie ein echtes Geraet meldet sich auch das Fake sauber ab.
        self.client.will_set(f"homie/{geraete_id}/$state", "lost", retain=True)

    def verbinden(self):
        """Baut die Verbindung zum Labor-Broker auf."""
        self.client.connect(self.host, self.port, keepalive=15)
        self.client.loop_start()
        return self

    def trennen(self):
        """Meldet das Geraet ab und trennt die Verbindung."""
        self.pub(f"homie/{self.geraete_id}/$state", "disconnected")
        self.client.loop_stop()
        self.client.disconnect()

    def pub(self, topic, payload, retain=True, qos=0):
        """Veroeffentlicht eine Nachricht (Standard: retained, wie echte Geraete)."""
        self.client.publish(topic, str(payload), qos=qos, retain=retain)

    def homie_anmelden(self, eigenschaften):
        """Meldet das Geraet per Homie-4-Discovery bei openHAB an.

        'eigenschaften' ist eine Liste von (id, datentyp)-Paaren, etwa
        [("rauch", "boolean"), ("temperatur", "float")]. openHAB nimmt das Geraet
        dadurch automatisch in die Inbox auf - ganz ohne dass es je ein echtes war.
        """
        basis = f"homie/{self.geraete_id}"
        self.pub(f"{basis}/$homie", "4.0.0")
        self.pub(f"{basis}/$name", self.name)
        self.pub(f"{basis}/$state", "ready")
        self.pub(f"{basis}/$nodes", "sensor")
        self.pub(f"{basis}/sensor/$name", "Sensor")
        self.pub(f"{basis}/sensor/$properties", ",".join(i for i, _ in eigenschaften))
        for pid, datentyp in eigenschaften:
            self.pub(f"{basis}/sensor/{pid}/$name", pid)
            self.pub(f"{basis}/sensor/{pid}/$datatype", datentyp)
            self.pub(f"{basis}/sensor/{pid}/$settable", "false")
        time.sleep(1)  # openHAB kurz Zeit geben, das Geraet aufzunehmen

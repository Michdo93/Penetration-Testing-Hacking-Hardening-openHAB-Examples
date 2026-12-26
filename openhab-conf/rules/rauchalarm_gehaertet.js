// Gehaertete Fassung (Szenario B, Gegenprobe): Plausibilitaetspruefung.
// Der Alarm wird nur ausgeloest, wenn der Serverraum nicht gerade einen
// physikalisch unmoeglichen Temperatursprung gemeldet hat. Verteidigung in
// der Tiefe - zusaetzlich zu TLS/Auth auf dem MQTT-Broker (siehe netz/).
rules.JSRule({
  name: "Rauchalarm (gehaertet)",
  triggers: [triggers.ItemStateChangeTrigger("LAB_Rauch_Kueche", undefined, "ON")],
  execute: () => {
    const temp = parseFloat(items.getItem("LAB_Temp_Server").state);
    // Grobe Plausibilitaet: ein Serverraum zwischen 0 und 60 Grad ist moeglich.
    if (isNaN(temp) || temp < 0 || temp > 60) {
      items.getItem("LAB_Meldung").postUpdate("Unplausibler Sensorwert - verworfen");
      return;
    }
    items.getItem("LAB_Alarm").sendCommand("ON");
    items.getItem("LAB_Meldung").postUpdate("Rauch in der Kueche!");
  }
});

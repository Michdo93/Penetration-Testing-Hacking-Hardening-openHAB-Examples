// Verwundbare Fassung (Szenario B): reagiert ungeprueft auf den Rauchmelder.
// Ein gefaelschter MQTT-Wert loest denselben Alarm aus wie ein echter.
rules.JSRule({
  name: "Rauchalarm",
  triggers: [triggers.ItemStateChangeTrigger("LAB_Rauch_Kueche", undefined, "ON")],
  execute: () => {
    items.getItem("LAB_Alarm").sendCommand("ON");
    items.getItem("LAB_Meldung").postUpdate("Rauch in der Kueche!");
  }
});

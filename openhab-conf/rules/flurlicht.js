// Harmlose Beispielregel: schaltet das Flurlicht bei Bewegung ein.
// Zeigt, wie eine Regel aufgebaut ist (Trigger -> Aktion), ohne Gefahr.
rules.JSRule({
  name: "Flurlicht bei Bewegung",
  triggers: [triggers.ItemStateChangeTrigger("LAB_Bewegung_Flur", undefined, "ON")],
  execute: () => {
    items.getItem("LAB_Licht_Flur").sendCommand("ON");
  }
});

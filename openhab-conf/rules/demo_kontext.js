// Demonstrationsregel (Szenario D): zeigt nur, IN WESSEN KONTEXT Regelcode
// laeuft - mit dem harmlosen Befehl "id". KEINE Rechteausweitung.
// Auf dem gehaerteten System ist executeCommandLine auf eine Whitelist
// beschraenkt, sodass "id" gar nicht erst ausgefuehrt wird (siehe Buch).
rules.JSRule({
  name: "demo-kontext",
  triggers: [triggers.ItemStateChangeTrigger("LAB_Trigger", undefined, "ON")],
  execute: () => {
    const out = actions.Exec.executeCommandLine(time.Duration.ofSeconds(5), "id");
    items.getItem("LAB_Meldung").postUpdate(out);
  }
});

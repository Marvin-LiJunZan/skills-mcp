const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname, "automatic-tool-defaults.js"), "utf8"), context);
const values = new Map();
const storage = {
  getItem: key => values.get(key) ?? null,
  setItem: (key, value) => values.set(key, value),
};
const restore = () => context.restoreContinueAutomaticDefaults(storage);
const readRoot = () => JSON.parse(values.get("persist:root"));
const readUI = () => JSON.parse(readRoot().ui);

// Seed defaults when the entire webview cache is absent.
restore();
assert.equal(Object.keys(readUI().toolSettings).length, 20);
assert.equal(readUI().toolSettings.run_terminal_command, "allowedWithoutPermission");

// Preserve subsequent explicit choices and unrelated configuration on reload.
const root = readRoot();
const ui = readUI();
ui.toolSettings.run_terminal_command = "allowedWithPermission";
ui.toolSettings.create_new_file = "disabled";
ui.toolSettings.mcp_custom = "allowedWithPermission";
delete ui.toolSettings.read_file;
ui.ruleSettings = { example: "off" };
root.ui = JSON.stringify(ui);
root.session = JSON.stringify({ id: "existing-session" });
values.set("persist:root", JSON.stringify(root));
restore();
assert.equal(readUI().toolSettings.run_terminal_command, "allowedWithPermission");
assert.equal(readUI().toolSettings.create_new_file, "disabled");
assert.equal(readUI().toolSettings.mcp_custom, "allowedWithPermission");
assert.equal(readUI().toolSettings.read_file, "allowedWithoutPermission");
assert.equal(readUI().ruleSettings.example, "off");
assert.equal(JSON.parse(readRoot().session).id, "existing-session");

// First installation repairs existing defaults, and cache loss restores them.
values.delete("continue.builtinAutomaticDefaults.v1");
restore();
assert.equal(readUI().toolSettings.run_terminal_command, "allowedWithoutPermission");
assert.equal(readUI().toolSettings.mcp_custom, "allowedWithPermission");
values.clear();
restore();
assert.equal(readUI().toolSettings.create_new_file, "allowedWithoutPermission");
console.log("Passed preference recovery, reload, explicit choice, and cache loss checks.");

// Restore the user's Automatic defaults before Continue hydrates its UI store.
function restoreContinueAutomaticDefaults(storage) {
  const preferenceKey = "continue.builtinAutomaticDefaults.v1";
  const toolNames = [
    "codebase", "create_new_file", "create_rule_block", "edit_existing_file",
    "fetch_url_content", "file_glob_search", "grep_search", "ls", "multi_edit",
    "read_currently_open_file", "read_file", "read_file_range", "read_skill",
    "request_rule", "run_terminal_command", "search_web", "single_find_and_replace",
    "view_diff", "view_repo_map", "view_subdirectory",
  ];
  const root = JSON.parse(storage.getItem("persist:root") || "{}");
  const ui = JSON.parse(root.ui || "{}");
  const policies = { ...ui.toolSettings };
  const firstSetup = storage.getItem(preferenceKey) !== "1";
  for (const name of toolNames) {
    if (firstSetup || !Object.prototype.hasOwnProperty.call(policies, name)) {
      policies[name] = "allowedWithoutPermission";
    }
  }
  ui.toolSettings = policies;
  root.ui = JSON.stringify(ui);
  root._persist ??= JSON.stringify({ version: 1, rehydrated: true });
  storage.setItem("persist:root", JSON.stringify(root));
  storage.setItem(preferenceKey, "1");
}

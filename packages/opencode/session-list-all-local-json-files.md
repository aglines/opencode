# List local JSON files

**Session ID:** ses_2acd73f58ffeLvqqId3DgV5qv6
**Created:** 4/3/2026, 1:44:32 PM
**Updated:** 4/3/2026, 1:44:43 PM

---

## User

list for me all the local json files in the current folder

---

## Assistant (Build · claude-opus-4-6 · 3.3s)



Let's DO THIS!

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*.json",
  "path": "/home/ad/code/opencode/packages/opencode"
}
```

**Output:**
```
/home/ad/code/opencode/packages/opencode/tsconfig.json
/home/ad/code/opencode/packages/opencode/test/tool/fixtures/models-api.json
/home/ad/code/opencode/packages/opencode/test/fixture/skills/index.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/cursor.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/aura.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/catppuccin-frappe.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/one-dark.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/material.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/lucent-orng.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/flexoki.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/vesper.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/orng.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/cobalt2.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/ayu.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/synthwave84.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/matrix.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/opencode.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/monokai.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/catppuccin-macchiato.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/zenburn.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/vercel.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/osaka-jade.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/mercury.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/gruvbox.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/nord.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/rosepine.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/everforest.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/nightowl.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/kanagawa.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/palenight.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/catppuccin.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/dracula.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/carbonfox.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/tokyonight.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/github.json
/home/ad/code/opencode/packages/opencode/src/cli/cmd/tui/context/theme/solarized.json
/home/ad/code/opencode/packages/opencode/package.json
/home/ad/code/opencode/packages/opencode/migration/20260225215848_workspace/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260312043431_session_message_cursor/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260213144116_wakeful_the_professor/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260303231226_add_workspace_fields/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260309230000_move_org_to_state/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260227213759_add_session_workspace_id/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260228203230_blue_harpoon/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260127222353_familiar_lady_ursula/snapshot.json
/home/ad/code/opencode/packages/opencode/migration/20260211171708_add_project_commands/snapshot.json
```

---

## Assistant (Build · claude-opus-4-6 · 7.3s)

Here are all the JSON files in the current folder, sir:

**Root level:**
- `package.json`
- `tsconfig.json`

**Theme files** (`src/cli/cmd/tui/context/theme/`):
- 33 theme files (aura, ayu, carbonfox, catppuccin, cobalt2, cursor, dracula, everforest, flexoki, github, gruvbox, kanagawa, lucent-orng, material, matrix, mercury, monokai, nightowl, nord, one-dark, opencode, orng, osaka-jade, palenight, rosepine, solarized, synthwave84, tokyonight, vercel, vesper, zenburn, and catppuccin variants)

**Migration snapshots** (`migration/`):
- 8 `snapshot.json` files across various migration directories

**Test fixtures** (`test/`):
- `test/tool/fixtures/models-api.json`
- `test/fixture/skills/index.json`

**45 JSON files total.**

---


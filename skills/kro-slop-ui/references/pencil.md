# Pencil (.pen) designs — read-only path

Pencil `.pen` files are encrypted: never read or grep them as files; use only the Pencil MCP tools (`mcp__pencil__*` in Claude Code, the `pencil` server in Codex).

## Hard rules

- **Read only.** Allowed in `execute`: `Get`, `GetVariables`, `Print`, `TakeScreenshot`, `Export` (writes files outside the .pen — into the run dir only). Never `Insert/Copy/Update/Replace/Move/Delete/SetVariables/Generate`, never `save`, never `browser` `import-to-canvas` / `screenshot-to-canvas`. Two writers with different format versions have corrupted .pen files before.
- If Pencil is not connected (`failed to connect to running Pencil app`), stop and ask the user to open the file in the Pencil desktop app; after a Pencil update the MCP may need `/mcp` → pencil → Reconnect. Do not fall back to an old screenshot or a description.
- `uri` for every call: `file://<absolute path to .pen>`. The file must be the active editor (`get_app_state` shows it).

## Steps

1. Pencil `get_app_state` — confirm the file is open; it lists top-level nodes. The full `execute` API is in Pencil `read_skill({path: "execute.md"})` if you need more than the snippets below.
2. **List screens** (top-level frames are depth 0):
   ```js
   Get(document,(n,c)=>{Print(n.id,"|",n.name,"|",Math.round(c.bounds.width)+"x"+Math.round(c.bounds.height));c.skipChildren()})
   ```
   Pick frames: the user's named frames → else the selection → else 4–6 representative screens (main, a list, a detail, an empty/first-run, a dark variant if any). Skip component libraries and archives for scoring; use a tokens frame only as a source of facts. Say which frames you assessed and that the rest were not.
3. **Export** renders and HTML into the run dir:
   ```js
   const ids=[...];const out="<run dir>";Export(ids,"png",out+"/shots",{scale:1});Export(ids,"html-css",out+"/export/screens.html")
   ```
   Look at every `shots/<id>.png`, then write `visual.md` (SKILL.md step 2) before steps 4–5.
4. **Design facts** (one call):
   ```js
   const ids=[...];const f={},sz={},r={},fx={},fl={};const inc=(o,k)=>{o[k]=(o[k]||0)+1};for(const id of ids){Get(id,n=>{if(n.type==="text"){inc(f,n.fontFamily+" "+(n.fontWeight||""));inc(sz,n.fontSize)}if(n.cornerRadius!==undefined)inc(r,JSON.stringify(n.cornerRadius));if(n.effect)inc(fx,JSON.stringify(n.effect).slice(0,120));const v=n.fill;if(v)inc(fl,typeof v==="string"?v:JSON.stringify(v).slice(0,80))},{resolveVariables:true,resolveInstances:true})}Print("fonts",f);Print("sizes",sz);Print("radii",r);Print("effects",fx);Print("fills",Object.entries(fl).sort((a,b)=>b[1]-a[1]).slice(0,25));const V=GetVariables();Print(Object.keys(V.variables||{}).length,"variables; themes",V.themes)
   ```
   Use the data to confirm or reject what the eye saw: one radius + one shadow everywhere (A14) vs many values; Inter/Geist/Space Grotesk vs a deliberate font (A17, U3); gradient fills on text (A02); violet fills (A03); blur effects (A05); many 10–11 px texts (craft). A "gradient" may be a hard-stop line trick — check before counting it.
5. **Detector on the export** — render it as a page at phone width (or the frames' width):
   ```bash
   impeccable detect --json --no-config "file://<run dir>/export/screens.html" --viewport 390x844 > <run>/detect-390.json
   ```
   Text for the copy review (C family) from the same export:
   ```bash
   python3 <skill-dir>/scripts/copy_scan.py <run> --url "file://<run dir>/export/screens.html"
   ```
   Writes `copy.md` and `copy.json` as for URLs. Read `copy.md` in the visual pass; if the export has no live text (text drawn as images), read it from the renders.

   Then `summarize.py <run>` works as for URLs. Ignore a file-mode scan (`detect export/screens.html` without `file://`): it reads CSS without rendering and over-reports padding/leading.
6. Ремесло = kept detector quality rules + Q family from the renders. State that no live product, real copy or real states were checked.
7. If the same design is implemented and served (localhost or deployed), suggest a URL run too.

Note: Pencil's own generation guidance already tells its AI to avoid purple gradients, neon, glass and cream backgrounds, so Pencil-generated slop shows up less as the indigo wave and more as repetitive grids, everything boxed, uniform cards and empty copy (A07, A13, A14, C family).

Confidence: **Medium**.

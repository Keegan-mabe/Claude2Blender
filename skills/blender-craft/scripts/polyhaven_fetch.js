// polyhaven_fetch.js - download CC0 assets (glTF models, HDRIs, PBR textures) from Poly Haven, no Blender MCP needed.
// Node 18+. Poly Haven assets are CC0 (public domain); the API asks for a descriptive User-Agent.
//
//   node polyhaven_fetch.js --out <folder> --models clipboard,desk_lamp_arm_01 --hdris hospital_room_2 --textures painted_plaster_wall [--res 2k]
//   node polyhaven_fetch.js --search lab --type models          list matching asset ids (metadata only, downloads nothing)
//   node polyhaven_fetch.js --out <folder> --models wall_clock --dry-run     show what would be downloaded and the size
//
// Writes <out>/models/<id>/<id>.gltf (+ .bin and textures), <out>/hdris/<id>_<res>.hdr,
// <out>/textures/<id>/<id>_<Map>_<res>.<ext>, and <out>/MANIFEST.json listing every file with its source URL.
// Import in Blender: bpy.ops.import_scene.gltf(filepath=...). Existing files are kept, so it can be re-run.
const https = require("https"), fs = require("fs"), path = require("path");
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i < 0 ? d : (process.argv[i + 1] && !process.argv[i + 1].startsWith("--") ? process.argv[i + 1] : true); };
const list = (v) => (v && v !== true ? String(v).split(",").filter(Boolean) : []);
const OUT = arg("out"), RES = arg("res", "2k"), DRY = !!arg("dry-run");
const get = (url) => new Promise((res, rej) => https.get(url, { headers: { "User-Agent": "blender-craft-polyhaven-fetch/1.0" } }, (r) => {
  if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) return get(r.headers.location).then(res, rej);
  if (r.statusCode !== 200) return rej(new Error(url + " -> HTTP " + r.statusCode));
  const b = []; r.on("data", (c) => b.push(c)); r.on("end", () => res(Buffer.concat(b))); }).on("error", rej));
const manifest = []; let planned = 0;
async function save(url, file, size) {
  manifest.push({ file: path.relative(OUT, file).replace(/\\/g, "/"), url, bytes: size || 0 }); planned += size || 0;
  if (DRY) return;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  if (!fs.existsSync(file)) fs.writeFileSync(file, await get(url));
  manifest[manifest.length - 1].bytes = fs.statSync(file).size;
}
(async () => {
  if (arg("search")) {
    const type = arg("type", "all"), q = String(arg("search")).toLowerCase();
    const all = JSON.parse(await get("https://api.polyhaven.com/assets?t=" + type));
    const hits = Object.entries(all).filter(([id, a]) => (id + " " + (a.name || "") + " " + (a.tags || []).join(" ") + " " + (a.categories || []).join(" ")).toLowerCase().includes(q));
    for (const [id, a] of hits.slice(0, 60)) console.log(id.padEnd(34), (a.name || "").padEnd(32), (a.categories || []).join("/"));
    console.log(hits.length + " match(es)"); return;
  }
  if (!OUT) { console.error("need --out <folder> (or --search)"); process.exit(2); }
  for (const id of list(arg("models"))) {
    const d = JSON.parse(await get("https://api.polyhaven.com/files/" + id)); const g = (d.gltf[RES] || d.gltf["1k"]).gltf;
    await save(g.url, `${OUT}/models/${id}/${id}.gltf`, g.size);
    for (const k in g.include) await save(g.include[k].url, `${OUT}/models/${id}/${k}`, g.include[k].size);
    console.log("model", id);
  }
  for (const id of list(arg("hdris"))) {
    const d = JSON.parse(await get("https://api.polyhaven.com/files/" + id)); const e = d.hdri[RES].hdr;
    await save(e.url, `${OUT}/hdris/${id}_${RES}.hdr`, e.size); console.log("hdri", id);
  }
  for (const id of list(arg("textures"))) {
    const d = JSON.parse(await get("https://api.polyhaven.com/files/" + id));
    for (const m of ["Diffuse", "Rough", "nor_gl", "Displacement", "AO", "Metal"]) if (d[m] && d[m][RES]) {
      const e = d[m][RES].jpg || d[m][RES].png; await save(e.url, `${OUT}/textures/${id}/${id}_${m}_${RES}.${e.url.split(".").pop()}`, e.size);
    }
    console.log("texture", id);
  }
  if (!DRY) fs.writeFileSync(OUT + "/MANIFEST.json", JSON.stringify(manifest, null, 1));
  console.log((DRY ? "WOULD DOWNLOAD " : "DOWNLOADED ") + manifest.length + " files, " + (manifest.reduce((a, m) => a + m.bytes, 0) / 1e6).toFixed(1) + " MB");
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });

#!/usr/bin/env python3
"""CMS-IF v1.3.0 package validator.

Usage:
    python3 cmsif_validate.py <package-folder> [--schemas <schemas-folder>] [--lang en|pt|es]

Checks: schemas (Draft 2020-12, with formats), manifest paths, required files,
publisherId, unique IDs, cross-file references, organization cycles, grids and
blocks (including DEFAULT mode and the reserved PROGRAMMATIC block), block
coverage by playlists, positions, embedded media, subfolders and SHA-256 checksums.
Exits with code 0 when valid and 1 when there are errors.

Requirements: pip install jsonschema rfc3339-validator
"""
import argparse, hashlib, json, pathlib, re, sys

MESSAGES = {
    "deps": {"en": "Install the dependencies: pip install jsonschema rfc3339-validator",
             "pt": "Instale as dependências: pip install jsonschema rfc3339-validator",
             "es": "Instale las dependencias: pip install jsonschema rfc3339-validator"},
    "ERROR": {"en": "ERROR", "pt": "ERRO", "es": "ERROR"},
    "WARNING": {"en": "WARNING", "pt": "AVISO", "es": "ADVERTENCIA"},
    "INFO": {"en": "INFO", "pt": "INFO", "es": "INFO"},
    "not_utf8": {"en": "file is not UTF-8", "pt": "arquivo não está em UTF-8", "es": "el archivo no está en UTF-8"},
    "bad_json": {"en": "invalid JSON (line {line}, column {col}): {msg}",
                 "pt": "JSON inválido (linha {line}, coluna {col}): {msg}",
                 "es": "JSON inválido (línea {line}, columna {col}): {msg}"},
    "root": {"en": "(root)", "pt": "(raiz)", "es": "(raíz)"},
    "schema_at": {"en": "schema at {loc}: {msg}", "pt": "schema em {loc}: {msg}", "es": "schema en {loc}: {msg}"},
    "no_manifest": {"en": "not found at the package root", "pt": "não encontrado na raiz do pacote",
                    "es": "no encontrado en la raíz del paquete"},
    "bad_path": {"en": "path must be relative and stay inside the package",
                 "pt": "o caminho deve ser relativo e ficar dentro do pacote",
                 "es": "la ruta debe ser relativa y quedar dentro del paquete"},
    "missing_file": {"en": "file declared in the manifest does not exist",
                     "pt": "arquivo declarado no manifesto não existe",
                     "es": "el archivo declarado en el manifiesto no existe"},
    "checksum_mismatch": {"en": "SHA-256 checksum does not match the manifest",
                          "pt": "checksum SHA-256 não confere com o manifesto",
                          "es": "el checksum SHA-256 no coincide con el manifiesto"},
    "no_checksum": {"en": "no checksum for: {files}", "pt": "sem checksum para: {files}", "es": "sin checksum para: {files}"},
    "dup_id": {"en": "duplicate {field}: {value}", "pt": "{field} duplicado: {value}", "es": "{field} duplicado: {value}"},
    "bad_ref": {"en": "reference '{value}' does not exist in {target}",
                "pt": "referência '{value}' não existe em {target}",
                "es": "la referencia '{value}' no existe en {target}"},
    "bad_publisher": {"en": "publisherId '{value}' does not exist in organizations",
                      "pt": "publisherId '{value}' não existe em organizations",
                      "es": "publisherId '{value}' no existe en organizations"},
    "org_cycle": {"en": "hierarchy cycle involving '{value}'", "pt": "ciclo de hierarquia envolvendo '{value}'",
                  "es": "ciclo de jerarquía que involucra a '{value}'"},
    "media_missing": {"en": "embedded media '{uri}' not found in the package",
                      "pt": "mídia embutida '{uri}' não encontrada no pacote",
                      "es": "medio incluido '{uri}' no encontrado en el paquete"},
    "size_mismatch": {"en": "fileSize differs from the actual file size",
                      "pt": "fileSize diferente do tamanho real do arquivo",
                      "es": "fileSize distinto del tamaño real del archivo"},
    "media_checksum": {"en": "checksumSha256 does not match the media file",
                       "pt": "checksumSha256 não confere com a mídia",
                       "es": "checksumSha256 no coincide con el medio"},
    "dup_slot": {"en": "duplicate positions in slots", "pt": "posições duplicadas em slots",
                 "es": "posiciones duplicadas en slots"},
    "slot_gap": {"en": "slot positions are not consecutive starting at 1",
                 "pt": "posições de slots não são consecutivas a partir de 1",
                 "es": "las posiciones de slots no son consecutivas a partir de 1"},
    "requests": {"en": "grid '{grid}': {n} request(s) to the ad server per loop",
                 "pt": "grade '{grid}': {n} request(s) ao ad server por loop",
                 "es": "grilla '{grid}': {n} request(s) al ad server por loop"},
    "unused_grid": {"en": "grid '{grid}' is not associated with any screen",
                    "pt": "grade '{grid}' não está associada a nenhuma tela",
                    "es": "la grilla '{grid}' no está asociada a ninguna pantalla"},
    "default_grid": {"en": "gridMode default requires a single 'DEFAULT' grid with a single slot of the 'DEFAULT' block",
                     "pt": "gridMode default exige uma única grade 'DEFAULT' com um único slot do bloco 'DEFAULT'",
                     "es": "gridMode default exige una única grilla 'DEFAULT' con un único slot del bloque 'DEFAULT'"},
    "default_block": {"en": "gridMode default requires a single 'DEFAULT' block of type content",
                      "pt": "gridMode default exige um único bloco 'DEFAULT' do tipo content",
                      "es": "gridMode default exige un único bloque 'DEFAULT' de tipo content"},
    "tag_unused": {"en": "tag '{tag}' is not on any screen", "pt": "tag '{tag}' não está em nenhuma tela",
                   "es": "el tag '{tag}' no está en ninguna pantalla"},
    "outside_grid": {"en": "block '{block}' is not in the grid of {n} target screen(s), e.g.: {ex}",
                     "pt": "bloco '{block}' não existe na grade de {n} tela(s) alvo, ex.: {ex}",
                     "es": "el bloque '{block}' no está en la grilla de {n} pantalla(s) destino, p. ej.: {ex}"},
    "dup_items": {"en": "duplicate positions in items", "pt": "posições duplicadas em items",
                  "es": "posiciones duplicadas en items"},
    "dates": {"en": "validFrom is later than validUntil", "pt": "validFrom posterior a validUntil",
              "es": "validFrom posterior a validUntil"},
    "coverage_where": {"en": "coverage", "pt": "cobertura", "es": "cobertura"},
    "coverage": {"en": "{n} screen/content block combination(s) without an active playlist, e.g.: {ex}",
                 "pt": "{n} combinação(ões) tela/bloco de conteúdo sem playlist ativa, ex.: {ex}",
                 "es": "{n} combinación(es) pantalla/bloque de contenido sin playlist activa, p. ej.: {ex}"},
    "big_folder": {"en": "folder '{folder}' has {n} files; recommended up to {max}",
                   "pt": "pasta '{folder}' tem {n} arquivos; recomendado até {max}",
                   "es": "la carpeta '{folder}' tiene {n} archivos; se recomienda hasta {max}"},
    "VALID": {"en": "VALID", "pt": "VÁLIDO", "es": "VÁLIDO"},
    "INVALID": {"en": "INVALID", "pt": "INVÁLIDO", "es": "INVÁLIDO"},
    "result": {"en": "Result: {status} ({e} error(s), {w} warning(s))",
               "pt": "Resultado: {status} ({e} erro(s), {w} aviso(s))",
               "es": "Resultado: {status} ({e} error(es), {w} advertencia(s))"},
    "help": {"en": "Validates a CMS-IF v1.3.0 package", "pt": "Valida um pacote CMS-IF v1.3.0",
             "es": "Valida un paquete CMS-IF v1.3.0"},
}
LANG = "en"


def T(key, **kw):
    return MESSAGES[key].get(LANG, MESSAGES[key]["en"]).format(**kw)


try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:
    sys.exit(MESSAGES["deps"]["en"])

REQUIRED = ["organizations", "locations", "screens", "users", "tags", "assets", "grids", "blocks", "playlists"]
MAX_FILES_PER_FOLDER = 1000
DEFAULT_ID = "DEFAULT"
PROGRAMMATIC_ID = "PROGRAMMATIC"
OPTIONAL = ["inventory"]
ID_FIELD = {
    "organizations": "organizationId", "locations": "locationId", "screens": "screenId",
    "users": "userId", "tags": "tagId", "assets": "assetId",
    "grids": "gridId", "blocks": "blockId",
    "playlists": "playlistId", "inventory": "inventoryId",
}


class Report:
    def __init__(self):
        self.errors, self.warnings, self.infos = [], [], []

    def error(self, where, msg):
        self.errors.append(f"[{T('ERROR')}] {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"[{T('WARNING')}] {where}: {msg}")

    def info(self, where, msg):
        self.infos.append(f"[{T('INFO')}] {where}: {msg}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_relative(root, rel):
    """Resolves a relative path, ensuring it stays inside the package."""
    if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel) or "\\" in rel:
        return None
    p = (root / rel).resolve()
    try:
        p.relative_to(root.resolve())
    except ValueError:
        return None
    return p


def load_json(path, rep, where):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except UnicodeDecodeError:
        rep.error(where, T("not_utf8"))
    except json.JSONDecodeError as e:
        rep.error(where, T("bad_json", line=e.lineno, col=e.colno, msg=e.msg))
    return None


def schema_check(data, schema_path, rep, where):
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    v = Draft202012Validator(schema, format_checker=FormatChecker())
    errs = sorted(v.iter_errors(data), key=lambda e: list(e.absolute_path))
    for e in errs:
        loc = "/".join(str(p) for p in e.absolute_path) or T("root")
        rep.error(where, T("schema_at", loc=loc, msg=e.message))
    return not errs


def validate(pkg, schemas):
    rep = Report()
    pkg = pkg.resolve()
    man_path = pkg / "manifest.json"
    if not man_path.is_file():
        rep.error("manifest.json", T("no_manifest"))
        return rep
    manifest = load_json(man_path, rep, "manifest.json")
    if manifest is None or not schema_check(manifest, schemas / "manifest.schema.json", rep, "manifest.json"):
        return rep

    files = manifest["files"]
    data = {}
    for key in REQUIRED + OPTIONAL:
        rel = files.get(key)
        if rel is None:
            continue
        where = f"{key} ({rel})"
        path = safe_relative(pkg, rel)
        if path is None:
            rep.error(where, T("bad_path"))
            continue
        if not path.is_file():
            rep.error(where, T("missing_file"))
            continue
        content = load_json(path, rep, where)
        if content is None:
            continue
        if schema_check(content, schemas / f"{key}.schema.json", rep, where):
            data[key] = content
        expected = manifest.get("checksum", {}).get(key)
        if expected and sha256(path) != expected:
            rep.error(where, T("checksum_mismatch"))
    missing_cs = [k for k in files if files[k] and k not in manifest.get("checksum", {})]
    if missing_cs:
        rep.warn("manifest.json", T("no_checksum", files=", ".join(missing_cs)))

    if rep.errors:
        return rep  # reference checks require valid files

    # unique IDs per entity type
    ids = {}
    for key, rows in data.items():
        field = ID_FIELD[key]
        seen = set()
        for i, r in enumerate(rows):
            if r[field] in seen:
                rep.error(f"{key}[{i}]", T("dup_id", field=field, value=r[field]))
            seen.add(r[field])
        ids[key] = seen

    def ref(where, value, target):
        if value not in ids.get(target, set()):
            rep.error(where, T("bad_ref", value=value, target=target))

    if manifest["publisherId"] not in ids["organizations"]:
        rep.error("manifest.json", T("bad_publisher", value=manifest["publisherId"]))

    parents = {}
    for i, o in enumerate(data["organizations"]):
        p = o.get("parentOrganizationId")
        if p is not None:
            ref(f"organizations[{i}].parentOrganizationId", p, "organizations")
            parents[o["organizationId"]] = p
    for start in parents:
        seen, cur = set(), start
        while cur in parents:
            if cur in seen:
                rep.error("organizations", T("org_cycle", value=start))
                break
            seen.add(cur)
            cur = parents[cur]

    def refs_list(rows, key, field, target):
        for i, r in enumerate(rows):
            for v in r.get(field, []) or []:
                ref(f"{key}[{i}].{field}", v, target)

    for i, l in enumerate(data["locations"]):
        ref(f"locations[{i}].organizationId", l["organizationId"], "organizations")
    refs_list(data["locations"], "locations", "tagIds", "tags")
    for i, s in enumerate(data["screens"]):
        ref(f"screens[{i}].locationId", s["locationId"], "locations")
    refs_list(data["screens"], "screens", "tagIds", "tags")
    for i, u in enumerate(data["users"]):
        ref(f"users[{i}].organizationId", u["organizationId"], "organizations")
    refs_list(data["users"], "users", "locationIds", "locations")
    refs_list(data["users"], "users", "screenIds", "screens")

    for i, a in enumerate(data["assets"]):
        ref(f"assets[{i}].organizationId", a["organizationId"], "organizations")
        if a["storage"] == "package":
            path = safe_relative(pkg, a["uri"])
            if path is None or not path.is_file():
                rep.error(f"assets[{i}]", T("media_missing", uri=a["uri"]))
            else:
                if path.stat().st_size != a["fileSize"]:
                    rep.error(f"assets[{i}]", T("size_mismatch"))
                if a.get("checksumSha256") and sha256(path) != a["checksumSha256"]:
                    rep.error(f"assets[{i}]", T("media_checksum"))
    refs_list(data["assets"], "assets", "tagIds", "tags")

    # grids and blocks
    for i, b in enumerate(data["blocks"]):
        ref(f"blocks[{i}].organizationId", b["organizationId"], "organizations")
    block_type = {b["blockId"]: b["blockType"] for b in data["blocks"]}
    grid_blocks = {}
    for i, g in enumerate(data["grids"]):
        ref(f"grids[{i}].organizationId", g["organizationId"], "organizations")
        pos = [s_["position"] for s_ in g["slots"]]
        if len(pos) != len(set(pos)):
            rep.error(f"grids[{i}]", T("dup_slot"))
        elif sorted(pos) != list(range(1, len(pos) + 1)):
            rep.warn(f"grids[{i}]", T("slot_gap"))
        for j, sl in enumerate(g["slots"]):
            ref(f"grids[{i}].slots[{j}].blockId", sl["blockId"], "blocks")
        grid_blocks[g["gridId"]] = {sl["blockId"] for sl in g["slots"]}
        n_req = sum(1 for sl in g["slots"] if sl["blockId"] == PROGRAMMATIC_ID)
        if n_req:
            rep.info(f"grids[{i}]", T("requests", grid=g["gridId"], n=n_req))
    used_grids = set()
    for i, s_ in enumerate(data["screens"]):
        ref(f"screens[{i}].gridId", s_["gridId"], "grids")
        used_grids.add(s_["gridId"])
    for gid in ids["grids"] - used_grids:
        rep.warn("grids", T("unused_grid", grid=gid))

    if manifest["gridMode"] == "default":
        g = [x for x in data["grids"]]
        b = [x for x in data["blocks"]]
        if len(g) != 1 or g[0]["gridId"] != DEFAULT_ID or [x["blockId"] for x in g[0]["slots"]] != [DEFAULT_ID]:
            rep.error("grids", T("default_grid"))
        if len(b) != 1 or b[0]["blockId"] != DEFAULT_ID or b[0]["blockType"] != "content":
            rep.error("blocks", T("default_block"))

    # playlists: block and target (screens and/or screen tags)
    screens_by_tag = {}
    for s_ in data["screens"]:
        for t in s_.get("tagIds", []) or []:
            screens_by_tag.setdefault(t, set()).add(s_["screenId"])
    grid_of = {s_["screenId"]: s_["gridId"] for s_ in data["screens"]}
    covered = {}  # (screenId, blockId)
    for i, p in enumerate(data["playlists"]):
        where = f"playlists[{i}]"
        ref(f"{where}.blockId", p["blockId"], "blocks")
        for f_, tgt in (("screenIds", "screens"), ("screenTagIds", "tags")):
            for v in p.get(f_, []) or []:
                ref(f"{where}.{f_}", v, tgt)
        targets = set(p.get("screenIds", []) or [])
        for t in p.get("screenTagIds", []) or []:
            if t in ids["tags"] and t not in screens_by_tag:
                rep.warn(f"{where}.screenTagIds", T("tag_unused", tag=t))
            targets |= screens_by_tag.get(t, set())
        outside = [sid for sid in targets if sid in grid_of and p["blockId"] not in grid_blocks.get(grid_of[sid], set())]
        if outside:
            rep.warn(where, T("outside_grid", block=p["blockId"], n=len(outside), ex=sorted(outside)[:3]))
        if p["status"] == "active":
            for sid in targets:
                covered[(sid, p["blockId"])] = True
        positions = []
        for j, it in enumerate(p["items"]):
            ref(f"{where}.items[{j}].assetId", it["assetId"], "assets")
            positions.append(it["position"])
        if len(positions) != len(set(positions)):
            rep.error(where, T("dup_items"))
        if p.get("validFrom") and p.get("validUntil") and p["validFrom"] > p["validUntil"]:
            rep.warn(where, T("dates"))

    gaps = [(sid, bid) for sid, gid in grid_of.items() for bid in sorted(grid_blocks.get(gid, set()))
            if block_type.get(bid) == "content" and (sid, bid) not in covered]
    if gaps:
        rep.warn(T("coverage_where"), T("coverage", n=len(gaps), ex=gaps[:3]))

    # media subfolders
    media_root = pkg / "media"
    if media_root.is_dir():
        for d in [media_root, *[x for x in media_root.rglob("*") if x.is_dir()]]:
            n = sum(1 for x in d.iterdir() if x.is_file())
            if n > MAX_FILES_PER_FOLDER:
                rep.warn("media", T("big_folder", folder=d.relative_to(pkg), n=n, max=MAX_FILES_PER_FOLDER))

    for i, inv in enumerate(data.get("inventory", [])):
        ref(f"inventory[{i}].screenId", inv["screenId"], "screens")
    refs_list(data.get("inventory", []), "inventory", "tagIds", "tags")
    return rep


def main():
    global LANG
    here = pathlib.Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=MESSAGES["help"]["en"])
    ap.add_argument("package")
    ap.add_argument("--schemas", default=str(here.parent / "schemas"))
    ap.add_argument("--lang", choices=["en", "pt", "es"], default="en",
                    help="message language: en (default), pt or es")
    a = ap.parse_args()
    LANG = a.lang
    rep = validate(pathlib.Path(a.package), pathlib.Path(a.schemas))
    for line in rep.errors + rep.warnings + rep.infos:
        print(line)
    status = T("VALID") if not rep.errors else T("INVALID")
    print("\n" + T("result", status=status, e=len(rep.errors), w=len(rep.warnings)))
    sys.exit(0 if not rep.errors else 1)


if __name__ == "__main__":
    main()

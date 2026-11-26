"""Generates the CMS-IF v1.3.0 example packages (fictitious data) with real checksums.

Usage: python3 tools/build_examples.py [output_dir]

examples/native : CMS with grids and blocks (STANDARD grid "PADRAO" with 5 positions)
examples/default: CMS without the concept (DEFAULT grid with DEFAULT block)

Content values (names, addresses) are sample data in Portuguese; all field names
and enumerated values are in English, as required by the specification.
"""
import hashlib, json, pathlib, shutil, sys

BASE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "examples"
shutil.rmtree(BASE, ignore_errors=True)


def media_file(root, rel, label, size_rep):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((f"CMS-IF demo media placeholder: {label}\n").encode() * size_rep)
    return {"fileSize": p.stat().st_size, "checksumSha256": hashlib.sha256(p.read_bytes()).hexdigest()}


def write_package(root, files, grid_mode):
    checksum = {}
    for key, rows in files.items():
        p = root / f"{key}.json"
        p.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        checksum[key] = hashlib.sha256(p.read_bytes()).hexdigest()
    manifest = {"packageVersion": "1.3.0", "createdAt": "2026-11-26T10:00:00-03:00",
                "publisherId": "ORG-001", "gridMode": grid_mode,
                "files": {k: f"{k}.json" for k in files}, "checksum": checksum}
    (root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


ORGS = [
    {"organizationId": "ORG-001", "parentOrganizationId": None, "legalName": "Rede Exemplo S.A.",
     "tradeName": "Rede Exemplo", "country": "BR"},
    {"organizationId": "ORG-002", "parentOrganizationId": "ORG-001", "legalName": "Rede Exemplo Sul Ltda.",
     "country": "BR"},
]
LOCS = [
    {"locationId": "LOC-001", "organizationId": "ORG-001", "name": "Unidade Centro",
     "address": "Avenida Exemplo, 100", "city": "São Paulo", "state": "SP", "country": "BR",
     "postalCode": "01000-000", "latitude": -23.55052, "longitude": -46.633308, "tagIds": ["TAG-SP"]},
    {"locationId": "LOC-002", "organizationId": "ORG-002", "name": "Shopping Exemplo",
     "address": "Rua Demonstração, 200", "city": "Curitiba", "state": "PR", "country": "BR",
     "latitude": -25.4284, "longitude": -49.2733, "tagIds": ["TAG-PR"]},
]
TAGS = [
    {"tagId": "TAG-SP", "name": "Lojas SP", "description": "Telas das lojas de São Paulo", "category": "screen_group"},
    {"tagId": "TAG-PR", "name": "Lojas PR", "description": "Telas das lojas do Paraná", "category": "screen_group"},
    {"tagId": "TAG-INSTITUCIONAL", "name": "Institucional", "category": "content"},
]
USERS = [
    {"userId": "USR-001", "organizationId": "ORG-001", "name": "Operador Exemplo",
     "email": "operador@example.org", "role": "operator", "originalRole": "Programador de Conteúdo",
     "locationIds": ["LOC-001"], "active": True},
    {"userId": "USR-002", "organizationId": "ORG-002", "name": "Gestora Exemplo",
     "email": "gestora@example.org", "role": "admin", "originalRole": "Supervisor Regional", "active": True},
]


def screens(grid_a, grid_b):
    return [
        {"screenId": "SCR-001", "locationId": "LOC-001", "gridId": grid_a, "name": "Painel Fachada",
         "screenType": "led_panel", "orientation": "landscape", "resolutionWidth": 1920, "resolutionHeight": 1080,
         "width": 3.0, "height": 1.7, "unit": "m", "status": "active", "playerId": "PLY-001", "tagIds": ["TAG-SP"]},
        {"screenId": "SCR-002", "locationId": "LOC-001", "gridId": grid_a, "name": "Totem Entrada",
         "screenType": "totem", "orientation": "portrait", "resolutionWidth": 1080, "resolutionHeight": 1920,
         "width": 55, "height": 160, "unit": "cm", "status": "active", "tagIds": ["TAG-SP"]},
        {"screenId": "SCR-003", "locationId": "LOC-002", "gridId": grid_b, "name": "Tela Elevador Torre A",
         "screenType": "elevator_display", "orientation": "portrait", "resolutionWidth": 1080,
         "resolutionHeight": 1920, "width": 60, "height": 107, "unit": "cm", "status": "active",
         "tagIds": ["TAG-PR"], "x_vendorZone": "torre-a"},
    ]


def assets(root):
    specs = [
        ("AST-001", "ORG-001", "media/ORG-001/2026-11/break-1-vinheta.mp4", "video/mp4", 5),
        ("AST-002", "ORG-001", "media/ORG-001/2026-11/break-2-clima.mp4", "video/mp4", 10),
        ("AST-003", "ORG-001", "media/ORG-001/2026-11/oferta-loja-sp.mp4", "video/mp4", 15),
        ("AST-004", "ORG-002", "media/ORG-002/2026-11/oferta-loja-pr.mp4", "video/mp4", 15),
        ("AST-005", "ORG-001", "media/ORG-001/2026-10/institucional-fallback.mp4", "video/mp4", 15),
    ]
    out = []
    for aid, org, rel, mime, dur in specs:
        meta = media_file(root, rel, aid, 40)
        out.append({"assetId": aid, "organizationId": org, "fileName": rel.rsplit("/", 1)[1],
                    "mimeType": mime, "storage": "package", "uri": rel, "durationSeconds": dur,
                    "width": 1920, "height": 1080, **meta})
    out.append({"assetId": "AST-006", "organizationId": "ORG-002", "fileName": "institucional.png",
                "mimeType": "image/png", "fileSize": 512000, "storage": "external",
                "uri": "https://cdn.example.org/midia/ORG-002/institucional.png", "width": 1080, "height": 1920,
                "tagIds": ["TAG-INSTITUCIONAL"]})
    return out


INVENTORY = [
    {"inventoryId": "INV-001", "screenId": "SCR-001", "commercialName": "Painel Fachada, plano mensal",
     "loopDurationSeconds": 60, "spotDurationSeconds": 15, "basePrice": 15000, "currency": "BRL",
     "priceModel": "monthly"},
    {"inventoryId": "INV-002", "screenId": "SCR-003", "commercialName": "Elevadores Torre A",
     "loopDurationSeconds": 60, "spotDurationSeconds": 10},
]

# ---------- native: STANDARD grid "PADRAO" = BREAK 1, BREAK 2, LOCAL MEDIA, PROGRAMMATIC x2
root = BASE / "native"
root.mkdir(parents=True)
blocks = [
    {"blockId": "BLK-BREAK-1", "organizationId": "ORG-001", "name": "BREAK 1", "blockType": "content", "slotDurationSeconds": 5},
    {"blockId": "BLK-BREAK-2", "organizationId": "ORG-001", "name": "BREAK 2", "blockType": "content", "slotDurationSeconds": 10},
    {"blockId": "BLK-MIDIA-LOCAL", "organizationId": "ORG-001", "name": "MIDIA LOCAL", "blockType": "content", "slotDurationSeconds": 15},
    {"blockId": "PROGRAMMATIC", "organizationId": "ORG-001", "name": "PROGRAMMATIC", "blockType": "programmatic",
     "slotDurationSeconds": 15, "description": "Cada ocorrência na grade gera um request ao ad server da SSP"},
]
grids = [
    {"gridId": "GRD-PADRAO", "organizationId": "ORG-001", "name": "PADRÃO",
     "description": "Loop com break, mídia local e dois requests programáticos",
     "slots": [{"position": 1, "blockId": "BLK-BREAK-1"}, {"position": 2, "blockId": "BLK-BREAK-2"},
               {"position": 3, "blockId": "BLK-MIDIA-LOCAL"}, {"position": 4, "blockId": "PROGRAMMATIC"},
               {"position": 5, "blockId": "PROGRAMMATIC"}]},
    {"gridId": "GRD-ELEVADOR", "organizationId": "ORG-002", "name": "ELEVADOR",
     "slots": [{"position": 1, "blockId": "BLK-MIDIA-LOCAL"}, {"position": 2, "blockId": "PROGRAMMATIC"}]},
]
playlists = [
    {"playlistId": "PL-BREAK-1", "name": "Vinhetas", "blockId": "BLK-BREAK-1", "screenTagIds": ["TAG-SP"],
     "status": "active", "items": [{"assetId": "AST-001", "position": 1}]},
    {"playlistId": "PL-BREAK-2", "name": "Clima e utilidade", "blockId": "BLK-BREAK-2", "screenTagIds": ["TAG-SP"],
     "status": "active", "items": [{"assetId": "AST-002", "position": 1}]},
    {"playlistId": "PL-LOCAL-SP", "name": "Ofertas São Paulo", "blockId": "BLK-MIDIA-LOCAL", "screenTagIds": ["TAG-SP"],
     "status": "active", "validFrom": "2026-11-24T00:00:00-03:00", "validUntil": "2026-12-31T23:59:59-03:00",
     "items": [{"assetId": "AST-003", "position": 1, "durationSeconds": 15}]},
    {"playlistId": "PL-LOCAL-PR", "name": "Ofertas Paraná", "blockId": "BLK-MIDIA-LOCAL", "screenIds": ["SCR-003"],
     "status": "active", "items": [{"assetId": "AST-004", "position": 1}, {"assetId": "AST-006", "position": 2, "durationSeconds": 10}]}
]
write_package(root, {"organizations": ORGS, "locations": LOCS, "screens": screens("GRD-PADRAO", "GRD-ELEVADOR"),
                     "users": USERS, "tags": TAGS, "assets": assets(root), "grids": grids, "blocks": blocks,
                     "playlists": playlists, "inventory": INVENTORY}, "native")

# ---------- default: CMS without grids and blocks
root = BASE / "default"
root.mkdir(parents=True)
write_package(root, {
    "organizations": ORGS, "locations": LOCS, "screens": screens("DEFAULT", "DEFAULT"), "users": USERS,
    "tags": TAGS, "assets": assets(root),
    "grids": [{"gridId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT",
               "slots": [{"position": 1, "blockId": "DEFAULT"}]}],
    "blocks": [{"blockId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT", "blockType": "content"}],
    "playlists": [
        {"playlistId": "PL-SP", "name": "Playlist São Paulo", "blockId": "DEFAULT", "screenTagIds": ["TAG-SP"],
         "status": "active", "items": [{"assetId": "AST-001", "position": 1}, {"assetId": "AST-003", "position": 2}]},
        {"playlistId": "PL-PR", "name": "Playlist Paraná", "blockId": "DEFAULT", "screenIds": ["SCR-003"],
         "status": "active", "items": [{"assetId": "AST-004", "position": 1}, {"assetId": "AST-006", "position": 2}]},
    ],
}, "default")
print("examples generated in", BASE)

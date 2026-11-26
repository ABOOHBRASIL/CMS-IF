"""Generates the CMS-IF v1.3.0 schemas (JSON Schema Draft 2020-12). Usage: python3 tools/build_schemas.py [output_dir]"""
import json, pathlib, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "schemas"
import shutil; shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://cms-if.example/schema/1.3.0/"  # illustrative until the official $id URLs are defined
VERSION = "1.3.0"

ID = {"type": "string", "minLength": 1}
ID_LIST = {"type": "array", "items": ID, "uniqueItems": True}
EXT = {"^x_": {}}  # proprietary extensions: only with the x_ prefix
SHA = {"type": "string", "pattern": "^[a-f0-9]{64}$"}


def obj(required, props, **extra):
    o = {
        "type": "object",
        "required": required,
        "properties": props,
        "patternProperties": EXT,
        "additionalProperties": False,
    }
    o.update(extra)
    return o


def array_of(item):
    return {"type": "array", "items": item}


def write(name, title, body):
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "$id": BASE + name, "title": title}
    schema.update(body)
    (OUT / name).write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


FILE_KEYS = ["organizations", "locations", "screens", "users", "tags", "assets", "grids", "blocks", "playlists"]
REL_PATH = {"type": "string", "minLength": 1,
            "pattern": r"^(?!/)(?![A-Za-z]:)(?!.*(^|/)\.\.(/|$))[^\\]+$"}

write("manifest.schema.json", "CMS-IF Package Manifest", obj(
    ["packageVersion", "createdAt", "publisherId", "gridMode", "files"],
    {
        "packageVersion": {"type": "string", "const": VERSION},
        "gridMode": {"type": "string", "enum": ["native", "default"],
                     "description": "native: the source CMS has grids and blocks. default: the CMS lacks the concept and the package uses the DEFAULT grid with the DEFAULT block."},
        "createdAt": {"type": "string", "format": "date-time"},
        "publisherId": ID,
        "files": {
            "type": "object",
            "required": FILE_KEYS,
            "properties": {**{k: REL_PATH for k in FILE_KEYS},
                           "inventory": {"oneOf": [REL_PATH, {"type": "null"}]}},
            "additionalProperties": False,
        },
        "checksum": {
            "type": "object",
            "description": "Lowercase hexadecimal SHA-256 of the bytes of each file, as written. Keys match those of files. The manifest itself is not included.",
            "propertyNames": {"enum": FILE_KEYS + ["inventory"]},
            "additionalProperties": {**SHA, "pattern": "^[a-f0-9]{64}$"},
        },
    }))

write("organizations.schema.json", "CMS-IF Organizations", array_of(obj(
    ["organizationId", "legalName", "country"],
    {
        "organizationId": ID,
        "parentOrganizationId": {"type": ["string", "null"], "minLength": 1},
        "legalName": {"type": "string", "minLength": 1},
        "tradeName": {"type": "string"},
        "country": {"type": "string", "pattern": "^[A-Z]{2}$"},
    })))

write("locations.schema.json", "CMS-IF Physical Locations", array_of(obj(
    ["locationId", "organizationId", "name", "address", "city", "state", "country", "latitude", "longitude"],
    {
        "locationId": ID,
        "organizationId": ID,
        "name": {"type": "string", "minLength": 1},
        "address": {"type": "string", "minLength": 1},
        "city": {"type": "string", "minLength": 1},
        "state": {"type": "string", "minLength": 1},
        "country": {"type": "string", "pattern": "^[A-Z]{2}$"},
        "postalCode": {"type": "string"},
        "latitude": {"type": "number", "minimum": -90, "maximum": 90},
        "longitude": {"type": "number", "minimum": -180, "maximum": 180},
        "tagIds": ID_LIST,
    })))

SCREEN_TYPES = ["led_panel", "lcd_display", "totem", "video_wall", "kiosk_display",
                "outdoor_billboard", "elevator_display", "menu_board", "wayfinding", "other"]
write("screens.schema.json", "CMS-IF Physical Digital Signage Screens", array_of(obj(
    ["screenId", "locationId", "gridId", "name", "screenType", "status", "width", "height", "unit"],
    {
        "screenId": ID,
        "locationId": ID,
        "gridId": {**ID, "description": "Fixed grid of the screen; defines the main playlist of the device."},
        "name": {"type": "string", "minLength": 1},
        "screenType": {"type": "string", "enum": SCREEN_TYPES},
        "screenTypeDescription": {"type": "string", "minLength": 1},
        "orientation": {"type": "string", "enum": ["landscape", "portrait"]},
        "resolutionWidth": {"type": "integer", "minimum": 1},
        "resolutionHeight": {"type": "integer", "minimum": 1},
        "width": {"type": "number", "exclusiveMinimum": 0},
        "height": {"type": "number", "exclusiveMinimum": 0},
        "unit": {"type": "string", "enum": ["cm", "m"]},
        "status": {"type": "string", "enum": ["active", "inactive", "maintenance"]},
        "manufacturer": {"type": "string"},
        "model": {"type": "string"},
        "playerId": {"type": "string"},
        "tagIds": ID_LIST,
    },
    **{"if": {"properties": {"screenType": {"const": "other"}}, "required": ["screenType"]},
       "then": {"required": ["screenTypeDescription"]}})))

write("users.schema.json", "CMS-IF Users", array_of(obj(
    ["userId", "organizationId", "name", "email", "role"],
    {
        "userId": ID,
        "organizationId": ID,
        "name": {"type": "string", "minLength": 1},
        "email": {"type": "string", "format": "email"},
        "role": {"type": "string", "enum": ["owner", "admin", "operator", "viewer"]},
        "originalRole": {"type": "string", "minLength": 1,
                         "description": "Role name in the source CMS, before mapping."},
        "locationIds": ID_LIST,
        "screenIds": ID_LIST,
        "active": {"type": "boolean"},
    })))

write("tags.schema.json", "CMS-IF Tags", array_of(obj(
    ["tagId", "name"],
    {
        "tagId": ID,
        "name": {"type": "string", "minLength": 1},
        "description": {"type": "string"},
        "category": {"type": "string"},
    })))

write("assets.schema.json", "CMS-IF Media Asset Metadata", array_of(obj(
    ["assetId", "organizationId", "fileName", "mimeType", "fileSize", "storage", "uri"],
    {
        "assetId": ID,
        "organizationId": ID,
        "fileName": {"type": "string", "minLength": 1},
        "mimeType": {"type": "string", "pattern": "^[A-Za-z0-9!#$&^_.+-]+/[A-Za-z0-9!#$&^_.+-]+$"},
        "fileSize": {"type": "integer", "minimum": 0},
        "storage": {"type": "string", "enum": ["package", "external"],
                    "description": "package: binary in the media/ folder of the package. external: binary at an external URI."},
        "uri": {"type": "string", "minLength": 1},
        "checksumSha256": SHA,
        "durationSeconds": {"type": "number", "exclusiveMinimum": 0},
        "width": {"type": "integer", "minimum": 1},
        "height": {"type": "integer", "minimum": 1},
        "tagIds": ID_LIST,
    },
    **{"allOf": [
        {"if": {"properties": {"storage": {"const": "package"}}, "required": ["storage"]},
         "then": {"properties": {"uri": {"pattern": r"^media/(?!.*(^|/)\.\.(/|$))[^\\]+$"}}}},
        {"if": {"properties": {"storage": {"const": "external"}}, "required": ["storage"]},
         "then": {"properties": {"uri": {"pattern": r"^https://[^\s@]+$"}}}},
    ]})))

write("playlists.schema.json", "CMS-IF Block Playlists", array_of(obj(
    ["playlistId", "name", "blockId", "items", "status"],
    {
        "playlistId": ID,
        "name": {"type": "string", "minLength": 1},
        "blockId": {**ID, "not": {"const": "PROGRAMMATIC"}, "description": "Grid block fed by this playlist. Never the PROGRAMMATIC block, which carries no media."},
        "screenIds": {**ID_LIST, "description": "Screens where the playlist applies."},
        "screenTagIds": {**ID_LIST, "description": "Screen tags; the playlist applies to every screen that has at least one of these tags."},
        "status": {"type": "string", "enum": ["active", "inactive", "draft"]},
        "validFrom": {"type": "string", "format": "date-time"},
        "validUntil": {"type": "string", "format": "date-time"},
        "items": {
            "type": "array",
            "description": "Block media in rotation order. Does not record confirmation of playback.",
            "items": obj(["assetId", "position"], {
                "assetId": ID,
                "position": {"type": "integer", "minimum": 1},
                "durationSeconds": {"type": "number", "exclusiveMinimum": 0},
            }),
        },
    },
    anyOf=[{"required": ["screenIds"], "properties": {"screenIds": {"minItems": 1}}},
           {"required": ["screenTagIds"], "properties": {"screenTagIds": {"minItems": 1}}}])))

write("grids.schema.json", "CMS-IF Grids", array_of(obj(
    ["gridId", "organizationId", "name", "slots"],
    {
        "gridId": ID,
        "organizationId": ID,
        "name": {"type": "string", "minLength": 1},
        "description": {"type": "string"},
        "slots": {
            "type": "array", "minItems": 1,
            "description": "Loop sequence. Each position points to a block; the same block may repeat.",
            "items": obj(["position", "blockId"], {
                "position": {"type": "integer", "minimum": 1},
                "blockId": ID,
            }),
        },
    })))

write("blocks.schema.json", "CMS-IF Grid Blocks", array_of(obj(
    ["blockId", "organizationId", "name", "blockType"],
    {
        "blockId": ID,
        "organizationId": ID,
        "name": {"type": "string", "minLength": 1},
        "blockType": {"type": "string", "enum": ["content", "programmatic"],
                      "description": "content: fed by playlists in the package. programmatic: reserved PROGRAMMATIC block; each occurrence in the grid is one request from the CMS to the SSP ad server. Carries no media."},
        "slotDurationSeconds": {"type": "number", "exclusiveMinimum": 0},
        "description": {"type": "string"},
    },
    allOf=[
        {"if": {"properties": {"blockType": {"const": "programmatic"}}, "required": ["blockType"]},
         "then": {"properties": {"blockId": {"const": "PROGRAMMATIC"}, "name": {"const": "PROGRAMMATIC"}}}},
        {"if": {"properties": {"blockId": {"const": "PROGRAMMATIC"}}, "required": ["blockId"]},
         "then": {"properties": {"blockType": {"const": "programmatic"}}}},
    ])))

write("inventory.schema.json", "CMS-IF Optional Physical Screen Commercial Inventory", array_of(obj(
    ["inventoryId", "screenId", "commercialName"],
    {
        "inventoryId": ID,
        "screenId": ID,
        "commercialName": {"type": "string", "minLength": 1},
        "loopDurationSeconds": {"type": "number", "exclusiveMinimum": 0},
        "spotDurationSeconds": {"type": "number", "exclusiveMinimum": 0},
        "basePrice": {"type": "number", "minimum": 0},
        "currency": {"type": "string", "pattern": "^[A-Z]{3}$"},
        "priceModel": {"type": "string", "enum": ["loop", "daily", "weekly", "monthly"]},
        "tagIds": ID_LIST,
    },
    dependentRequired={"basePrice": ["currency", "priceModel"]})))

print("schemas gerados em", OUT)

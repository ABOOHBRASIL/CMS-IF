# CMS-IF — Specification v1.3.0

**CMS-IF stands for CMS Interchange Format (Content Management System Interchange Format).**
**Version:** 1.3.0 (draft for the technical committee)
**Date:** November 26, 2026
**Authors:** Christian Pinheiro, Director of Technology at ABOOH (author); Luiz Patriani (coauthor)
**Nature:** ABOOH recommended guideline, with voluntary and gradual adoption
**Scope:** exclusively for DOOH (Digital Out of Home) CMSs
**Status:** technical decisions made by the authors; formal approval of the version rests with the ABOOH Board.

> This document is also available in Portuguese (`docs/pt-BR/CMS-IF.md`) and Spanish (`docs/es/CMS-IF.md`). The three versions have the same content.

> This version replaces 1.2.0. What is new is the standardization of the **PROGRAMMATIC block** (section 5.4), reserved and identical across all CMSs. Grid and Block are covered in section 5 and media subfolders in section 4.2. The complete schemas are in Annex A and the validator in Annex B. The commercial presentation comes with the package as a PDF, in all three languages.

## 1. Summary

CMS-IF is a data export format **specific to DOOH CMSs** (Digital Out of Home), that is, the systems that manage networks of physical digital screens used by publishers to display media and advertising in out of home environments. Its focus is backup, preservation, portability and information governance for the publisher. The standard is not intended for CMSs from other segments nor for digital signage uses without a DOOH media purpose. It is also not a CMS, an ad server, a delivery protocol or an execution log.

A package is a folder with the manifest, nine required files and one optional commercial inventory file, all in UTF-8 JSON and described by JSON Schema Draft 2020-12. Media files can be stored inside the package, in subfolders of `media/`, or at an external URI.

## 2. Current decisions

### 2.1 Governance

| Topic | Decision |
|---|---|
| Institutional nature | ABOOH recommended guideline. It may evolve into a technical standard in a future version. |
| Official publication | ABOOH GitHub repository (`github.com/ABOOHBRASIL/CMS-IF`), with schemas, examples, validator and changelog. |
| Adoption | Voluntary and gradual. |
| Version approval | The technical committee proposes; the ABOOH Board approves. |

### 2.2 Technical

| Topic | Decision |
|---|---|
| Grid and Block | Every screen has one fixed grid (`gridId`). A grid is a sequence of blocks, repetition allowed, and defines the main playlist of the device. |
| Programmatic block | Reserved `PROGRAMMATIC` block, with the same ID and name in every CMS. It carries no media; each occurrence in the grid represents one request from the CMS to the SSP ad server. |
| Media per block | A playlist points to a content block and targets screens (`screenIds`), screen tags (`screenTagIds`) or both. A tag works as a set of screens. |
| CMS without grids | Must export the `DEFAULT` grid with a single `DEFAULT` block, and the manifest declares `gridMode: "default"`. |
| Media subfolders | Free structure inside `media/`. Recommendation: `media/<organizationId>/<YYYY-MM>/file`, with up to 1,000 files per folder. |
| Proprietary extensions | Accepted only with the `x_` prefix. |
| User email | Required. The publisher is responsible for processing this personal data under LGPD and any applicable data protection law (e.g., GDPR). |
| Identifiers | Unique per entity type and stable across exports. |
| User roles | `owner`, `admin`, `operator`, `viewer`, plus optional `originalRole`. |
| Media | `storage` required: `package` (in `media/`) or `external` (`https://` URI). |
| Packaging | Plain folder. |
| Checksum | SHA-256 of the bytes of each file, excluding the manifest itself. |
| Playlists | Only `items` (asset, position, duration). |
| Inventory price | Optional; when present, `currency` and `priceModel` are required. |
| Screen types | Includes `elevator_display`, `menu_board`, `wayfinding` and `other` (with `screenTypeDescription`). |
| Language | Fields and values in English. Official documentation in Portuguese, English and Spanish, with the same content. |

## 3. Scope

CMS-IF applies **exclusively to DOOH CMSs**.

**Includes:** organizations and hierarchy, georeferenced physical locations, physical digital screens, users and roles (without credentials), tags, asset metadata, grids, blocks, declared playlists, optional commercial inventory and package metadata.

**Excludes:** web, mobile, OTT or any non physical inventory; VAST, ad serving and programmatic buying; Proof of Play, execution logs and telemetry; audience and performance metrics; passwords, tokens and secrets; media binaries inside the JSON. The `PROGRAMMATIC` block only **marks** in the grid the positions where the CMS sends a request to the SSP ad server; creatives stay at the DSP and delivery remains out of scope.

## 4. Package structure

### 4.1 Files

```text
cms-if-package/
├── manifest.json          # required
├── organizations.json     # required
├── locations.json         # required
├── screens.json           # required
├── users.json             # required
├── tags.json              # required
├── assets.json            # required (empty array allowed)
├── grids.json             # required
├── blocks.json            # required
├── playlists.json         # required (empty array allowed)
├── inventory.json         # optional
└── media/                 # optional, for assets with storage "package"
    ├── ORG-001/
    │   ├── 2026-10/institucional-fallback.mp4
    │   └── 2026-11/break-1-vinheta.mp4
    └── ORG-002/
        └── 2026-11/oferta-loja-pr.mp4
```

### 4.2 Media subfolders

DOOH networks can have hundreds or thousands of media files. To keep the package navigable and avoid folders with an excessive number of files:

- The tree inside `media/` is free; the `uri` field of each asset points to the full path (e.g., `media/ORG-001/2026-11/break-1-vinheta.mp4`).
- Recommendation: `media/<organizationId>/<YYYY-MM>/<file>`, using the month in which the media was registered in the CMS.
- Recommendation: at most **1,000 files per folder**. Above that, the validator issues a warning; the exporter may subdivide (e.g., `2026-11/a/`, `2026-11/b/`).
- Absolute paths and `..` are forbidden. File names may repeat in different folders, because the media identity is the `assetId`.

### 4.3 Conventions

- Valid UTF-8 JSON (RFC 8259). Each entity file is an array.
- RFC 3339 dates with explicit time zone (e.g., `2026-11-24T00:00:00-03:00`).
- Paths relative to the package root.
- `null` only where the schema allows it. A missing field and a null field are not equivalent.
- Proprietary extensions only with the `x_` prefix.

## 5. Grid and Block

### 5.1 Concept

- A **block** is a marker inside the grid, such as "BREAK 1" or "LOCAL MEDIA". The programmatic block is always the reserved `PROGRAMMATIC` block.
- A **grid** is the ordered sequence of blocks that forms the loop of a screen. The grid defines the main playlist associated with the device. A block may appear several times in the same grid.
- A **playlist** is the set of media that feeds a block, targeted at specific screens or at screen tags.

Example, **STANDARD** grid:

| Position | Block | What plays |
|---|---|---|
| 1 | BREAK 1 | next media of the BREAK 1 playlist for this screen |
| 2 | BREAK 2 | next media of the BREAK 2 playlist |
| 3 | LOCAL MEDIA | next media of the LOCAL MEDIA playlist |
| 4 | PROGRAMMATIC | request to the SSP ad server |
| 5 | PROGRAMMATIC | second request in a row |

After position 5, the cycle restarts at position 1.

### 5.2 Rules

1. Each screen has exactly one grid (`screens[].gridId`). Grids by time of day or day of week (dayparting) are outside v1.3.
2. `grids[].slots` is an ordered list of `{position, blockId}`, with unique positions starting at 1. The same `blockId` may repeat.
3. Each block has a `blockType`:
   - `content`: fed by the playlists in the package;
   - `programmatic`: exclusive to the reserved `PROGRAMMATIC` block (section 5.4).
4. A playlist has a content `blockId` and a target: `screenIds`, `screenTagIds` or both (at least one, not empty). With `screenTagIds`, the playlist applies to every screen that has at least one of the tags.
5. **Resolved playlist** of a screen for a block: the set of active playlists of that block whose target includes the screen.
6. **Rotation:** each occurrence of a content block in the grid consumes the next media of the resolved playlist, in `position` order, returning to the start when the list ends. Two consecutive occurrences of the same block play two consecutive media.
7. **Duration** of each play: `items[].durationSeconds`, otherwise `assets[].durationSeconds`, otherwise `blocks[].slotDurationSeconds`. *(Proposal to be confirmed.)*
8. No playlist may point to the `PROGRAMMATIC` block.

### 5.3 CMS without the grid concept (DEFAULT mode)

So that every package has the same structure, a CMS that does not work with grids and blocks exports:

```jsonc
// manifest.json
{ "gridMode": "default", "...": "..." }

// grids.json
[{ "gridId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT",
   "slots": [{ "position": 1, "blockId": "DEFAULT" }] }]

// blocks.json
[{ "blockId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT", "blockType": "content" }]
```

All screens get `gridId: "DEFAULT"` and all playlists get `blockId: "DEFAULT"`. The loop of the screen is then simply its resolved playlist, as happens today in those CMSs.

The `gridMode` field tells the importer whether the grid is real (`native`) or synthetic (`default`). With `default`, the validator requires exactly one grid and one block, both with ID `DEFAULT`.

### 5.4 PROGRAMMATIC block (standardized)

The programmatic block is the same in every CMS, so that any package is read the same way:

```json
{ "blockId": "PROGRAMMATIC", "organizationId": "ORG-001", "name": "PROGRAMMATIC",
  "blockType": "programmatic", "slotDurationSeconds": 15 }
```

1. `blockId` and `name` are always `PROGRAMMATIC`. A CMS that calls this space something else internally (e.g., "PROGRAMMATIC AD") exports it with the standard name.
2. `blockType: programmatic` is only accepted on this block, and the `PROGRAMMATIC` ID is only accepted with this type.
3. **It carries no media.** Creatives stay at the DSP; in a CMS migration they are downloaded again from the ad server. No playlist may point to this block.
4. **Each occurrence in the grid is one request** from the CMS to the SSP ad server. In the STANDARD grid, positions 4 and 5 mean two requests per loop. The validator reports this count for each grid.
5. `slotDurationSeconds`, when present, indicates the duration of the requested spot.
6. The block is declared only once in `blocks.json`, with the publisher's `organizationId`, and reused in any grid of the package.

### 5.5 Open points for discussion

- **Several playlists in the same block and screen:** when two active playlists reach the same screen in the same block (one by tag, another by screen), are they concatenated, interleaved, or does the most specific one (by screen) win? Initial proposal: the one targeted by `screenIds` takes precedence over the one targeted by tag.
- **Weight and frequency:** should a media file be able to play more often than another within the block (`weight` field)?
- **Slot duration:** is the block duration fixed (cuts or fills the media) or only a reference?
- **Blocks shared across organizations:** can a block be used in grids of different organizations of the same network?
- **Dayparting:** when it comes, will it be a schedule of grids per screen or validity windows inside blocks?
- **Reserved name:** should the `DEFAULT` ID be forbidden in `native` mode to avoid ambiguity?
- **Programmatic in DEFAULT mode:** should a CMS without grids, but with programmatic requests, be able to export the DEFAULT grid with `PROGRAMMATIC` positions? Today DEFAULT mode accepts only the DEFAULT block.
- **Request parameters:** should the block declare information for the request (e.g., accepted formats, minimum and maximum duration), or does that stay in the SSP configuration?

## 6. Entities and relationships

```text
Organization ──< Location ──< Screen ──> Grid ── slots ──> Block
      │                          │                          ▲
      ├──< User                  ├── tagIds ─┐              │
      ├──< Asset                 │           ▼              │
      │                          │          Tag             │
      │                          └── Inventory (optional)   │
      └── Playlist ── blockId ──────────────────────────────┘
          ├── target: screenIds / screenTagIds
          └── items ──> Asset
```

| File | Key | Required | References |
|---|---|---|---|
| `organizations` | `organizationId` | legalName, country | parentOrganizationId |
| `locations` | `locationId` | organizationId, name, address, city, state, country, latitude, longitude | organizationId, tagIds |
| `screens` | `screenId` | locationId, gridId, name, screenType, status, width, height, unit | locationId, gridId, tagIds |
| `users` | `userId` | organizationId, name, email, role | organizationId, locationIds, screenIds |
| `tags` | `tagId` | name | — |
| `assets` | `assetId` | organizationId, fileName, mimeType, fileSize, storage, uri | organizationId, tagIds |
| `grids` | `gridId` | organizationId, name, slots | organizationId, slots[].blockId |
| `blocks` | `blockId` | organizationId, name, blockType | organizationId |
| `playlists` | `playlistId` | name, blockId, items, status, and screenIds or screenTagIds | blockId, screenIds, screenTagIds, items[].assetId |
| `inventory` | `inventoryId` | screenId, commercialName | screenId, tagIds |

## 7. Package consistency rules

**Errors** (invalid package):

1. File declared in the manifest that does not exist, lies outside the package or has an absolute path.
2. Required file missing from the manifest.
3. `publisherId` not found in `organizations`.
4. Duplicate ID within a collection.
5. Reference that does not resolve (organization, location, screen, grid, block, tag, asset).
6. Cycle in the organization hierarchy.
7. Duplicate positions in `grids[].slots` or in `playlists[].items`.
8. `gridMode: default` without exactly one `DEFAULT` grid and block.
9. `package` media missing, with a size different from `fileSize` or a mismatching checksum.
10. Manifest checksum that does not match.

**Warnings** (valid package that deserves attention):

- `content` block present in the grid of a screen with no active playlist feeding it for that screen.
- Playlist targeted at a screen whose grid does not contain the playlist's block.
- Tag used as a target that is not on any screen.
- Grid not associated with any screen.
- Non consecutive slot positions.
- Media folder with more than 1,000 files.
- File without a checksum in the manifest.

## 8. Reference validator

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py path/to/package --lang en
```

Returns exit code 0 for a valid package and 1 for an invalid one, listing errors and warnings with file and position. Messages can be shown in Portuguese, English or Spanish with `--lang pt|en|es`.

## 9. v1.3 validation record

Run on 2026-11-26 with jsonschema 4.26.0 and format checking enabled:

- The eleven schemas were validated against the Draft 2020-12 metaschema.
- **Native package** (STANDARD grid with BREAK 1, BREAK 2, LOCAL MEDIA and PROGRAMMATIC twice; ELEVATOR grid; playlists by tag and by screen; media in `media/<org>/<YYYY-MM>/`): valid, no warnings.
- **DEFAULT package** (CMS without grids): valid, no warnings.
- **Scale:** package with 5,003 screens and 3,006 real media files in subfolders validated in about 1 second.
- 18 negative tests detected as errors. The four new ones in v1.3: programmatic block with its own name, with its own ID, reserved ID used as content, and playlist pointing to PROGRAMMATIC. The others include screen without grid, nonexistent grid, slot with nonexistent block, duplicate position in the grid, empty grid, playlist without block, playlist without target, nonexistent target tag, invalid `blockType`, manifest without `gridMode` and inconsistent DEFAULT mode. Plus 2 warning tests: block without coverage and playlist outside the screen's grid.

This is not equivalent to approval by ABOOH nor to tests with real exports from third party CMSs.

## 10. Changelog

**1.3.0 (2026-11-26)**
- Standardized programmatic block: reserved ID and name `PROGRAMMATIC`, no media, each occurrence in the grid equals one request to the SSP ad server.
- `playlists.blockId` does not accept `PROGRAMMATIC`.
- Removed the proposal of a fallback playlist in the programmatic block.
- Validator: reports the number of programmatic requests per loop for each grid.
- Scope made explicit: CMS-IF is exclusively for DOOH CMSs.
- Official documentation in Portuguese, English and Spanish; schema descriptions in English; validator with messages in the three languages (`--lang`).

**1.2.0 (2026-11-26)**
- New required files `grids.json` and `blocks.json`.
- `screens`: new required field `gridId`.
- `playlists`: new required field `blockId`; target by `screenIds` and/or `screenTagIds` (at least one); removed the descriptive `tagIds` from playlists to avoid confusion with targeting by tag.
- `manifest`: new required field `gridMode` (`native` or `default`).
- DEFAULT mode for CMSs without grids and blocks.
- Recommendation of subfolders in `media/` and warning above 1,000 files per folder.
- Validator: rules for grids, blocks, coverage, targeting by tag and folder volume.

**1.1.0 (2026-11-26)**
- Extensions with the `x_` prefix; `originalRole`; media `storage`; playlists with `items` only; optional price; expanded screen types; `locations.tags` renamed to `tagIds`; SHA-256 checksum of the bytes.

**1.0.0 (2026-11-24)** — initial consolidation.

## 11. Pending items

- Open points of Grid and Block (section 5.5).
- Define the official `$id` URLs of the schemas in the `ABOOHBRASIL/CMS-IF` repository (currently illustrative, under `cms-if.example`).
- Define the composition of the technical committee and the process for submission to the Board.
- Define how to publicly recognize those who adopt the guideline.
- Assess whether the manifest should identify the exporting CMS.
- Retention and security policy for exported packages.

## 12. Glossary

- **CMS:** content management system.
- **CMS-IF:** CMS Interchange Format, interchange format for DOOH CMS data.
- **DOOH:** Digital Out of Home, digital media in physical environments outside the home.
- **Publisher:** organization responsible for the inventory and the exported data.
- **Grid:** ordered sequence of blocks that forms the loop of a screen.
- **Block:** marker inside the grid, fed by playlists.
- **PROGRAMMATIC block:** reserved block that marks a request to the SSP ad server.
- **Playlist:** media that feed a block on a set of screens.
- **Resolved playlist:** media that actually apply to a screen in a block.
- **DEFAULT mode:** synthetic representation of grid and block for CMSs without that concept.
- **`x_` extension:** proprietary field of a CMS.
- **Proof of Play:** record of actual display; out of scope.

## Annex A. JSON Schemas v1.3.0

### A.1 `manifest.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/manifest.schema.json",
  "title": "CMS-IF Package Manifest",
  "type": "object",
  "required": [
    "packageVersion",
    "createdAt",
    "publisherId",
    "gridMode",
    "files"
  ],
  "properties": {
    "packageVersion": {
      "type": "string",
      "const": "1.3.0"
    },
    "gridMode": {
      "type": "string",
      "enum": [
        "native",
        "default"
      ],
      "description": "native: the source CMS has grids and blocks. default: the CMS lacks the concept and the package uses the DEFAULT grid with the DEFAULT block."
    },
    "createdAt": {
      "type": "string",
      "format": "date-time"
    },
    "publisherId": {
      "type": "string",
      "minLength": 1
    },
    "files": {
      "type": "object",
      "required": [
        "organizations",
        "locations",
        "screens",
        "users",
        "tags",
        "assets",
        "grids",
        "blocks",
        "playlists"
      ],
      "properties": {
        "organizations": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "locations": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "screens": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "users": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "tags": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "assets": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "grids": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "blocks": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "playlists": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
        },
        "inventory": {
          "oneOf": [
            {
              "type": "string",
              "minLength": 1,
              "pattern": "^(?!/)(?![A-Za-z]:)(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "additionalProperties": false
    },
    "checksum": {
      "type": "object",
      "description": "Lowercase hexadecimal SHA-256 of the bytes of each file, as written. Keys match those of files. The manifest itself is not included.",
      "propertyNames": {
        "enum": [
          "organizations",
          "locations",
          "screens",
          "users",
          "tags",
          "assets",
          "grids",
          "blocks",
          "playlists",
          "inventory"
        ]
      },
      "additionalProperties": {
        "type": "string",
        "pattern": "^[a-f0-9]{64}$"
      }
    }
  },
  "patternProperties": {
    "^x_": {}
  },
  "additionalProperties": false
}
```

### A.2 `organizations.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/organizations.schema.json",
  "title": "CMS-IF Organizations",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "organizationId",
      "legalName",
      "country"
    ],
    "properties": {
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "parentOrganizationId": {
        "type": [
          "string",
          "null"
        ],
        "minLength": 1
      },
      "legalName": {
        "type": "string",
        "minLength": 1
      },
      "tradeName": {
        "type": "string"
      },
      "country": {
        "type": "string",
        "pattern": "^[A-Z]{2}$"
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false
  }
}
```

### A.3 `locations.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/locations.schema.json",
  "title": "CMS-IF Physical Locations",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "locationId",
      "organizationId",
      "name",
      "address",
      "city",
      "state",
      "country",
      "latitude",
      "longitude"
    ],
    "properties": {
      "locationId": {
        "type": "string",
        "minLength": 1
      },
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "address": {
        "type": "string",
        "minLength": 1
      },
      "city": {
        "type": "string",
        "minLength": 1
      },
      "state": {
        "type": "string",
        "minLength": 1
      },
      "country": {
        "type": "string",
        "pattern": "^[A-Z]{2}$"
      },
      "postalCode": {
        "type": "string"
      },
      "latitude": {
        "type": "number",
        "minimum": -90,
        "maximum": 90
      },
      "longitude": {
        "type": "number",
        "minimum": -180,
        "maximum": 180
      },
      "tagIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false
  }
}
```

### A.4 `screens.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/screens.schema.json",
  "title": "CMS-IF Physical DOOH Screens",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "screenId",
      "locationId",
      "gridId",
      "name",
      "screenType",
      "status",
      "width",
      "height",
      "unit"
    ],
    "properties": {
      "screenId": {
        "type": "string",
        "minLength": 1
      },
      "locationId": {
        "type": "string",
        "minLength": 1
      },
      "gridId": {
        "type": "string",
        "minLength": 1,
        "description": "Fixed grid of the screen; defines the main playlist of the device."
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "screenType": {
        "type": "string",
        "enum": [
          "led_panel",
          "lcd_display",
          "totem",
          "video_wall",
          "kiosk_display",
          "outdoor_billboard",
          "elevator_display",
          "menu_board",
          "wayfinding",
          "other"
        ]
      },
      "screenTypeDescription": {
        "type": "string",
        "minLength": 1
      },
      "orientation": {
        "type": "string",
        "enum": [
          "landscape",
          "portrait"
        ]
      },
      "resolutionWidth": {
        "type": "integer",
        "minimum": 1
      },
      "resolutionHeight": {
        "type": "integer",
        "minimum": 1
      },
      "width": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "height": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "unit": {
        "type": "string",
        "enum": [
          "cm",
          "m"
        ]
      },
      "status": {
        "type": "string",
        "enum": [
          "active",
          "inactive",
          "maintenance"
        ]
      },
      "manufacturer": {
        "type": "string"
      },
      "model": {
        "type": "string"
      },
      "playerId": {
        "type": "string"
      },
      "tagIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false,
    "if": {
      "properties": {
        "screenType": {
          "const": "other"
        }
      },
      "required": [
        "screenType"
      ]
    },
    "then": {
      "required": [
        "screenTypeDescription"
      ]
    }
  }
}
```

### A.5 `users.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/users.schema.json",
  "title": "CMS-IF Users",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "userId",
      "organizationId",
      "name",
      "email",
      "role"
    ],
    "properties": {
      "userId": {
        "type": "string",
        "minLength": 1
      },
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "email": {
        "type": "string",
        "format": "email"
      },
      "role": {
        "type": "string",
        "enum": [
          "owner",
          "admin",
          "operator",
          "viewer"
        ]
      },
      "originalRole": {
        "type": "string",
        "minLength": 1,
        "description": "Role name in the source CMS, before mapping."
      },
      "locationIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      },
      "screenIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      },
      "active": {
        "type": "boolean"
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false
  }
}
```

### A.6 `tags.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/tags.schema.json",
  "title": "CMS-IF Tags",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "tagId",
      "name"
    ],
    "properties": {
      "tagId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "description": {
        "type": "string"
      },
      "category": {
        "type": "string"
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false
  }
}
```

### A.7 `assets.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/assets.schema.json",
  "title": "CMS-IF Media Asset Metadata",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "assetId",
      "organizationId",
      "fileName",
      "mimeType",
      "fileSize",
      "storage",
      "uri"
    ],
    "properties": {
      "assetId": {
        "type": "string",
        "minLength": 1
      },
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "fileName": {
        "type": "string",
        "minLength": 1
      },
      "mimeType": {
        "type": "string",
        "pattern": "^[A-Za-z0-9!#$&^_.+-]+/[A-Za-z0-9!#$&^_.+-]+$"
      },
      "fileSize": {
        "type": "integer",
        "minimum": 0
      },
      "storage": {
        "type": "string",
        "enum": [
          "package",
          "external"
        ],
        "description": "package: binary in the media/ folder of the package. external: binary at an external URI."
      },
      "uri": {
        "type": "string",
        "minLength": 1
      },
      "checksumSha256": {
        "type": "string",
        "pattern": "^[a-f0-9]{64}$"
      },
      "durationSeconds": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "width": {
        "type": "integer",
        "minimum": 1
      },
      "height": {
        "type": "integer",
        "minimum": 1
      },
      "tagIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false,
    "allOf": [
      {
        "if": {
          "properties": {
            "storage": {
              "const": "package"
            }
          },
          "required": [
            "storage"
          ]
        },
        "then": {
          "properties": {
            "uri": {
              "pattern": "^media/(?!.*(^|/)\\.\\.(/|$))[^\\\\]+$"
            }
          }
        }
      },
      {
        "if": {
          "properties": {
            "storage": {
              "const": "external"
            }
          },
          "required": [
            "storage"
          ]
        },
        "then": {
          "properties": {
            "uri": {
              "pattern": "^https://[^\\s@]+$"
            }
          }
        }
      }
    ]
  }
}
```

### A.8 `grids.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/grids.schema.json",
  "title": "CMS-IF Grids",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "gridId",
      "organizationId",
      "name",
      "slots"
    ],
    "properties": {
      "gridId": {
        "type": "string",
        "minLength": 1
      },
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "description": {
        "type": "string"
      },
      "slots": {
        "type": "array",
        "minItems": 1,
        "description": "Loop sequence. Each position points to a block; the same block may repeat.",
        "items": {
          "type": "object",
          "required": [
            "position",
            "blockId"
          ],
          "properties": {
            "position": {
              "type": "integer",
              "minimum": 1
            },
            "blockId": {
              "type": "string",
              "minLength": 1
            }
          },
          "patternProperties": {
            "^x_": {}
          },
          "additionalProperties": false
        }
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false
  }
}
```

### A.9 `blocks.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/blocks.schema.json",
  "title": "CMS-IF Grid Blocks",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "blockId",
      "organizationId",
      "name",
      "blockType"
    ],
    "properties": {
      "blockId": {
        "type": "string",
        "minLength": 1
      },
      "organizationId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "blockType": {
        "type": "string",
        "enum": [
          "content",
          "programmatic"
        ],
        "description": "content: fed by playlists in the package. programmatic: reserved PROGRAMMATIC block; each occurrence in the grid is one request from the CMS to the SSP ad server. Carries no media."
      },
      "slotDurationSeconds": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "description": {
        "type": "string"
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false,
    "allOf": [
      {
        "if": {
          "properties": {
            "blockType": {
              "const": "programmatic"
            }
          },
          "required": [
            "blockType"
          ]
        },
        "then": {
          "properties": {
            "blockId": {
              "const": "PROGRAMMATIC"
            },
            "name": {
              "const": "PROGRAMMATIC"
            }
          }
        }
      },
      {
        "if": {
          "properties": {
            "blockId": {
              "const": "PROGRAMMATIC"
            }
          },
          "required": [
            "blockId"
          ]
        },
        "then": {
          "properties": {
            "blockType": {
              "const": "programmatic"
            }
          }
        }
      }
    ]
  }
}
```

### A.10 `playlists.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/playlists.schema.json",
  "title": "CMS-IF Block Playlists",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "playlistId",
      "name",
      "blockId",
      "items",
      "status"
    ],
    "properties": {
      "playlistId": {
        "type": "string",
        "minLength": 1
      },
      "name": {
        "type": "string",
        "minLength": 1
      },
      "blockId": {
        "type": "string",
        "minLength": 1,
        "not": {
          "const": "PROGRAMMATIC"
        },
        "description": "Grid block fed by this playlist. Never the PROGRAMMATIC block, which carries no media."
      },
      "screenIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true,
        "description": "Screens where the playlist applies."
      },
      "screenTagIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true,
        "description": "Screen tags; the playlist applies to every screen that has at least one of these tags."
      },
      "status": {
        "type": "string",
        "enum": [
          "active",
          "inactive",
          "draft"
        ]
      },
      "validFrom": {
        "type": "string",
        "format": "date-time"
      },
      "validUntil": {
        "type": "string",
        "format": "date-time"
      },
      "items": {
        "type": "array",
        "description": "Block media in rotation order. Does not record confirmation of playback.",
        "items": {
          "type": "object",
          "required": [
            "assetId",
            "position"
          ],
          "properties": {
            "assetId": {
              "type": "string",
              "minLength": 1
            },
            "position": {
              "type": "integer",
              "minimum": 1
            },
            "durationSeconds": {
              "type": "number",
              "exclusiveMinimum": 0
            }
          },
          "patternProperties": {
            "^x_": {}
          },
          "additionalProperties": false
        }
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false,
    "anyOf": [
      {
        "required": [
          "screenIds"
        ],
        "properties": {
          "screenIds": {
            "minItems": 1
          }
        }
      },
      {
        "required": [
          "screenTagIds"
        ],
        "properties": {
          "screenTagIds": {
            "minItems": 1
          }
        }
      }
    ]
  }
}
```

### A.11 `inventory.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://cms-if.example/schema/1.3.0/inventory.schema.json",
  "title": "CMS-IF Optional Physical Screen Commercial Inventory",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "inventoryId",
      "screenId",
      "commercialName"
    ],
    "properties": {
      "inventoryId": {
        "type": "string",
        "minLength": 1
      },
      "screenId": {
        "type": "string",
        "minLength": 1
      },
      "commercialName": {
        "type": "string",
        "minLength": 1
      },
      "loopDurationSeconds": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "spotDurationSeconds": {
        "type": "number",
        "exclusiveMinimum": 0
      },
      "basePrice": {
        "type": "number",
        "minimum": 0
      },
      "currency": {
        "type": "string",
        "pattern": "^[A-Z]{3}$"
      },
      "priceModel": {
        "type": "string",
        "enum": [
          "loop",
          "daily",
          "weekly",
          "monthly"
        ]
      },
      "tagIds": {
        "type": "array",
        "items": {
          "type": "string",
          "minLength": 1
        },
        "uniqueItems": true
      }
    },
    "patternProperties": {
      "^x_": {}
    },
    "additionalProperties": false,
    "dependentRequired": {
      "basePrice": [
        "currency",
        "priceModel"
      ]
    }
  }
}
```

## Annex B. Validator `tools/cmsif_validate.py`

```python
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
```

---

**End of document.**

# CMS-IF · CMS Interchange Format

**[English](README.md)** · **[Português](README.pt-BR.md)** · **[Español](README.es.md)**

Open interchange format for **DOOH CMS** data (Digital Out of Home). An ABOOH recommended guideline.

> **Scope:** CMS-IF is exclusively for DOOH CMSs, the systems that manage networks of physical digital screens used by publishers to display media and advertising. It is not intended for CMSs from other segments.

CMS-IF lets a DOOH publisher export the complete data of a screen network (organizations, locations, screens, users, media, grids, blocks and playlists) from one CMS and import it into any compatible CMS. Publishers gain freedom of choice; compatible CMSs gain credibility.

**Current version:** 1.3.0 (draft for the technical committee)
**Authors:** Christian Pinheiro, Director of Technology at ABOOH (author, cp@admooh.com); Luiz Patriani (coauthor, luiz@admooh.com)

## Documentation

All documentation is available in three languages with the same content.

| | English | Português | Español |
|---|---|---|---|
| Specification | [docs/en/CMS-IF.md](docs/en/CMS-IF.md) | [docs/pt-BR/CMS-IF.md](docs/pt-BR/CMS-IF.md) | [docs/es/CMS-IF.md](docs/es/CMS-IF.md) |
| Presentation (PDF) | [Presentation](docs/en/CMS-IF_Presentation_ABOOH.pdf) | [Apresentação](docs/pt-BR/CMS-IF_Apresentacao_ABOOH.pdf) | [Presentación](docs/es/CMS-IF_Presentacion_ABOOH.pdf) |

Field names, enumerated values and schema descriptions are always in English.

## Repository contents

| Path | Description |
|---|---|
| `docs/<lang>/` | Specification and presentation in `en`, `pt-BR` and `es` |
| `schemas/` | JSON Schemas, Draft 2020-12 (11 files) |
| `examples/native/` | Package from a CMS with grids and blocks |
| `examples/default/` | Package from a CMS without grids (DEFAULT mode) |
| `tools/cmsif_validate.py` | Reference validator |
| `tools/build_schemas.py`, `tools/build_examples.py` | Generators for the schemas and examples |

## Validate a package

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py examples/native --lang en
```

Messages are available in English (`en`), Portuguese (`pt`) and Spanish (`es`). Exit code 0 means valid; 1 means errors were found.

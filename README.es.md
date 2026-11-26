# CMS-IF · CMS Interchange Format

**[English](README.md)** · **[Português](README.pt-BR.md)** · **[Español](README.es.md)**

Formato abierto de intercambio de datos para **CMS de DOOH** (Digital Out of Home). Guideline recomendado por ABOOH.

> **Alcance:** CMS-IF es exclusivo para CMS de DOOH, los sistemas que gestionan redes de pantallas digitales físicas usadas por publishers para exhibir medios y publicidad. No está destinado a CMS de otros segmentos.

CMS-IF permite que el publisher de DOOH exporte los datos completos de su red de pantallas (organizaciones, ubicaciones, pantallas, usuarios, medios, grillas, bloques y playlists) desde un CMS e importe en cualquier CMS compatible. El publisher gana libertad de elección; el CMS compatible gana credibilidad.

**Versión actual:** 1.3.0 (borrador para el comité técnico)
**Autores:** Christian Pinheiro, Director de Tecnología de ABOOH (autor, cp@admooh.com); Luiz Patriani (coautor, luiz@admooh.com)

## Documentación

Toda la documentación está disponible en tres idiomas, con el mismo contenido.

| | English | Português | Español |
|---|---|---|---|
| Especificación | [docs/en/CMS-IF.md](docs/en/CMS-IF.md) | [docs/pt-BR/CMS-IF.md](docs/pt-BR/CMS-IF.md) | [docs/es/CMS-IF.md](docs/es/CMS-IF.md) |
| Presentación (PDF) | [Presentation](docs/en/CMS-IF_Presentation_ABOOH.pdf) | [Apresentação](docs/pt-BR/CMS-IF_Apresentacao_ABOOH.pdf) | [Presentación](docs/es/CMS-IF_Presentacion_ABOOH.pdf) |

Los nombres de campos, los valores fijos y las descripciones de los schemas están siempre en inglés.

## Contenido del repositorio

| Ruta | Descripción |
|---|---|
| `docs/<idioma>/` | Especificación y presentación en `en`, `pt-BR` y `es` |
| `schemas/` | JSON Schemas, Draft 2020-12 (11 archivos) |
| `examples/native/` | Paquete de un CMS con grilla y bloque |
| `examples/default/` | Paquete de un CMS sin grilla (modo DEFAULT) |
| `tools/cmsif_validate.py` | Validador de referencia |
| `tools/build_schemas.py`, `tools/build_examples.py` | Generadores de los schemas y ejemplos |

## Validar un paquete

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py examples/native --lang es
```

Mensajes disponibles en inglés (`en`), portugués (`pt`) y español (`es`). El código de salida 0 significa válido; 1 significa que hay errores.

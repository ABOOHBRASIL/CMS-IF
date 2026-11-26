# CMS-IF — Especificación v1.3.0

**CMS-IF significa CMS Interchange Format (Content Management System Interchange Format).**
**Versión:** 1.3.0 (borrador para el comité técnico)
**Fecha:** 26 de noviembre de 2026
**Autores:** Christian Pinheiro, Director de Tecnología de ABOOH (autor); Luiz Patriani (coautor)
**Naturaleza:** guideline recomendado por ABOOH, de adopción voluntaria y gradual
**Alcance:** exclusivo para CMS de DOOH (Digital Out of Home)
**Estado:** decisiones técnicas tomadas por los autores; la aprobación formal de la versión corresponde a la Dirección de ABOOH.

> Este documento también está disponible en portugués (`docs/pt-BR/CMS-IF.md`) e inglés (`docs/en/CMS-IF.md`). Las tres versiones tienen el mismo contenido.

> Esta versión reemplaza a la 1.2.0. La novedad es la estandarización del **bloque PROGRAMMATIC** (sección 5.4), reservado e idéntico en todos los CMS. Grilla y Bloque están en la sección 5 y las subcarpetas de medios en la sección 4.2. Los schemas completos están en el Anexo A y el validador en el Anexo B. La presentación comercial acompaña el paquete en PDF, en los tres idiomas.

## 1. Resumen

CMS-IF es un formato de exportación de datos **específico para CMS de DOOH** (Digital Out of Home), es decir, los sistemas que gestionan redes de pantallas digitales físicas usadas por publishers para exhibir medios y publicidad en ambientes fuera del hogar. Su foco es el respaldo, la preservación, la portabilidad y la gobernanza de la información del publisher. El estándar no está destinado a CMS de otros segmentos ni a usos de señalización digital sin finalidad de medios DOOH. Tampoco es un CMS, ni un ad server, ni un protocolo de entrega, ni un registro de ejecución.

Un paquete es una carpeta con el manifiesto, nueve archivos obligatorios y un archivo opcional de inventario comercial, todos en JSON UTF-8 y descritos por JSON Schema Draft 2020-12. Los medios pueden ir dentro del paquete, en subcarpetas de `media/`, o estar en una URI externa.

## 2. Decisiones vigentes

### 2.1 Gobernanza

| Tema | Decisión |
|---|---|
| Naturaleza institucional | Guideline recomendado por ABOOH. Puede evolucionar a estándar técnico en una versión futura. |
| Publicación oficial | Repositorio GitHub de ABOOH (`github.com/ABOOHBRASIL/CMS-IF`), con schemas, ejemplos, validador y changelog. |
| Adopción | Voluntaria y gradual. |
| Aprobación de versiones | El comité técnico propone; la Dirección de ABOOH aprueba. |

### 2.2 Técnica

| Tema | Decisión |
|---|---|
| Grilla y Bloque | Toda pantalla tiene una grilla fija (`gridId`). La grilla es una secuencia de bloques, con repetición permitida, y define la playlist principal del dispositivo. |
| Bloque programático | Bloque reservado `PROGRAMMATIC`, con el mismo ID y nombre en todos los CMS. No lleva medios; cada aparición en la grilla representa un request del CMS al ad server de la SSP. |
| Medios por bloque | La playlist apunta a un bloque de contenido y se dirige a pantallas (`screenIds`), a tags de pantalla (`screenTagIds`) o a ambos. Un tag funciona como un conjunto de pantallas. |
| CMS sin grilla | Debe exportar la grilla `DEFAULT` con un único bloque `DEFAULT`, y el manifiesto declara `gridMode: "default"`. |
| Subcarpetas de medios | Estructura libre dentro de `media/`. Recomendación: `media/<organizationId>/<AAAA-MM>/archivo`, con hasta 1.000 archivos por carpeta. |
| Extensiones propietarias | Aceptadas solo con el prefijo `x_`. |
| Email de usuarios | Obligatorio. El publisher es responsable del tratamiento de este dato personal según la LGPD y la legislación de protección de datos aplicable (por ejemplo, GDPR). |
| Identificadores | Únicos por tipo de entidad y estables entre exportaciones. |
| Roles de usuario | `owner`, `admin`, `operator`, `viewer`, más `originalRole` opcional. |
| Medios | `storage` obligatorio: `package` (en `media/`) o `external` (URI `https://`). |
| Empaquetado | Carpeta simple. |
| Checksum | SHA-256 de los bytes de cada archivo, sin incluir el propio manifiesto. |
| Playlists | Solo `items` (asset, posición, duración). |
| Precio en el inventario | Opcional; cuando está presente, exige `currency` y `priceModel`. |
| Tipos de pantalla | Incluye `elevator_display`, `menu_board`, `wayfinding` y `other` (con `screenTypeDescription`). |
| Idioma | Campos y valores en inglés. Documentación oficial en portugués, inglés y español, con el mismo contenido. |

## 3. Alcance

CMS-IF se aplica **exclusivamente a CMS de DOOH**.

**Incluye:** organizaciones y jerarquía, ubicaciones físicas georreferenciadas, pantallas digitales físicas, usuarios y roles (sin credenciales), tags, metadatos de assets, grillas, bloques, playlists declaradas, inventario comercial opcional y metadatos del paquete.

**Excluye:** inventario web, mobile, OTT o cualquier espacio no físico; VAST, ad serving y compra programática; Proof of Play, logs de ejecución y telemetría; métricas de audiencia y desempeño; contraseñas, tokens y secretos; binarios de medios dentro del JSON. El bloque `PROGRAMMATIC` solo **marca** en la grilla las posiciones en las que el CMS hace un request al ad server de la SSP; los creativos quedan en la DSP y la entrega sigue fuera del alcance.

## 4. Estructura del paquete

### 4.1 Archivos

```text
paquete-cms-if/
├── manifest.json          # obligatorio
├── organizations.json     # obligatorio
├── locations.json         # obligatorio
├── screens.json           # obligatorio
├── users.json             # obligatorio
├── tags.json              # obligatorio
├── assets.json            # obligatorio (se permite array vacío)
├── grids.json             # obligatorio
├── blocks.json            # obligatorio
├── playlists.json         # obligatorio (se permite array vacío)
├── inventory.json         # opcional
└── media/                 # opcional, para assets con storage "package"
    ├── ORG-001/
    │   ├── 2026-10/institucional-fallback.mp4
    │   └── 2026-11/break-1-vinheta.mp4
    └── ORG-002/
        └── 2026-11/oferta-loja-pr.mp4
```

### 4.2 Subcarpetas de medios

Las redes DOOH pueden tener cientos o miles de medios. Para mantener el paquete navegable y evitar carpetas con un volumen excesivo de archivos:

- El árbol dentro de `media/` es libre; el campo `uri` de cada asset indica la ruta completa (por ejemplo, `media/ORG-001/2026-11/break-1-vinheta.mp4`).
- Recomendación: `media/<organizationId>/<AAAA-MM>/<archivo>`, usando el mes de registro del medio en el CMS.
- Recomendación: como máximo **1.000 archivos por carpeta**. Por encima de eso, el validador emite una advertencia; el exportador puede subdividir (por ejemplo, `2026-11/a/`, `2026-11/b/`).
- Se prohíben las rutas absolutas y `..`. Los nombres de archivo pueden repetirse en carpetas distintas, porque la identidad del medio es el `assetId`.

### 4.3 Convenciones

- JSON UTF-8 válido (RFC 8259). Cada archivo de entidad es un array.
- Fechas RFC 3339 con zona horaria explícita (por ejemplo, `2026-11-24T00:00:00-03:00`).
- Rutas relativas a la raíz del paquete.
- `null` solo donde el schema lo permite. Un campo ausente y un campo nulo no son equivalentes.
- Extensiones propietarias solo con el prefijo `x_`.

## 5. Grilla y Bloque

### 5.1 Concepto

- Un **bloque** es una marca dentro de la grilla, como "BREAK 1" o "MEDIO LOCAL". El bloque programático es siempre el bloque reservado `PROGRAMMATIC`.
- Una **grilla** es la secuencia ordenada de bloques que forma el loop de una pantalla. La grilla define la playlist principal asociada al dispositivo. Un bloque puede aparecer varias veces en la misma grilla.
- Una **playlist** es el conjunto de medios que alimenta un bloque, dirigido a pantallas específicas o a tags de pantalla.

Ejemplo, grilla **ESTÁNDAR**:

| Posición | Bloque | Qué se reproduce |
|---|---|---|
| 1 | BREAK 1 | siguiente medio de la playlist del bloque BREAK 1 para esta pantalla |
| 2 | BREAK 2 | siguiente medio de la playlist del bloque BREAK 2 |
| 3 | MEDIO LOCAL | siguiente medio de la playlist del bloque MEDIO LOCAL |
| 4 | PROGRAMMATIC | request al ad server de la SSP |
| 5 | PROGRAMMATIC | segundo request seguido |

Al terminar la posición 5, el ciclo vuelve a empezar en la posición 1.

### 5.2 Reglas

1. Cada pantalla tiene exactamente una grilla (`screens[].gridId`). Las grillas por horario o día (dayparting) quedan fuera de la v1.3.
2. `grids[].slots` es una lista ordenada de `{position, blockId}`, con posiciones únicas a partir de 1. El mismo `blockId` puede repetirse.
3. Cada bloque tiene un `blockType`:
   - `content`: alimentado por las playlists del paquete;
   - `programmatic`: exclusivo del bloque reservado `PROGRAMMATIC` (sección 5.4).
4. Una playlist tiene un `blockId` de contenido y un destino: `screenIds`, `screenTagIds` o ambos (al menos uno, no vacío). Con `screenTagIds`, la playlist se aplica a toda pantalla que tenga al menos uno de los tags.
5. **Playlist resuelta** de una pantalla para un bloque: el conjunto de playlists activas de ese bloque cuyo destino incluye la pantalla.
6. **Rotación:** cada aparición de un bloque de contenido en la grilla consume el siguiente medio de la playlist resuelta, en el orden de `position`, y vuelve al inicio cuando la lista termina. Dos apariciones seguidas del mismo bloque reproducen dos medios seguidos.
7. **Duración** de cada reproducción: `items[].durationSeconds`, si no `assets[].durationSeconds`, si no `blocks[].slotDurationSeconds`. *(Propuesta por confirmar.)*
8. Ninguna playlist puede apuntar al bloque `PROGRAMMATIC`.

### 5.3 CMS sin el concepto de grilla (modo DEFAULT)

Para que todo paquete tenga la misma estructura, un CMS que no trabaja con grillas y bloques exporta:

```jsonc
// manifest.json
{ "gridMode": "default", "...": "..." }

// grids.json
[{ "gridId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT",
   "slots": [{ "position": 1, "blockId": "DEFAULT" }] }]

// blocks.json
[{ "blockId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT", "blockType": "content" }]
```

Todas las pantallas reciben `gridId: "DEFAULT"` y todas las playlists reciben `blockId: "DEFAULT"`. El loop de la pantalla pasa a ser simplemente su playlist resuelta, como ocurre hoy en esos CMS.

El campo `gridMode` informa a quien importa si la grilla es real (`native`) o sintética (`default`). Con `default`, el validador exige exactamente una grilla y un bloque, ambos con ID `DEFAULT`.

### 5.4 Bloque PROGRAMMATIC (estandarizado)

El bloque programático es el mismo en todos los CMS, para que cualquier paquete se lea de la misma forma:

```json
{ "blockId": "PROGRAMMATIC", "organizationId": "ORG-001", "name": "PROGRAMMATIC",
  "blockType": "programmatic", "slotDurationSeconds": 15 }
```

1. `blockId` y `name` son siempre `PROGRAMMATIC`. Un CMS que llame a este espacio de otra forma internamente (por ejemplo, "ANUNCIO PROGRAMÁTICO") lo exporta con el nombre estándar.
2. `blockType: programmatic` solo se acepta en este bloque, y el ID `PROGRAMMATIC` solo se acepta con este tipo.
3. **No lleva medios.** Los creativos quedan en la DSP; en una migración de CMS se descargan nuevamente desde el ad server. Ninguna playlist puede apuntar a este bloque.
4. **Cada aparición en la grilla es un request** del CMS al ad server de la SSP. En la grilla ESTÁNDAR, las posiciones 4 y 5 significan dos requests por loop. El validador informa este conteo por grilla.
5. `slotDurationSeconds`, cuando está presente, indica la duración del spot solicitado.
6. El bloque se declara una sola vez en `blocks.json`, con el `organizationId` del publisher, y se reutiliza en cualquier grilla del paquete.

### 5.5 Puntos abiertos para discutir

- **Varias playlists en el mismo bloque y pantalla:** cuando dos playlists activas alcanzan la misma pantalla en el mismo bloque (una por tag, otra por pantalla), ¿se concatenan, se intercalan o gana la más específica (por pantalla)? Propuesta inicial: la dirigida por `screenIds` tiene prioridad sobre la dirigida por tag.
- **Peso y frecuencia:** ¿un medio debe poder reproducirse más veces que otro dentro del bloque (campo `weight`)?
- **Duración del slot:** ¿la duración del bloque es fija (corta o completa el medio) o solo una referencia?
- **Bloques compartidos entre organizaciones:** ¿un bloque puede usarse en grillas de organizaciones distintas de la misma red?
- **Dayparting:** cuando llegue, ¿será una agenda de grillas por pantalla o ventanas de validez dentro de los bloques?
- **Nombre reservado:** ¿debe prohibirse el ID `DEFAULT` en el modo `native` para evitar ambigüedad?
- **Programático en el modo DEFAULT:** ¿un CMS sin grilla, pero con requests programáticos, debe poder exportar la grilla DEFAULT con posiciones `PROGRAMMATIC`? Hoy el modo DEFAULT acepta solo el bloque DEFAULT.
- **Parámetros del request:** ¿el bloque debe declarar información para el request (por ejemplo, formatos aceptados, duración mínima y máxima), o eso queda en la configuración de la SSP?

## 6. Entidades y relaciones

```text
Organization ──< Location ──< Screen ──> Grid ── slots ──> Block
      │                          │                          ▲
      ├──< User                  ├── tagIds ─┐              │
      ├──< Asset                 │           ▼              │
      │                          │          Tag             │
      │                          └── Inventory (opcional)   │
      └── Playlist ── blockId ──────────────────────────────┘
          ├── destino: screenIds / screenTagIds
          └── items ──> Asset
```

| Archivo | Clave | Obligatorios | Referencias |
|---|---|---|---|
| `organizations` | `organizationId` | legalName, country | parentOrganizationId |
| `locations` | `locationId` | organizationId, name, address, city, state, country, latitude, longitude | organizationId, tagIds |
| `screens` | `screenId` | locationId, gridId, name, screenType, status, width, height, unit | locationId, gridId, tagIds |
| `users` | `userId` | organizationId, name, email, role | organizationId, locationIds, screenIds |
| `tags` | `tagId` | name | — |
| `assets` | `assetId` | organizationId, fileName, mimeType, fileSize, storage, uri | organizationId, tagIds |
| `grids` | `gridId` | organizationId, name, slots | organizationId, slots[].blockId |
| `blocks` | `blockId` | organizationId, name, blockType | organizationId |
| `playlists` | `playlistId` | name, blockId, items, status, y screenIds o screenTagIds | blockId, screenIds, screenTagIds, items[].assetId |
| `inventory` | `inventoryId` | screenId, commercialName | screenId, tagIds |

## 7. Reglas de consistencia del paquete

**Errores** (paquete inválido):

1. Archivo declarado en el manifiesto que no existe, está fuera del paquete o tiene ruta absoluta.
2. Archivo obligatorio ausente en el manifiesto.
3. `publisherId` inexistente en `organizations`.
4. ID duplicado dentro de una colección.
5. Referencia que no se resuelve (organización, ubicación, pantalla, grilla, bloque, tag, asset).
6. Ciclo en la jerarquía de organizaciones.
7. Posiciones duplicadas en `grids[].slots` o en `playlists[].items`.
8. `gridMode: default` sin exactamente una grilla y un bloque `DEFAULT`.
9. Medio `package` ausente, con tamaño distinto de `fileSize` o checksum que no coincide.
10. Checksum del manifiesto que no coincide.

**Advertencias** (paquete válido que merece atención):

- Bloque `content` presente en la grilla de una pantalla sin ninguna playlist activa que lo alimente para esa pantalla.
- Playlist dirigida a una pantalla cuya grilla no contiene el bloque de la playlist.
- Tag usado como destino que no está en ninguna pantalla.
- Grilla no asociada a ninguna pantalla.
- Posiciones de slot no consecutivas.
- Carpeta de medios con más de 1.000 archivos.
- Archivo sin checksum en el manifiesto.

## 8. Validador de referencia

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py ruta/del/paquete --lang es
```

Devuelve código 0 para un paquete válido y 1 para uno inválido, con la lista de errores y advertencias por archivo y posición. Los mensajes pueden mostrarse en portugués, inglés o español con `--lang pt|en|es`.

## 9. Registro de validación de la v1.3

Ejecutado el 26/11/2026 con jsonschema 4.26.0 y verificación de formatos activada:

- Los once schemas fueron validados contra el metaschema Draft 2020-12.
- **Paquete nativo** (grilla ESTÁNDAR con BREAK 1, BREAK 2, MEDIO LOCAL y PROGRAMMATIC dos veces; grilla ASCENSOR; playlists por tag y por pantalla; medios en `media/<org>/<AAAA-MM>/`): válido, sin advertencias.
- **Paquete DEFAULT** (CMS sin grilla): válido, sin advertencias.
- **Escala:** paquete con 5.003 pantallas y 3.006 medios reales en subcarpetas validado en aproximadamente 1 segundo.
- 18 pruebas negativas detectadas como error. Las cuatro nuevas de la v1.3: bloque programático con nombre propio, con ID propio, ID reservado usado como contenido y playlist que apunta a PROGRAMMATIC. Las demás incluyen pantalla sin grilla, grilla inexistente, slot con bloque inexistente, posición duplicada en la grilla, grilla vacía, playlist sin bloque, playlist sin destino, tag de destino inexistente, `blockType` inválido, manifiesto sin `gridMode` y modo DEFAULT inconsistente. Además, 2 pruebas de advertencia: bloque sin cobertura y playlist fuera de la grilla de la pantalla.

Esto no equivale a la aprobación por parte de ABOOH ni a pruebas con exportaciones reales de CMS de terceros.

## 10. Changelog

**1.3.0 (26/11/2026)**
- Bloque programático estandarizado: ID y nombre reservados `PROGRAMMATIC`, sin medios; cada aparición en la grilla equivale a un request al ad server de la SSP.
- `playlists.blockId` no acepta `PROGRAMMATIC`.
- Se eliminó la propuesta de playlist de respaldo en el bloque programático.
- Validador: informa la cantidad de requests programáticos por loop de cada grilla.
- Alcance explicitado: CMS-IF es exclusivo para CMS de DOOH.
- Documentación oficial en portugués, inglés y español; descripciones de los schemas en inglés; validador con mensajes en los tres idiomas (`--lang`).

**1.2.0 (26/11/2026)**
- Nuevos archivos obligatorios `grids.json` y `blocks.json`.
- `screens`: nuevo campo obligatorio `gridId`.
- `playlists`: nuevo campo obligatorio `blockId`; destino por `screenIds` y/o `screenTagIds` (al menos uno); se eliminó el `tagIds` descriptivo de la playlist para evitar confusión con el destino por tag.
- `manifest`: nuevo campo obligatorio `gridMode` (`native` o `default`).
- Modo DEFAULT para CMS sin grilla ni bloque.
- Recomendación de subcarpetas en `media/` y advertencia por encima de 1.000 archivos por carpeta.
- Validador: reglas de grilla, bloque, cobertura, destino por tag y volumen de carpetas.

**1.1.0 (26/11/2026)**
- Extensiones con prefijo `x_`; `originalRole`; `storage` de medios; playlists solo con `items`; precio opcional; tipos de pantalla ampliados; `locations.tags` renombrado a `tagIds`; checksum SHA-256 de los bytes.

**1.0.0 (24/11/2026)** — consolidación inicial.

## 11. Pendientes

- Puntos abiertos de Grilla y Bloque (sección 5.5).
- Definir las URLs oficiales de los `$id` de los schemas en el repositorio `ABOOHBRASIL/CMS-IF` (hoy ilustrativas, en `cms-if.example`).
- Definir la composición del comité técnico y el procedimiento de envío a la Dirección.
- Definir cómo reconocer públicamente a quienes adopten el guideline.
- Evaluar si el manifiesto debe identificar el CMS exportador.
- Política de retención y seguridad de los paquetes exportados.

## 12. Glosario

- **CMS:** sistema de gestión de contenidos.
- **CMS-IF:** CMS Interchange Format, formato de intercambio de datos de CMS de DOOH.
- **DOOH:** Digital Out of Home, medios digitales en ambientes físicos fuera del hogar.
- **Publisher:** organización responsable del inventario y de los datos exportados.
- **Grilla:** secuencia ordenada de bloques que forma el loop de una pantalla.
- **Bloque:** marca dentro de la grilla, alimentada por playlists.
- **Bloque PROGRAMMATIC:** bloque reservado que marca un request al ad server de la SSP.
- **Playlist:** medios que alimentan un bloque en un conjunto de pantallas.
- **Playlist resuelta:** medios que efectivamente se aplican a una pantalla en un bloque.
- **Modo DEFAULT:** representación sintética de grilla y bloque para CMS sin ese concepto.
- **Extensión `x_`:** campo propietario de un CMS.
- **Proof of Play:** registro de exhibición efectiva; fuera del alcance.

## Anexo A. Schemas JSON v1.3.0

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

## Anexo B. Validador `tools/cmsif_validate.py`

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

**Fin del documento.**

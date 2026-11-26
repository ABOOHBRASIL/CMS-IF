# CMS-IF — Especificação v1.3.0

**CMS-IF significa CMS Interchange Format (Content Management System Interchange Format).**
**Versão:** 1.3.0 (rascunho para o comitê técnico)
**Data:** 26 de novembro de 2026
**Autores:** Christian Pinheiro, Diretor de Tecnologia da ABOOH (autor); Luiz Patriani (coautor)
**Natureza:** guideline recomendado da ABOOH, de adoção voluntária e gradual
**Escopo:** exclusivo para CMS de DOOH (Digital Out of Home)
**Status:** decisões técnicas tomadas pelos autores; aprovação formal da versão cabe à Diretoria da ABOOH.

> Este documento também está disponível em inglês (`docs/en/CMS-IF.md`) e espanhol (`docs/es/CMS-IF.md`).

> Esta versão substitui a 1.2.0. A novidade é a padronização do **bloco PROGRAMMATIC** (seção 5.4), reservado e igual em todos os CMS. Grade e Bloco estão na seção 5 e as subpastas de mídia na seção 4.2. Os schemas completos estão no Anexo A e o validador no Anexo B. A apresentação comercial acompanha o pacote em PDF, nos três idiomas.

## 1. Resumo

O CMS-IF é um formato de exportação de dados **específico para CMS de DOOH** (Digital Out of Home), ou seja, os sistemas que gerenciam redes de telas digitais físicas usadas por publishers para exibir mídia e publicidade em ambientes fora de casa. O foco é backup, preservação, portabilidade e governança informacional do publisher. O padrão não se destina a CMS de outros segmentos nem a usos de sinalização digital sem finalidade de mídia DOOH. Também não é CMS, ad server, protocolo de entrega nem registro de execução.

O pacote é uma pasta com o manifesto, nove arquivos obrigatórios e um arquivo opcional de inventário comercial, todos em JSON UTF-8 e descritos por JSON Schema Draft 2020-12. As mídias podem ir dentro do pacote, em subpastas de `media/`, ou ficar em URI externa.

## 2. Decisões vigentes

### 2.1 Governança

| Tema | Decisão |
|---|---|
| Natureza institucional | Guideline recomendado da ABOOH. Pode evoluir para padrão técnico em versão futura. |
| Publicação oficial | Repositório GitHub da ABOOH (`github.com/ABOOHBRASIL/CMS-IF`), com schemas, exemplos, validador e changelog. |
| Adoção | Voluntária e gradual. |
| Aprovação de versões | O comitê técnico propõe; a Diretoria da ABOOH aprova. |

### 2.2 Técnica

| Tema | Decisão |
|---|---|
| Grade e Bloco | Toda tela tem uma grade fixa (`gridId`). A grade é uma sequência de blocos, com repetição permitida, e define a playlist principal do dispositivo. |
| Bloco programático | Bloco reservado `PROGRAMMATIC`, com ID e nome fixos em todos os CMS. Não carrega mídias; cada ocorrência na grade representa um request do CMS ao ad server da SSP. |
| Mídia por bloco | A playlist aponta para um bloco de conteúdo e é direcionada a telas (`screenIds`), a tags de tela (`screenTagIds`) ou a ambos. Uma tag funciona como um conjunto de telas. |
| CMS sem grade | Obrigatório exportar a grade `DEFAULT` com um único bloco `DEFAULT`, e o manifesto declara `gridMode: "default"`. |
| Subpastas de mídia | Estrutura livre dentro de `media/`. Recomendação: `media/<organizationId>/<AAAA-MM>/arquivo`, com até 1.000 arquivos por pasta. |
| Extensões proprietárias | Aceitas somente com prefixo `x_`. |
| E-mail de usuários | Obrigatório. O publisher responde pelo tratamento desse dado pessoal, conforme a LGPD e a legislação de proteção de dados aplicável (ex.: GDPR). |
| Identificadores | Únicos por tipo de entidade e estáveis entre exportações. |
| Papéis de usuário | `owner`, `admin`, `operator`, `viewer`, mais `originalRole` opcional. |
| Mídia | `storage` obrigatório: `package` (em `media/`) ou `external` (URI `https://`). |
| Empacotamento | Pasta solta. |
| Checksum | SHA-256 dos bytes de cada arquivo, sem o próprio manifesto. |
| Playlists | Apenas `items` (asset, posição, duração). |
| Preço no inventário | Opcional; quando presente, exige `currency` e `priceModel`. |
| Tipos de tela | Inclui `elevator_display`, `menu_board`, `wayfinding` e `other` (com `screenTypeDescription`). |
| Idioma | Campos e valores em inglês. Documentação oficial em português, inglês e espanhol, com o mesmo conteúdo. |

## 3. Escopo

O CMS-IF se aplica **exclusivamente a CMS de DOOH**.

**Inclui:** organizações e hierarquia, locais físicos georreferenciados, telas digitais físicas, usuários e papéis (sem credenciais), tags, metadados de assets, grades, blocos, playlists declaradas, inventário comercial opcional e metadados do pacote.

**Exclui:** inventário web, mobile, OTT ou qualquer slot não físico; VAST, ad serving e compra programática; Proof of Play, logs de execução e telemetria; métricas de audiência e performance; senhas, tokens e segredos; binários de mídia dentro do JSON. O bloco `PROGRAMMATIC` apenas **marca** na grade as posições em que o CMS faz request ao ad server da SSP; os criativos ficam na DSP e a entrega continua fora do escopo.

## 4. Estrutura do pacote

### 4.1 Arquivos

```text
pacote-cms-if/
├── manifest.json          # obrigatório
├── organizations.json     # obrigatório
├── locations.json         # obrigatório
├── screens.json           # obrigatório
├── users.json             # obrigatório
├── tags.json              # obrigatório
├── assets.json            # obrigatório (array vazio é permitido)
├── grids.json             # obrigatório
├── blocks.json            # obrigatório
├── playlists.json         # obrigatório (array vazio é permitido)
├── inventory.json         # opcional
└── media/                 # opcional, para assets com storage "package"
    ├── ORG-001/
    │   ├── 2026-10/institucional-fallback.mp4
    │   └── 2026-11/break-1-vinheta.mp4
    └── ORG-002/
        └── 2026-11/oferta-loja-pr.mp4
```

### 4.2 Subpastas de mídia

Redes de DOOH podem ter centenas ou milhares de mídias. Para manter o pacote navegável e evitar pastas com volume excessivo de arquivos:

- A árvore dentro de `media/` é livre; o campo `uri` de cada asset aponta o caminho completo (ex.: `media/ORG-001/2026-11/break-1-vinheta.mp4`).
- Recomendação: `media/<organizationId>/<AAAA-MM>/<arquivo>`, usando o mês de cadastro da mídia no CMS.
- Recomendação: no máximo **1.000 arquivos por pasta**. Acima disso, o validador emite aviso; o exportador pode subdividir (ex.: `2026-11/a/`, `2026-11/b/`).
- Caminhos absolutos e `..` são proibidos. Nomes de arquivo podem se repetir em pastas diferentes, pois a identidade da mídia é o `assetId`.

### 4.3 Convenções

- JSON UTF-8 válido (RFC 8259). Cada arquivo de entidade é um array.
- Datas RFC 3339 com fuso explícito (ex.: `2026-11-24T00:00:00-03:00`).
- Caminhos relativos à raiz do pacote.
- `null` só onde o schema permite. Campo ausente e campo nulo não são equivalentes.
- Extensões proprietárias somente com prefixo `x_`.

## 5. Grade e Bloco

### 5.1 Conceito

- **Bloco** é uma marcação dentro da grade, como "BREAK 1" ou "MIDIA LOCAL". O bloco programático é sempre o bloco reservado `PROGRAMMATIC`.
- **Grade** é a sequência ordenada de blocos que forma o loop de uma tela. A grade define a playlist principal associada ao dispositivo. Um bloco pode aparecer várias vezes na mesma grade.
- **Playlist** é o conjunto de mídias que abastece um bloco, direcionado a telas específicas ou a tags de tela.

Exemplo, grade **PADRÃO**:

| Posição | Bloco | O que toca |
|---|---|---|
| 1 | BREAK 1 | próxima mídia da playlist do bloco BREAK 1 para esta tela |
| 2 | BREAK 2 | próxima mídia da playlist do bloco BREAK 2 |
| 3 | MIDIA LOCAL | próxima mídia da playlist do bloco MIDIA LOCAL |
| 4 | PROGRAMMATIC | request ao ad server da SSP |
| 5 | PROGRAMMATIC | segundo request seguido |

Ao fim da posição 5, o ciclo recomeça na posição 1.

### 5.2 Regras

1. Cada tela tem exatamente uma grade (`screens[].gridId`). Grades por horário ou dia (dayparting) ficam fora da v1.3.
2. `grids[].slots` é uma lista ordenada de `{position, blockId}`, com posições únicas a partir de 1. O mesmo `blockId` pode se repetir.
3. Cada bloco tem `blockType`:
   - `content`: abastecido pelas playlists do pacote;
   - `programmatic`: exclusivo do bloco reservado `PROGRAMMATIC` (seção 5.4).
4. Uma playlist tem um `blockId` de conteúdo e um alvo: `screenIds`, `screenTagIds` ou ambos (pelo menos um, não vazio). Com `screenTagIds`, a playlist vale para toda tela que tenha ao menos uma das tags.
5. **Playlist resolvida** de uma tela para um bloco: o conjunto de playlists ativas daquele bloco cujo alvo inclui a tela.
6. **Rotação:** cada ocorrência de um bloco de conteúdo na grade consome a próxima mídia da playlist resolvida, na ordem de `position`, voltando ao início quando a lista acaba. Duas ocorrências seguidas do mesmo bloco tocam duas mídias seguidas.
7. **Duração** de cada execução: `items[].durationSeconds`, senão `assets[].durationSeconds`, senão `blocks[].slotDurationSeconds`. *(Proposta a confirmar.)*
8. Nenhuma playlist pode apontar para o bloco `PROGRAMMATIC`.

### 5.3 CMS sem o conceito de grade (modo DEFAULT)

Para que todo pacote tenha a mesma estrutura, um CMS que não trabalha com grade e bloco exporta:

```jsonc
// manifest.json
{ "gridMode": "default", "...": "..." }

// grids.json
[{ "gridId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT",
   "slots": [{ "position": 1, "blockId": "DEFAULT" }] }]

// blocks.json
[{ "blockId": "DEFAULT", "organizationId": "ORG-001", "name": "DEFAULT", "blockType": "content" }]
```

Todas as telas recebem `gridId: "DEFAULT"` e todas as playlists recebem `blockId: "DEFAULT"`. O loop da tela passa a ser simplesmente a sua playlist resolvida, como acontece hoje nesses CMS.

O campo `gridMode` informa a quem importa se a grade é real (`native`) ou sintética (`default`). Com `default`, o validador exige exatamente uma grade e um bloco, ambos com ID `DEFAULT`.

### 5.4 Bloco PROGRAMMATIC (padronizado)

O bloco programático é o mesmo em todos os CMS, para que qualquer pacote seja lido da mesma forma:

```json
{ "blockId": "PROGRAMMATIC", "organizationId": "ORG-001", "name": "PROGRAMMATIC",
  "blockType": "programmatic", "slotDurationSeconds": 15 }
```

1. `blockId` e `name` são sempre `PROGRAMMATIC`. Um CMS que chame esse espaço de outra forma internamente (ex.: "ANUNCIO PROGRAMATICO") exporta com o nome padrão.
2. `blockType: programmatic` só é aceito nesse bloco, e o ID `PROGRAMMATIC` só é aceito com esse tipo.
3. **Não carrega mídias.** Os criativos ficam na DSP; numa migração de CMS eles são baixados novamente do ad server. Nenhuma playlist pode apontar para esse bloco.
4. **Cada ocorrência na grade é um request** do CMS ao ad server da SSP. Na grade PADRÃO, as posições 4 e 5 significam dois requests por loop. O validador informa essa contagem por grade.
5. `slotDurationSeconds`, quando presente, indica a duração do spot solicitado.
6. O bloco é declarado uma única vez em `blocks.json`, com `organizationId` do publisher, e reutilizado em qualquer grade do pacote.

### 5.5 Pontos em aberto para discutirmos

- **Várias playlists no mesmo bloco e tela:** quando duas playlists ativas atingem a mesma tela no mesmo bloco (uma por tag, outra por tela), elas se concatenam, se intercalam ou a mais específica (por tela) vence? Proposta inicial: a direcionada por `screenIds` tem prioridade sobre a por tag.
- **Peso e frequência:** uma mídia deve poder tocar mais vezes que outra dentro do bloco (campo `weight`)?
- **Duração do slot:** a duração do bloco é fixa (corta ou completa a mídia) ou apenas referência?
- **Blocos compartilhados entre organizações:** um bloco pode ser usado em grades de organizações diferentes da mesma rede?
- **Dayparting:** quando entrar, será agenda de grades por tela ou janelas de validade dentro dos blocos?
- **Nome reservado:** o ID `DEFAULT` deve ser proibido no modo `native` para evitar ambiguidade?
- **Programático no modo DEFAULT:** um CMS sem grade, mas com requests programáticos, deve poder exportar a grade DEFAULT com posições `PROGRAMMATIC`? Hoje o modo DEFAULT aceita apenas o bloco DEFAULT.
- **Parâmetros do request:** o bloco deve declarar informações para o request (ex.: formatos aceitos, duração mínima e máxima), ou isso fica na configuração da SSP?

## 6. Entidades e relações

```text
Organization ──< Location ──< Screen ──> Grid ── slots ──> Block
      │                          │                          ▲
      ├──< User                  ├── tagIds ─┐              │
      ├──< Asset                 │           ▼              │
      │                          │          Tag             │
      │                          └── Inventory (opcional)   │
      └── Playlist ── blockId ──────────────────────────────┘
          ├── alvo: screenIds / screenTagIds
          └── items ──> Asset
```

| Arquivo | Chave | Obrigatórios | Referências |
|---|---|---|---|
| `organizations` | `organizationId` | legalName, country | parentOrganizationId |
| `locations` | `locationId` | organizationId, name, address, city, state, country, latitude, longitude | organizationId, tagIds |
| `screens` | `screenId` | locationId, gridId, name, screenType, status, width, height, unit | locationId, gridId, tagIds |
| `users` | `userId` | organizationId, name, email, role | organizationId, locationIds, screenIds |
| `tags` | `tagId` | name | — |
| `assets` | `assetId` | organizationId, fileName, mimeType, fileSize, storage, uri | organizationId, tagIds |
| `grids` | `gridId` | organizationId, name, slots | organizationId, slots[].blockId |
| `blocks` | `blockId` | organizationId, name, blockType | organizationId |
| `playlists` | `playlistId` | name, blockId, items, status, e screenIds ou screenTagIds | blockId, screenIds, screenTagIds, items[].assetId |
| `inventory` | `inventoryId` | screenId, commercialName | screenId, tagIds |

## 7. Regras de consistência do pacote

**Erros** (pacote inválido):

1. Arquivo declarado no manifesto inexistente, fora do pacote ou com caminho absoluto.
2. Arquivo obrigatório ausente no manifesto.
3. `publisherId` inexistente em `organizations`.
4. ID duplicado dentro de uma coleção.
5. Referência que não resolve (organização, local, tela, grade, bloco, tag, asset).
6. Ciclo na hierarquia de organizações.
7. Posições duplicadas em `grids[].slots` ou em `playlists[].items`.
8. `gridMode: default` sem exatamente uma grade e um bloco `DEFAULT`.
9. Mídia `package` ausente, com tamanho diferente de `fileSize` ou checksum divergente.
10. Checksum do manifesto que não confere.

**Avisos** (pacote válido, mas merece atenção):

- Bloco `content` presente na grade de uma tela sem nenhuma playlist ativa que o abasteça para essa tela.
- Playlist direcionada a uma tela cuja grade não contém o bloco da playlist.
- Tag usada como alvo que não está em nenhuma tela.
- Grade não associada a nenhuma tela.
- Posições de slot não consecutivas.
- Pasta de mídia com mais de 1.000 arquivos.
- Arquivo sem checksum no manifesto.

## 8. Validador de referência

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py caminho/do/pacote --lang pt
```

Retorna código 0 para pacote válido e 1 para inválido, listando erros e avisos com arquivo e posição. As mensagens podem ser exibidas em português, inglês ou espanhol com `--lang pt|en|es`.

## 9. Registro de validação da v1.3

Executado em 26/11/2026 com jsonschema 4.26.0 e checagem de formatos ativada:

- Os onze schemas foram validados contra o metaschema Draft 2020-12.
- **Pacote nativo** (grade PADRÃO com BREAK 1, BREAK 2, MIDIA LOCAL e PROGRAMMATIC duas vezes; grade ELEVADOR; playlists por tag e por tela; mídias em `media/<org>/<AAAA-MM>/`): válido, sem avisos.
- **Pacote DEFAULT** (CMS sem grade): válido, sem avisos.
- **Escala:** pacote com 5.003 telas e 3.006 mídias reais em subpastas validado em cerca de 1 segundo.
- 18 testes negativos detectados como erro. Os quatro novos da v1.3: bloco programático com nome próprio, com ID próprio, ID reservado usado como conteúdo e playlist apontando para PROGRAMMATIC. Os demais incluem tela sem grade, grade inexistente, slot com bloco inexistente, posição duplicada na grade, grade vazia, playlist sem bloco, playlist sem alvo, tag de alvo inexistente, `blockType` inválido, manifesto sem `gridMode` e modo DEFAULT inconsistente. Mais 2 testes de aviso: bloco sem cobertura e playlist fora da grade da tela.

Isso não equivale à aprovação pela ABOOH nem a testes com exportações reais de CMS de terceiros.

## 10. Changelog

**1.3.0 (26/11/2026)**
- Bloco programático padronizado: ID e nome reservados `PROGRAMMATIC`, sem mídias, cada ocorrência na grade equivale a um request ao ad server da SSP.
- `playlists.blockId` não aceita `PROGRAMMATIC`.
- Removida a proposta de playlist de fallback em bloco programático.
- Validador: informa o número de requests programáticos por loop de cada grade.
- Escopo explicitado: o CMS-IF é exclusivo para CMS de DOOH.
- Documentação oficial em português, inglês e espanhol; descrições dos schemas em inglês; validador com mensagens nos três idiomas (`--lang`).

**1.2.0 (26/11/2026)**
- Novos arquivos obrigatórios `grids.json` e `blocks.json`.
- `screens`: novo campo obrigatório `gridId`.
- `playlists`: novo campo obrigatório `blockId`; alvo por `screenIds` e/ou `screenTagIds` (pelo menos um); removido `tagIds` descritivo da playlist para evitar confusão com o alvo por tag.
- `manifest`: novo campo obrigatório `gridMode` (`native` ou `default`).
- Modo DEFAULT para CMS sem grade e bloco.
- Recomendação de subpastas em `media/` e aviso acima de 1.000 arquivos por pasta.
- Validador: regras de grade, bloco, cobertura, alvo por tag e volume de pastas.

**1.1.0 (26/11/2026)**
- Extensões com prefixo `x_`; `originalRole`; `storage` de mídia; playlists só com `items`; preço opcional; tipos de tela ampliados; `locations.tags` renomeado para `tagIds`; checksum SHA-256 dos bytes.

**1.0.0 (24/11/2026)** — consolidação inicial.

## 11. Pendências

- Pontos em aberto de Grade e Bloco (seção 5.5).
- Definir as URLs oficiais dos `$id` dos schemas no repositório `ABOOHBRASIL/CMS-IF` (hoje ilustrativas, em `cms-if.example`).
- Definir a composição do comitê técnico e o rito de envio à Diretoria.
- Definir como reconhecer publicamente quem adotar o guideline.
- Avaliar se o manifesto deve identificar o CMS exportador.
- Política de retenção e segurança dos pacotes exportados.

## 12. Glossário

- **CMS:** sistema de gerenciamento de conteúdo.
- **CMS-IF:** CMS Interchange Format, formato de intercâmbio de dados de CMS de DOOH.
- **DOOH:** Digital Out of Home, mídia digital em ambientes físicos fora de casa.
- **Publisher:** organização responsável pelo inventário e pelos dados exportados.
- **Grade:** sequência ordenada de blocos que forma o loop de uma tela.
- **Bloco:** marcação dentro da grade, abastecida por playlists.
- **Bloco PROGRAMMATIC:** bloco reservado que marca um request ao ad server da SSP.
- **Playlist:** mídias que abastecem um bloco em um conjunto de telas.
- **Playlist resolvida:** mídias que efetivamente valem para uma tela em um bloco.
- **Modo DEFAULT:** representação sintética de grade e bloco para CMS sem esse conceito.
- **Extensão `x_`:** campo proprietário de um CMS.
- **Proof of Play:** registro de exibição efetiva; fora do escopo.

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

**Fim do documento.**

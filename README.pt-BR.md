# CMS-IF · CMS Interchange Format

**[English](README.md)** · **[Português](README.pt-BR.md)** · **[Español](README.es.md)**

Formato aberto de intercâmbio de dados para **CMS de DOOH** (Digital Out of Home). Guideline recomendado da ABOOH.

> **Escopo:** o CMS-IF é exclusivo para CMS de DOOH, os sistemas que gerenciam redes de telas digitais físicas usadas por publishers para exibir mídia e publicidade. Não se destina a CMS de outros segmentos.

O CMS-IF permite que o publisher de DOOH exporte os dados completos da sua rede de telas (organizações, locais, telas, usuários, mídias, grades, blocos e playlists) de um CMS e importe em qualquer CMS compatível. O publisher ganha liberdade de escolha; o CMS compatível ganha credibilidade.

**Versão atual:** 1.3.0 (rascunho para o comitê técnico)
**Autores:** Christian Pinheiro, Diretor de Tecnologia da ABOOH (autor, cp@admooh.com); Luiz Patriani (coautor, luiz@admooh.com)

## Documentação

Toda a documentação está disponível em três idiomas, com o mesmo conteúdo.

| | English | Português | Español |
|---|---|---|---|
| Especificação | [docs/en/CMS-IF.md](docs/en/CMS-IF.md) | [docs/pt-BR/CMS-IF.md](docs/pt-BR/CMS-IF.md) | [docs/es/CMS-IF.md](docs/es/CMS-IF.md) |
| Apresentação (PDF) | [Presentation](docs/en/CMS-IF_Presentation_ABOOH.pdf) | [Apresentação](docs/pt-BR/CMS-IF_Apresentacao_ABOOH.pdf) | [Presentación](docs/es/CMS-IF_Presentacion_ABOOH.pdf) |

Nomes de campos, valores fixos e descrições dos schemas são sempre em inglês.

## Conteúdo do repositório

| Caminho | Descrição |
|---|---|
| `docs/<idioma>/` | Especificação e apresentação em `en`, `pt-BR` e `es` |
| `schemas/` | JSON Schemas, Draft 2020-12 (11 arquivos) |
| `examples/native/` | Pacote de um CMS com grade e bloco |
| `examples/default/` | Pacote de um CMS sem grade (modo DEFAULT) |
| `tools/cmsif_validate.py` | Validador de referência |
| `tools/build_schemas.py`, `tools/build_examples.py` | Geradores dos schemas e exemplos |

## Validar um pacote

```bash
pip install jsonschema rfc3339-validator
python3 tools/cmsif_validate.py examples/native --lang pt
```

Mensagens disponíveis em inglês (`en`), português (`pt`) e espanhol (`es`). Código de saída 0 significa válido; 1 significa que há erros.

# QGIS FTTH Expert — OpenClaw Skill

**ID:** `qgis-ftth-expert`
**Version:** 2.0
**Author:** Mustafa M M Elaham
**Description:** Comprehensive QGIS + FTTH automation skill with full PyQGIS knowledge base. Not limited commands — dynamic code generation with reasoning.

## What This Skill Does

This skill turns Kimi Claw (local OpenClaw) into a QGIS expert that:
- **Reads** your natural language request
- **Plans** the solution using PyQGIS knowledge
- **Writes** correct code dynamically (not from a limited list)
- **Executes** directly on your PC via QGIS Python
- **Returns** results instantly (no API, no rate limits)

## Key Difference from Limited Command Skills

| Limited Commands | This Expert Skill |
|-----------------|-------------------|
| 20 fixed commands | **Unlimited** — solves any PyQGIS problem |
| Keyword matching | **Reasoning + planning + code generation** |
| Breaks on new requests | **Adapts to any FTTH workflow** |
| Pre-written code | **Dynamic code written for each request** |

## How It Works

1. You speak/type: "Find poles outside coverage zones and save them"
2. Skill reads PyQGIS knowledge base
3. Plans: selectbylocation → invert → save
4. Generates correct code
5. Executes via QGIS Python
6. Returns: "47 poles outside zones. Saved to 'poles_outside' layer."

## Requirements

- QGIS 3.28+ installed on PC
- Kimi Claw Desktop (local OpenClaw) deployed
- Windows (paths configured for typical QGIS install)

## Files

| File | Purpose |
|------|---------|
| `root.md` | This file — skill metadata |
| `qgis_api_reference.md` | Complete PyQGIS API knowledge base (read by AI) |
| `ftth_patterns.md` | FTTH-specific patterns, calculations, workflows |
| `call.py` | Entry point — reasoning + code generation + execution |

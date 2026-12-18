# Changelog

## 5.3.0 — 2026-12-12

- Lists what the catalog gives its clients audience (WECP api 12); no status is assumed
- Tag badges show the tag's abbreviation

## 5.2.1 — 2026-12-12

- The tests live under `test/`, with one Python file at the root for the store check
- Metadata: site, repo and category for the catalog

## 5.2.0 — 2026-12-12

- The named tags show as badges on the first line of the description

## 5.1.0 — 2026-12-07

- we-core v2.1.0: reads WECP api 9 as well as api 8
- The software descriptor is `we.metadata.json` (was `metadata.json`)
- The removed platform is gone everywhere
- CI: the pipeline checks and packs with its own commands

## 5.0.0 — 2026-11-27

- we-core v2.0.0: the cartridge kind is `package` (WECP api 6)

## 4.5.1 — 2026-11-25

- we-core v1.7.1, and the release carries its source docs

## 4.5.0 — 2026-11-25

- we-core v1.7.0: a software that keeps out of the stores is not offered
- C64 and Plus/4: no `.prg` filter, so disk releases (`.d64`) install too

## 4.4.0 — 2026-11-22

First release from the WarpEngine catalog, as we-batocera.

- Updates itself from the catalog
- Its own EmulationStation menu entry and carousel logo, kept as a system EmulationStation does not drop; the theme logos come back after a reboot
- Native games install as Ports, not ROMs, with the asset that matches the machine
- The Commodore Plus/4 as Batocera's `cplus4` system
- The site-agnostic half moved into the shared we-core
- Purge and an uninstaller
- MIT licence

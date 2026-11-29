# Roadmap: from CTRL 27 add-on to a skin of its own

Today this project is an add-on: it needs the CTRL 27 skin installed underneath it. The long-term aim is a complete
Football Manager 27 skin of its own, built on FM's default interface, that no longer depends on CTRL 27 for anything.

This page tracks how it gets there. Nothing here changes the current release; each phase ends with something usable.

## Where the dependency on CTRL 27 is today

Measured on 29 November 2026:

| What | Size of the dependency |
|---|---|
| CTRL 27's stylesheets (theme, controls, 20+ screen sheets) | 28 files, about 330 KB. The add-on's own sheet is about 22 KB. |
| CTRL 27's layout-file edits (it adds `ctrl-…` class names to FM's screens) | 270 class names across 34 screen templates |
| Of those, used by this add-on's stylesheet | 13 classes, mostly the player profile (`ctrl-profile-…`) |
| CTRL 27 colour variables used by the add-on | `--ctrl-primary`, `--ctrl-glass-base`, `--ctrl-glass-border` |
| The add-on's own classes that borrowed the `ctrl-` prefix | 7 (footedness numbers, traits, staff search ranges and similar) |

The layout patch already works by name on FM's files, so it doesn't depend on CTRL 27's edits except where it targets a
`ctrl-` class (the footedness numbers and the empty Traits panel).

## Phase 1: identity

- [ ] Choose the skin's name.
- [ ] Rename the repository and the installer to match (GitHub keeps redirects from the old name).
- [ ] Choose a class prefix (replacing `ctrl-` for the add-on's own classes) and a variable prefix for the theme.
- [ ] Define the palette as the skin's own variables: surfaces, borders, text, accent, positive/negative, and the
      attribute scale. Everything else refers to these.

## Phase 2: a skeleton that runs on its own

- [ ] A `skin/` folder in this repo with `skin.json`, `main.uss` and `theme.uss`, which FM loads as a skin by itself
      (no CTRL 27, no FM27 Skins Manager).
- [ ] Move the add-on's stylesheet into it, with its own class and variable prefixes.
- [ ] Get FM's untouched layout files (Steam: Verify integrity of game files) and run the layout patch against them, so
      the patch is tested on FM's own files rather than CTRL 27's.
- [ ] The installer installs the skin folder as well as patching the layout files.

At the end of this phase the skin works on its own, but most screens look like FM's default.

## Phase 3: screen by screen

Rebuild each area in the skin's own style, writing new rules rather than copying CTRL 27's. Suggested order (most-used
first):

- [ ] Header and navigation (tabs, bookmarks, search)
- [ ] Tiles, cards, tables and buttons (shared by every screen)
- [ ] Player profile, including the hooks CTRL 27 added (`ctrl-profile-…`), recreated by the layout patch under the
      skin's own prefix
- [ ] Squad, tactics and training
- [ ] Conversations, meetings and press conferences
- [ ] Match day: scoreboard, match screen, team talks
- [ ] Recruitment, scouting and squad planner
- [ ] Club, finances, staff, inbox and calendar
- [ ] Menus, loading and new game screens

For each area: list what FM shows by default, decide the look, write the rules, check it at 21:9 and 16:9.

## Phase 4: release as a skin

- [ ] Remove the CTRL 27 requirement from the README and installer once no screen relies on it.
- [ ] Screenshots of every main screen for the README.
- [ ] Version 2.0.0: the first stand-alone release.

## Ground rules

- No files copied from CTRL 27. Where its approach is worth keeping, rewrite the rules from scratch in the skin's own
  structure. Until it is fully replaced, CTRL 27 stays credited.
- No FM game files in the repository; the layout patch is always applied on the user's own copy.
- Every change keeps working on a 21:9 screen first and a 16:9 screen second.

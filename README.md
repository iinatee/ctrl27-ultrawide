# ctrl27-ultrawide

An add-on for the **CTRL 27** skin for **Football Manager 27**. It fills the empty space FM leaves on wide (21:9) screens, and fixes a run of smaller interface problems that show at any size.

It isn't a skin on its own: install CTRL 27 first, then add this on top.

## What it changes

Some highlights (the full list is in [docs/CHANGES.md](docs/CHANGES.md)):

- **Player profile** laid out for a wide screen: attribute values next to their names, Tactical Effectiveness, Traits and Bans together in the right-hand column, evenly spaced cards.
- **Attributes as numbers everywhere**, staff included: staff profiles, hover cards and tables show 1–20 instead of words ("Good", "Very Good").
- **One attribute colour scale** for players and staff, built on the skin's colours: slate and blues for low values, white in the middle, gold to the skin's yellow at the top. No outlines on 20s.
- **Footedness** shows each foot's value (1–20) beside its bar.
- **Staff search** shows each rating word's number range under the attribute filter.
- **Header bookmarks**: all of them, as text tabs after the section tabs.
- **Tables** with better columns: Squad Planner, scout reports, Training → Individual, Loans, save/load lists, and the in-match Selection Info views.
- **Tiles** spread across the full width of wide screens instead of stopping three-quarters of the way across.
- **Training → Individual**: Praise Training and Criticise Training buttons on the player's page.
- Many smaller fixes: labels that were cut off, conversation replies with visible outlines, the Traits panel shown when a player has none, clearer tile borders.

## Requirements

- Football Manager 27 (PC)
- The CTRL 27 skin, installed with FM27 Skins Manager
- For part 2: Python 3.10 or newer

## Install

There are two parts. Part 1 is a stylesheet and is all most of the visual changes need. Part 2 patches some of FM's own layout files for the changes a stylesheet can't make (table columns, tile layouts, numbers instead of words, new buttons).

### Part 1: the stylesheet

1. Copy `styles/widescreen.uss` into the skin's `styles` folder:
   `Documents\Sports Interactive\Football Manager 27\skins\ctrl-27\styles\`
2. Open `skins\ctrl-27\main.uss` and add this line just above the `TESTING.uss` import at the end:
   ```css
   @import url("styles/widescreen.uss");
   ```
3. Restart FM.

### Part 2: FM's layout files

FM must be closed for this part.

1. Install the script's one dependency:
   ```
   pip install -r requirements.txt
   ```
2. Open FM's layout folder:
   `C:\Program Files (x86)\Steam\steamapps\common\Football Manager 27\fm_Data\StreamingAssets\aa\StandaloneWindows64\`
3. Copy these four files into a new folder, for example `C:\fm27-bundles\original`. Keep this folder: it's your backup.
   - `ui-tableviews_assets_all.bundle`
   - `ui-tileslayouts_assets_all.bundle`
   - `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle`
   - `ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle`
4. Run the script, giving it that folder and a folder for the results:
   ```
   python patch_bundles.py C:\fm27-bundles\original C:\fm27-bundles\patched
   ```
   It prints a line for each change. A line starting `SKIP` means something it looks for wasn't found; the rest still apply.
5. Copy the four files from `patched` into FM's layout folder, replacing the ones there.
6. Start FM.

Copy the files as CTRL 27 left them: install or re-apply CTRL 27 in FM27 Skins Manager before step 3, because it changes some of these files too.

### Recommended game setting

In a match, open the settings cog → **Interface** and set **Match Information Display** to **Small**. On Large, FM shows far fewer panels on the match screen and the half-time report runs off a wide screen.

## Undo

- **Stylesheet:** delete the `@import` line from `main.uss` (or one block from `widescreen.uss` to undo just that change).
- **Layout files:** copy your four backups back into FM's layout folder, or use Steam's **Verify integrity of game files**, which restores FM's originals (then re-apply CTRL 27).

## After a game update

A Steam update replaces FM's layout files, so part 2 is undone. Re-apply CTRL 27 if needed, then repeat part 2 with fresh copies. The script finds everything by name, so it usually survives updates; anything it can't find is reported as `SKIP`. Part 1 survives updates.

## Credits

Built on top of the **CTRL 27** skin by its author; all credit for the skin itself goes to them. This repository contains only the add-on's own files, not the skin or any of the game's files.

Unofficial and not affiliated with Sports Interactive or SEGA. Football Manager is a trademark of Sports Interactive. Patching the game's files is at your own risk; keep your backups.

## Licence

MIT. See [LICENSE](LICENSE).

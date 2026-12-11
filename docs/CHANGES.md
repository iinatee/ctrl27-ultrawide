# What ctrl27-ultrawide changes

## Stylesheet (`styles/widescreen.uss`)

| Block | Screen | Change |
|---|---|---|
| Squad Planner | Recruitment → Squad Planner → Position view | Pitch column 580px (was 400), pitch up to 500px tall (was 344) |
| Player profile, Overview | Player → Overview (large interface layout) | Attributes panel 880px so values sit near names; wider middle column; right column holds Tactical Effectiveness, Traits and Bans |
| Player profile attributes | Player → Overview | Key / Preferable legend hidden so Technical and Set Pieces fit without scrolling |
| Training → Individual | Training → Individual | Attribute blocks capped at 360px; player list 44% wide; styling for the Praise / Criticise buttons |
| Header bookmarks | Every screen | All bookmarks shown as text tabs after the section tabs, with a divider; icons and "+N" hidden; text size, colour, spacing and hover match the section tabs exactly, lifted 5px onto the tabs' line (FM centres them in the bar, the tabs hang from its top); menu button pinned right. Needs **Show bookmark labels** on. |
| Average rating pills and form bars | Everywhere | The darker the green, the better: 7–8 a lighter green, 8–9 darker, 9–10 darkest (the skin had 8–9 lighter and yellower than 7–8) |
| Messages | Portal → Overview / Messages | Open message: yellow bar and lighter background; hover: softer highlight |
| Table checkboxes | Staff and other tables | Visible grey outline (the skin's zero-width thin borders hid them) |
| Responsibilities | Club → Responsibilities → Delegation | Name and description on one line, less padding |
| Tile contrast | Everywhere | Grey tile, card and panel borders at 45%, slightly stronger tile fill, clearer row dividers |
| Facilities tiles | Club overview, press conferences | Rating labels ("State of the art training facilities") no longer cut off at 160px |
| Conversations | Team meetings, press conferences | Reply panel 640px wide (was 475); player and journalist tiles wider so mood labels read in full |
| Hover card layout | Player hover card (CTRL 27's own) | The attribute table comes first, under the player's name; the side panel moves to the right under the report box, lined up with its divider and 69px wider (less ellipsis on role names), and reads Positional Ability, Info, then Contract. The card is 69px wider to match, so the attributes and Form keep CTRL's width. The attribute table holds its full height from the start, so the card no longer grows a moment after it opens |
| Tooltips | Everywhere | Tooltips go straight to their place instead of sliding there with FM's 0.25s bounce |
| Portal training week | Portal → Overview | The seven training days fill the Training tile (164px each) instead of stopping two-thirds of the way across |
| Hover card Form | Player hover card | Each match card shows the match date above the result (styling; the date itself comes from the layout patch). A match with no fixture details (rating only) lines up with the other cards |
| Fixture card | Portal → Fixture Schedule | Club names on the match card no longer cut short (long names ended in "...") |
| Finances overview | Club → Finances → Overview | The four graphs are slightly shorter so the Income and Expenditure breakdowns show every row |
| Tactics feedback | Club → Club Vision → Performance Feedback → Tactics | Formation, Build-up Play, Entertainment, Attacking and Defending sit side by side as five columns instead of one long list |
| Contract clauses | Player → Contract | An inactive clause's note ("This release clause remains inactive unless…") sits on one smaller line under the value instead of running over the row below |
| Loan status | Player → Transfer → Transfer Status | "Unavailable" shown in full instead of "Unavaila…" |
| Personal dynamics | Player → Personal → Overview | Hierarchy and Social Group explanations show in full instead of stopping at one line |
| Post-match interview | Match day → post-match tunnel interview and press conferences | Reply panel 640px, matching the pre-match interview |
| Footedness bars | Player → Overview, physical details | Meter 96px (was 65) and the six steps share it, so a very strong foot fills the bar instead of losing its last step |
| Traits, no traits | Player → Overview | Styling for the "No player traits" line (the line itself comes from the layout patch) |
| Attribute colours | Player and staff attributes everywhere | Both use the same eight rating bands and one scale built on the skin's two colours: slate 1–3, dark violet 4–6, blue 7–9, sky blue 10–11, aqua 12–14, light gold 15–17, deep gold 18–19, bright yellow 20 (no white or grey, so no value reads as empty). Plain coloured numbers with no chip behind them and no outline on 20s. Edit the `.coaching-rating-…` lines in `widescreen.uss` to change them |
| Status flags in the player header | Player → header (Inj, Ask, BPR...) | Every flag shown side by side as a full chip, instead of the first one plus thin slivers that only opened on hover; each still has its tooltip |
| Footedness numbers | Player → Overview, physical details | Each foot shows its bar and its value (1–20) in the attribute colours. FM's word ("Reasonable") is hidden: with all three the row was too wide and the word ran over the "Left Foot" label |
| Profile spacing | Player → Overview (large layout) | The right-hand column (Tactical Effectiveness, Traits, Bans) sits 12px from the cards beside it instead of touching them; with no traits, the Traits panel is a card like the others |
| Staff search ranges | Staff search → attribute filter | Styling for the ranges line (the line itself comes from the layout patch) |
| Conversation replies | Speak-to replies, meetings, press conferences, interviews | Every option you can pick is a visible button (light surface, clear outline, a gap between options), brighter on hover; the suggested reply is outlined in the skin's accent colour |
| Competitions Hub | Portal → News home | The two competitions share the column equally; the first league's table was squeezed to a single row |
| Position pickers | Player search filters, Squad Planner | Picked positions on the pitch stand out from the rest; Squad Planner position issues are drawn as a full outline exactly around the position |
| Performance Data | Player → Overview tile | Chart labels on one line, never cut short; the written summary takes a little under half the width so the chart has room |
| Data Hub | Tactics → Data Hub (and the same visuals elsewhere) | Radar labels sit beside their values again (FM's cap on a label's width, which an earlier version of this add-on removed everywhere); the square radars show their short stat names whole. Key Findings' General Performance and Team Attacking radars are larger, with longer labels, and their text is FM's extended summary, which adds what stands out stat by stat. Scatter tiles name the stat on each axis (vertical above the chart, horizontal below), with the competition as a caption; hovering a dot shows the player or team with both stats and their values. Team and Player Analytics never put more tiles on a row than fit (FM's count left out the gap between tiles, so on a wide screen the last tile of each row hung off the edge) |
| Headings | Everywhere (menus, tabs, tile titles, the Continue screen's date) | Drawn in FM's own heading font (FM Universe) instead of CTRL 27's. Near-identical size and weight, slightly different letter shapes. CTRL's font is a file in the skin folder, which FM can't prepare for Unity's background text work, so every heading in it was laid out on the main thread with a logged warning: hitches on each screen change, Continue most of all. Uninstall puts CTRL's font back |
| Continue | Processing screen | A passed day closes up in 0.3s and eases into place (was 0.45s, eased in and out); today's highlight arrives at the same pace |
| Squad Planner, under the table | Recruitment → Squad Planner → Position view | The first XI check and the position issues column under the table: a divider above, 392px tall (all eleven rows), so the position table above shows exactly three players and scrolls for more; the position table's legend and Create a Focus / Suggest buttons are pinned to the bottom of its area, so they stay in one place however many players a position has, the issues 280px wide |
| Squad Planner, Full Squad View | Recruitment → Squad Planner → Full Squad View | Position cards 330px wide (FM's are 200px), so players' full names show |
| Thematic font text | Everywhere | Text in the skin's thematic font (headings, tab labels, names on the hover card and profiles) is drawn with Unity's standard text generator. Inside buttons and tooltips FM uses the advanced generator, which can't use the skin's plain .ttf font: it logged "FontAsset is invalid" with a stack trace several thousand times a session and then drew the text the standard way anyway |

## Layout patch (`patch_bundles.py`)

### `ui-tableviews_assets_all.bundle` (column layouts)

| Table | Columns now |
|---|---|
| Squad Planner, Planning view (`RecruitmentSquadPlannerTable`) | Status, Player, Age, Position / Role (180px), Ability, Potential, Contract Expiry (100px), Wage (95px), Transfer Value (170px, so "£133M - £167M" fits), Effectiveness (85px), Remove. The narrow columns leave the player's name room in the half-width Position view |
| Scout reports, Scout – Transfer view (`SearchResultsTableScoutTransfer`, also used in Player Search) | Inf, Player, Age, Best Position, Club, Contract Expiry, Scouting Cost, Transfer Value, Min / Max Wage, Ability, Potential, Tactical Effectiveness, Recommendation, Days Old |
| Training → Individual, Detailed list (`IndividualTrainingDetailedViewTable`) | Player, Age, Position, Workload, Training Happiness, Condition, Match Sharpness, Training Rating |
| Squad → Loans, Compact view (`PlayerLoansCompactTable`) | Inf, Player, Position, Age, Club, Division, Progress, Loan Expires, Loan Happiness, Apps, Goals, Assists, Form, Average Rating, Loan Report button |
| Save and Load game lists (`SaveGameLocalCardTableViewSettings` and four others) | "Last saved" column 170px so the date and time fit on one line |
| In-match Tactics, Selection Info views (`TacticTeamSelectionTableView…SelectionInfoInMatch`, three views; the two Collapsed views were removed in FM's December update) | Body Language 140px and Performance 165px ("Motivated", "Nothing to note" in full at Larger text); Performance column added where it was missing |

**Built-in views rebuilt for 21:9.** Each keeps the columns that belong to its screen and its title, sized so nothing is cut short; the player's name (and position) take the spare width, and every column is always shown (FM dropped some it judged wouldn't fit, even with room to spare). Your own custom views are stored in your save and are unchanged.

| View | Columns now |
|---|---|
| Tactics → Selection Info (Combined, In/Out of Possession) | Position, roles, Tactic/Role Ability, PI, Player, Positions, Inf, Effectiveness, Condition, Sharpness, Fatigue, Morale, Overall Risk, Form, Av Rat, Apps (starts and sub appearances), Goals, xG, Assists, xA, Match Load, Last Match Rating. Playing-time happiness, cards, PoM, minutes, win ratio, training load, time missed and games missed (FM squeezed in 28 columns, cutting most of them short) move out |
| Tactics → Selection Info (Both) | Two pitches leave the table about 1,200 wide, so it has its own set: Picked IP and OOP positions, Tactic Ability, Player, Inf, Effectiveness, Condition, Sharpness, Fatigue, Morale, Overall Risk, Form, Av Rat, Apps (starts and sub appearances), Match Load, Last Match Rating. Goals, xG, assists, xA, natural positions and PI stay on the single-pitch views (the shared set cut names to an initial here) |
| Tactics → Fitness | Position, roles, Player, Positions, Inf, Condition, Sharpness, Fatigue, Overall Risk, Match Load, Training Load, Injury Susceptibility, Time Missed, Games Missed in a Row, Recurring Injury |
| Squad → General Info (the one to leave selected) | Picked, Inf, Player, Position, Best Role, Age, Ability, Potential, Condition, Sharpness, Morale, Av Rat, Apps, Goals, xG, Assists, xA, Playing Time, Overall Happiness, Wage, Expires, Transfer Value: who they are, whether they're ready, how they're playing, whether they're settled and what they cost, on one screen |
| Squad → Selection Info | Position, Condition, Sharpness, Morale, Overall Risk, Form, Last 5 Games, Av Rat, Apps, Goals, Assists, PoM, Minutes, Playing Time Happiness, Effectiveness, Yellow Cards |
| Squad → Contract | Age, Position, Playing Time, Contract Status, Wage, Expires, Transfer Value, Minimum Fee Release Clause, Yearly Wage Rise, offered contract's wage and expiry |
| Squad → Development | Age, Position, Personality, Progress, Ability, Potential, Training Rating, Additional Focus, Recent Changes, Training Load, Best Role |
| Squad → Playing Time | Age, Position, Playing Time (agreed, actual, future), Playing Time Happiness, Apps, Starts, Mins/Gm, Promises, Form, Av Rat |
| Squad → Dynamics | Age, Nation, Personality, Morale, Hierarchy, Social Group, Overall Happiness, Promises, Media Handling, Playing Time Happiness |
| Squad → Transfer | Age, Position, Transfer Status, Loan Status, Asking Price, Transfer Value, Wage, Expires, Transfer Options, Agent |
| Player Search / Database → Overview, General Info, Contract, Transfer, Selection Info, Scout – Position | Full club and nation names (not icons), age in every view, and the columns each title promises: Overview (the one to leave selected) has position and role, club, nation, age, ability, potential, personality, effectiveness, this season's rating, apps, goals and assists, value, wage, expiry, recommendation and knowledge; General Info adds Ability, Potential, Personality, Preferred Foot, Wage and Expires; Contract adds the release clause; Transfer adds position, wage, expiry and transfer status; Scout – Position shows both best roles and strengths/weaknesses |

### `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle` (screen layouts)

| Layout | Change |
|---|---|
| `IndividualTrainingPlayerHeaderContent` | Praise Training and Criticise Training buttons (FM actions 1800548932 and 544892514) added beside the positions block in Training → Individual |
| `SecondaryNavigationBar` | The bookmarks bar lists every bookmark rather than FM's limited number |
| `RecruitmentSquadPlannerTableBlock` (Squad Planner) | Columns can be resized and moved by dragging their headers, and spread to fill the table, as on the Squad screen. The view dropdown comes back on the view you last chose (it reset to Planning on every visit): it now gets its choices and the table its set-up the way the Squad screen's do. Under the table, in Position view: a check on the current first XI (the active tactic's picked players, as FM's Match Squad tile lists them) in a table: player, the assistant's star rating in his selected In and Out of Possession roles, role suitability, effectiveness in the tactic, form, last five ratings, average rating, appearances, goals, xG, assists, xA and player of the match awards, so weak roles and poor form stand out (any column sorts by its header); and the squad's position issues (the list from FM's Squad Planner portal tile) in a column beside it |
| `SpiderChartColourGradedLabel_14px_Short`, `PlayerPerformanceDataTile_8x4/4x4` (Performance Data chart) | The label template's 55px cap moves to widescreen.uss, where the profile tile's chart is exempt, so it shows each stat's abbreviation in full ("Pr Passes/90", not "Pr Pa..."); hovering a label still shows the full name. The profile tile's chart is a little larger |
| `SpiderGraph-large`, `SpiderGraph-hero`, `ScatterGraphTile_4x4`, `ScatterChartPlayerTeamSimpleGeometryTooltip` (Data Hub) | Radars tagged for their label widths (80px square, 130px Key Findings); Key Findings radars drawn at 27% radius with the extended summary text. Scatter tiles: the axes' stat names added around the chart (graph.YaxisData / XaxisData), the competition line made a caption, the chart 110px tall. Dot tooltips: the full-size chart's two stat-and-value columns added under the name |
| `TeamAnalyticsBlock_20x8`, `PlayerAnalyticsBlock_20x8` (Data Hub) | The tile grid's size per tile is 332 (tile and gap) instead of 312, so its column count fits the page; StretchElements on. Team's scroll view loses its 450 mouse-wheel step (Player's uses the default) |
| `PlayerReportPreviewTooltipContent` (CTRL 27's player hover card) | Positional Ability lists the player's In Possession roles (it listed Out of Possession roles), and the attribute table highlights the key and preferable attributes for the player's best In Possession role, using a hidden copy of the profile's role table that picks that role; the table clears its pick whenever the player changes, so in the Squad Planner a card no longer keeps the previous player's role (or none). Preferred Foot becomes two rows, Left Foot then Right Foot, each with that foot's strength word and bars, in the same place for every player. The card's two team-context remappers no longer map `competition` to `comp`, which the card doesn't have (FM logged a Critical error with a stack trace twice every time the card opened) |
| `PlayerAttributesLargeBlock` | Player → Overview: each foot's number added after its footedness bar, coloured like an attribute. A player with no traits gets the Traits panel with its title and "No player traits" (FM's own text) instead of an empty space. The skin left that state blank |

### `ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle` (shared layouts)

| Layout | Change |
|---|---|
| `PlayerFormBarChartItem` (CTRL 27's Form match card) | The match date, in FM's short date format, above each result in the hover card's Form section |
| `PersonSearchAttributeFiltersMainBlock` | Staff search attribute filter: a line under the min / max dropdowns giving each word's number range (Unsuited 1–3, Reasonable 4–6, Competent 7–9, Average 10–11, Good 12–14, Very Good 15–17, Outstanding 18–19, Elite 20). Staff search only; player search is unchanged |
| `RecruitmentSquadPlannerFullSquadBlock`, `RecruitmentSquadPlannerPlayerIndicatorRow` (Squad Planner position cards) | The Full Squad View's pitch is tagged so the stylesheet can widen its cards; on every card the player's name takes the row's free width instead of a fixed 100px (its inline style), so a wider card shows more of the name. `PlayerIndicatorBase` (the card): its 1/2/3 numbers column and its player list both grew to split the card, so the players sat centred in the right-hand part with a gap after the numbers; the numbers keep their own width and the list fills the rest |
| `AttributeBadge`, `AttributeBadgeNonPlayer` | Player attribute numbers, and staff attributes shown as numbers, take their colour from the same rating bands as staff attribute words (the skin colours them), instead of FM's attribute colour scheme. FM's Preferences → attribute colours no longer change these numbers. Since FM's December update, staff attributes as numbers is FM's own preference (Preferences → Display non-player attributes as numbers); the patch no longer changes staff attributes itself |

### `ui-tileslayouts_assets_all.bundle` (tile layouts)

| Layout | Change |
|---|---|
| `PlayerReportTooltipGridComposition` (FM's tile hover card) | Coach Report and Positional Ability take half the bottom row each; Happiness panel removed. CTRL 27's December version draws its own hover card, so this shows only where FM's tile version is still used |
| 63 standard and large layouts, e.g. `ClubComposition-Large`, `RecruitmentComposition-Large`, `OverviewTabGridComposition-Large` (Staff), `SquadAtmosphereCardComposition-Large` (Dynamics), `MedicalCentreCurrentInjuriesReportGridComposition-Large` | Rows of fixed-size tiles next to a full-width block may grow sideways (max width 100), so they fill the row instead of stopping about three-quarters of the way across |
| 27 layouts whose bottom row stopped part-way across, e.g. `ClubVisionCardGridComposition-Large` (Club Vision), `StaffSearchReportBottomBarGridComposition` (Staff search), `TeamSquadReportComposition-Large-FMC`, `AgentReportOverviewComposition-Large`, `RecruitmentContractsCardGridComposition-Large` | The bottom-row tiles are spread over the whole row in proportion to their widths, and may grow from there |
| `PlayerReportOverviewComposition-Large` (Player → Overview, large layout) | FM's Performance Data tile (percentile radar against players in the same position, with its written summary) added under the attributes, 8 columns wide. Season Stats moves beside it (8×2), with Happiness, Fitness, Form and Training as four 2×2 tiles underneath; Career Stats grows to 4×4. The page is two rows taller. A layout you have customised and saved in-game takes precedence |
| `TeamNewsPanelGridComposition-Large` (match day → Team News) | Opposition changes / team sheet / staff advice at 5 / 10 / 5 columns instead of 4 / 8 / 4, so players' full positions show |
| `TeamTalkCardGridComposition` (match day → Team Talk) | Player table 12 columns wide instead of 8, so Body Language and Form are no longer cut off |

## Load-time checksums (installer)

| File | Change |
|---|---|
| `fm_Data\StreamingAssets\aa\catalog.bin` (backed up first) | The CRC stored for each bundle a skin has changed (CTRL 27 changes 14, this add-on 4; found as the bundles newer than the catalog) is set to 0, which tells Unity not to check it. With the stale CRCs, every start read each changed bundle in full to check it (the two background bundles are 122 MB and 174 MB), logged "CRC Mismatch ... Will not load AssetBundle", then loaded it anyway. Every other bundle keeps its check. Uninstall puts the original catalog back; a game update replaces it, so run the installer again afterwards |

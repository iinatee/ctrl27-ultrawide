"""Patch FM27's interface layout files for the ctrl27-ultrawide add-on.

Usage:  python patch_bundles.py <folder with the original bundles> <output folder>
Needs:  Python 3.10+ and UnityPy 1.25.4  (pip install -r requirements.txt)
Reads these files from the first folder, as the game and the CTRL 27 skin left them:
        ui-tableviews_assets_all.bundle
        ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle
        ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle
        ui-tileslayouts_assets_all.bundle
Writes the patched versions to the output folder. Copy them into
  <FM27>\\fm_Data\\StreamingAssets\\aa\\StandaloneWindows64\\  (keep the originals as backups).
Every edit finds its target by name, not by position, so it should survive small game updates;
if something it looks for has gone, it says so (a SKIP line) and skips that edit."""
import UnityPy, copy, os, sys

# UnityPy 1.25.4 reads these files but fails writing them back ("'NoneType' object has no attribute 'm_MetaFlag'")
# on references it has no type for. Skip those when writing, as it already does when reading.
from UnityPy.helpers import TypeTreeHelper as _tth
_write_value = _tth.write_value
def _write_value_safe(value, node, writer, config):
    if node is None: return
    if node.m_Type == "ReferencedObject" and isinstance(value, dict):
        for c in node.m_Children:
            if c.m_Type == "ReferencedObjectData": value.setdefault(c.m_Name, None)
    return _write_value(value, node, writer, config)
_tth.write_value = _write_value_safe

SRC = OUT = None   # set by patch()

BUNDLES = ('ui-tableviews_assets_all.bundle', 'ui-tileslayouts_assets_all.bundle',
           'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle',
           'ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle')

def load(name):
    return UnityPy.load(os.path.join(SRC, name))

def save(env, name):
    open(os.path.join(OUT, name), 'wb').write(env.file.save(packer='lz4'))
    print('wrote', name)

def objects_by_name(env):
    out = {}
    for o in env.objects:
        if o.type.name != 'MonoBehaviour': continue
        try: out[o.peek_name()] = o
        except Exception: pass
    return out

def retarget(b, path):
    """visual-function arguments: change the last argument (a BindingPath) to `path`"""
    tn = b'>SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]'
    i = b.rindex(tn) - 4
    p = path.encode()
    return b[:i] + (len(tn) + 2 + len(p)).to_bytes(4, 'little') + tn + b'\x01' + bytes([len(p)]) + p

# ---------------------------------------------------------------- table views (column layouts)
def table_views():
    name = 'ui-tableviews_assets_all.bundle'
    env = load(name); objs = objects_by_name(env)
    views = {}
    for n, o in objs.items():
        try: tt = o.read_typetree()
        except Exception: continue
        if 'm_tableView' in tt: views[n] = (o, tt)
    def col(cid, w=None, mn=None, bp=None, frm=None):
        """a column definition, copied from view `frm` (or the first view that has it), with optional sizes"""
        pool = [frm] if frm else list(views)
        for v in pool:
            for c in views[v][1]['m_tableView']['m_tableConfig']:
                if c['m_columnID'] == cid:
                    c = copy.deepcopy(c); m = c['m_columnMetadata']
                    if w is not None: m['m_widthOverride'] = float(w)
                    if mn is not None: m['m_minWidthOverride'] = float(mn)
                    if bp is not None: m['m_applicableBreakpoints'] = bp
                    return c
        raise KeyError(cid)
    def setview(v, cols):
        if v not in views: print('SKIP: view not found', v); return
        o, tt = views[v]; tt['m_tableView']['m_tableConfig'] = cols; o.save_typetree(tt); print('view', v, [c['m_columnID'] for c in cols])
    SP = 'RecruitmentSquadPlannerTable'
    setview(SP, [col('drag-column-icon-position', frm=SP), col('inf-squad-planner', frm=SP), col('name-playingtime', frm=SP),
        col('age', 60, 60, -1), col('scouted-best-position-and-short-role-and-widget', 200, 160, frm=SP),
        col('ip-star-range-for-squad-planner-season', frm=SP), col('potential-ability-stars', 100, 100, -1),
        col('contract-expiry-date', 110, 110, -1), col('wage', 110, 90, -1), col('transfer-value', 130, 110, frm=SP),
        col('tactical-effectiveness-gauge-for-position-and-tactic', 110, 90, frm=SP), col('remove-column', frm=SP)])
    ST = 'SearchResultsTableScoutTransfer'
    setview(ST, [col('inf-recruitment', frm=ST), col('portrait-name', frm=ST), col('age', frm=ST),
        col('scouted-best-position', 90, 80, -1), col('club-player-search', frm='SearchResultsTableContract'),
        col('club-icon-only-small', frm='SearchResultsTableContract'), col('contract-expiry-date', 110, 100, -1),
        col('scouting-costs', frm=ST), col('transfer-value', frm=ST), col('scouted-min-wage', frm=ST), col('scouted-max-wage', frm=ST),
        col('scout-opinion-current-ability', frm=ST), col('scout-opinion-potential-ability', frm=ST),
        col('tactical-effectiveness-gauge-no-sort', frm='SearchResultsTableScoutPosition'),
        col('recommendation-short-text', frm=ST), col('recommendation-grade-only', frm=ST), col('days-since-last-scouted', frm=ST)])
    TR = 'IndividualTrainingDetailedViewTable'
    setview(TR, [col('portrait-name-job', frm=TR), col('portrait-name-position', frm=TR), col('age', 50, 50, -1), col('position', frm=TR),
        col('training-workload', 90, 80, -1), col('training-happiness', 150, 120, -1), col('condition-icon', 60, 50, -1),
        col('match-sharpness', 70, 60, -1), col('training-rating', frm=TR)])
    # Squad > Loans (Compact view): the table stopped halfway across. Position, age, division and a Loan Report button are
    # added, and the rest are given room.
    LC = 'PlayerLoansCompactTable'
    if LC in views:
        pn = [c for c in views[LC][1]['m_tableView']['m_tableConfig'] if c['m_columnID'] == 'portrait-name']
        setview(LC, [col('inf-team', frm=LC)] + [copy.deepcopy(c) for c in pn] + [
            col('position', 130, 110, -1, frm='PlayerLoansFitnessTable'), col('age', 50, 50, -1, frm='PlayerLoansMoreDetailsTable'),
            col('club', 220, 180, frm=LC), col('club-division', 180, 140, -1, frm='PlayerLoansMoreDetailsTable'),
            col('ability-progress', 90, 64, frm=LC), col('loan-contract-expirydate', 110, 90, frm=LC), col('loan-happiness', 120, 100, frm=LC),
            col('loan-apps', 60, 50, frm=LC), col('loan-goals', 60, 50, frm=LC), col('loan-assists', 60, 50, frm=LC),
            col('form', 90, 50, frm=LC), col('loan-average-rating', 80, 60, frm=LC), col('loan-report', 130, 120, -1, frm='PlayerLoansMessageTable')])
    # In-match Tactics (Selection Info views): Body Language read "Motiva..." while the Player column took the spare room.
    # Body Language 140px and Performance 165px ("Nothing to note" at Larger text); views without Performance ("Playing well" etc.) get it.
    for v in ('TacticTeamSelectionTableViewOverviewSelectionInfoInMatch', 'TacticTeamSelectionTableViewOverviewSelectionInfoCollapsedInMatch',
              'TacticTeamSelectionTableViewPossessionSelectionInfoInMatch', 'TacticTeamSelectionTableViewPossessionSelectionInfoCollapsedInMatch',
              'TacticTeamSelectionTableViewBothSelectionInfoInMatch'):
        if v not in views: print('SKIP: view not found', v); continue
        o, tt = views[v]; cols = tt['m_tableView']['m_tableConfig']
        for c in cols:
            if c['m_columnID'] == 'body-language':
                c['m_columnMetadata']['m_widthOverride'] = 140.0; c['m_columnMetadata']['m_minWidthOverride'] = 130.0
            if c['m_columnID'] == 'performance':
                c['m_columnMetadata']['m_widthOverride'] = 165.0; c['m_columnMetadata']['m_minWidthOverride'] = 155.0
        if not any(c['m_columnID'] == 'performance' for c in cols):
            i = [c['m_columnID'] for c in cols].index('body-language') + 1
            cols.insert(i, col('performance', 165, 155, -1, frm='TacticTeamSelectionTableViewPossessionSelectionInfoCollapsedInMatch'))
        o.save_typetree(tt); print('view', v, 'Body Language 140px, Performance 165px')
    # Save / Load game lists: the "Last saved" column was too narrow and wrapped the date and time onto two lines.
    for v in ('SaveGameLocalCardTableViewSettings', 'LoadGameLocalCardSimplifiedTableViewSettings', 'LoadGameLocalCardLimitedTableViewSettings',
              'LoadGameBrowseCardTableViewSettings', 'SaveGameBrowseCardTableViewSettings'):
        if v not in views: print('SKIP: view not found', v); continue
        o, tt = views[v]
        for c in tt['m_tableView']['m_tableConfig']:
            if c['m_columnID'] == 'lastsaved':
                c['m_columnMetadata']['m_widthOverride'] = 170.0; c['m_columnMetadata']['m_minWidthOverride'] = 170.0
        o.save_typetree(tt); print('view', v, 'Last saved 170px')
    save(env, name)

# ---------------------------------------------------------------- screen layouts (UXML)
def ui_trees():
    name = 'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle'
    env = load(name); objs = objects_by_name(env)
    # an FMActionButton's serialized data, to copy (any one in this file)
    fmab_type = fmab_sd = None
    for o in objs.values():
        try: t = o.read_typetree()
        except Exception: continue
        if 'references' not in t: continue
        rr = {r['rid']: r for r in t['references']['RefIds']}
        for r in t['references']['RefIds']:
            d = r.get('data', {})
            if d.get('m_FullTypeName', '').endswith('FMActionButton'):
                fmab_type = d['m_FullTypeName']; fmab_sd = rr[d['m_SerializedData']['rid']]; break
        if fmab_sd: break

    class Tree:
        def __init__(self, o):
            self.o = o; self.tt = o.read_typetree(); self.R = self.tt['references']['RefIds']
            self.refs = {r['rid']: r for r in self.R}
            self.ids = {r['data'].get('m_Id') for r in self.R if 'data' in r}
            self.next = max(self.refs) + 1
        def sd(self, r):
            x = self.refs.get(r.get('data', {}).get('m_SerializedData', {}).get('rid'))
            return x if x and 'data' in x else None
        def named(self, n):
            return [rid for rid, r in self.refs.items() if self.sd(r) and self.sd(r)['data'].get('name') == n]
        def rid(self):
            self.next += 1; return self.next - 1
        def uid(self, start):
            while start in self.ids: start += 1
            self.ids.add(start); return start
        def plain_ve(self):
            return next(r for r in self.R if r.get('data', {}).get('m_FullTypeName') == 'UnityEngine.UIElements.VisualElement' and self.sd(r))
        def add_ve(self, parent, classes, name, uid_start, type_name=None, sd_template=None):
            src = self.plain_ve(); el = copy.deepcopy(src); sd = copy.deepcopy(sd_template or self.sd(src))
            erid, srid, uid = self.rid(), self.rid(), self.uid(uid_start)
            el['rid'] = erid; el['data'].update({'m_Id': uid, 'm_Parent': {'rid': parent}, 'm_Children': [], 'm_Classes': classes,
                                                 'm_SerializedData': {'rid': srid}, 'm_RuleIndex': -1})
            if type_name: el['data']['m_FullTypeName'] = type_name
            sd['rid'] = srid; sd['data']['uxmlAssetId'] = uid; sd['data']['name'] = name; sd['data']['name_UxmlAttributeFlags'] = 1
            self.R.extend([el, sd]); self.refs[erid] = el; self.refs[srid] = sd
            return erid, sd
        def clone(self, src, src_rid, parent, uid_start, classes=None):
            """copy element src_rid (and its children) from tree src into this tree under parent; returns the new rid"""
            el = copy.deepcopy(src.refs[src_rid]); sd = copy.deepcopy(src.sd(src.refs[src_rid]))
            erid, srid, uid = self.rid(), self.rid(), self.uid(uid_start)
            kids = el['data'].get('m_Children', [])
            el['rid'] = erid; el['data'].update({'m_Id': uid, 'm_Parent': {'rid': parent}, 'm_Children': [], 'm_SerializedData': {'rid': srid}, 'm_RuleIndex': -1})
            if classes is not None: el['data']['m_Classes'] = classes
            sd['rid'] = srid; sd['data']['uxmlAssetId'] = uid
            self.R.extend([el, sd]); self.refs[erid] = el; self.refs[srid] = sd
            for k in kids: el['data']['m_Children'].append({'rid': self.clone(src, k['rid'], erid, uid_start)})
            return erid
        def save(self): self.o.save_typetree(self.tt)

    # 1. Training > Individual: Praise / Criticise Training buttons after the positions block
    if 'IndividualTrainingPlayerHeaderContent' in objs:
        t = Tree(objs['IndividualTrainingPlayerHeaderContent'])
        pos = t.named('Position')
        if pos:
            row = t.refs[pos[0]]['data']['m_Parent']['rid']
            cont, _ = t.add_ve(row, ['ctrl-training-feedback-actions'], 'CtrlTrainingFeedback', 1710003001)
            kids = t.refs[row]['data']['m_Children']; i = [k['rid'] for k in kids].index(pos[0]); kids.insert(i + 1, {'rid': cont})
            for name_, action in (('CtrlPraiseTrainingButton', 1800548932), ('CtrlCriticiseTrainingButton', 544892514)):
                b, sd = t.add_ve(cont, ['ctrl-training-feedback-action'], name_, 1710003002, fmab_type, fmab_sd)
                sd['data'].update({'ActionId': action, 'RecordsBinding': {'m_path': 'person'}, 'ActionIdBinding': {'m_path': ''},
                    'ActionsListWidget': {'m_AssetGUID': '', 'm_SubObjectName': '', 'm_SubObjectType': ''}, 'GrowToWidth': 1,
                    'ActionsListWidget_UxmlAttributeFlags': 0, 'ActionIdBinding_UxmlAttributeFlags': 0, 'ActionId_UxmlAttributeFlags': 1,
                    'GrowToWidth_UxmlAttributeFlags': 1, 'RecordsBinding_UxmlAttributeFlags': 1})
                t.refs[cont]['data']['m_Children'].append({'rid': b})
            t.save(); print('training buttons added')
        else: print('SKIP: #Position not found in training header')
    # 2. (Removed) The tactics-pitch profile preview stays on FM's own name bar, where hovering the player's silhouette brings it up.
    #    Moving it to the whole card stopped it appearing at all.
    # 3. Header bookmarks: show every bookmark, not just the first few
    if 'SecondaryNavigationBar' in objs:
        o = objs['SecondaryNavigationBar']; tt = o.read_typetree()
        for r in tt['references']['RefIds']:
            d = r.get('data', {})
            if d.get('name') == 'BookmarksList':
                d['Binding']['m_kind'] = 1
                d['Binding']['m_direct']['Path']['m_path'] = 'gameworldsubtabsandbookmarks.CurrentSelectedBookmarksList'
                print('bookmarks list: all bookmarks')
        o.save_typetree(tt)
    # 4. Staff attributes as numbers (1-20) instead of words ("Good", "Very Good") on profiles, cards and tables.
    #    Profile rows bind the attribute's value instead of its description; table cells borrow the number cell's text.
    for vta in ('NonPlayerAttributeCell', 'NonPlayerAttributeWithIconCell'):
        if vta not in objs: print('SKIP: no', vta); continue
        o = objs[vta]; tt = o.read_typetree(); n = 0
        for r in tt['references']['RefIds']:
            d = r.get('data', {})
            if d.get('name') == 'attribute-value' and 'TextBinding' in d and d['TextBinding']['m_direct']['Path']['m_path'] == 'attributebind.DisplayString':
                d['TextBinding']['m_direct']['Path']['m_path'] = 'attributebind.PropertyValue'; n += 1
        o.save_typetree(tt); print('staff attributes as numbers in', vta, n)
    if 'NonPlayerAttributeTableCell' in objs and 'NonPlayerAttributeNumberTableCell' in objs:
        num = next(r['data']['TextBinding'] for r in objs['NonPlayerAttributeNumberTableCell'].read_typetree()['references']['RefIds']
                   if r.get('data', {}).get('name') == 'text' and 'TextBinding' in r['data'])
        o = objs['NonPlayerAttributeTableCell']; tt = o.read_typetree()
        for r in tt['references']['RefIds']:
            d = r.get('data', {})
            if d.get('name') == 'text' and 'TextBinding' in d: d['TextBinding'] = copy.deepcopy(num); print('staff attribute table cells as numbers')
        o.save_typetree(tt)
    # 5. Player profile traits: with no traits, the panel keeps its "Traits" title and says "No player traits"
    #    (the skin leaves that state empty). Title copied from the panel's own content state, text from FM's traits tooltip.
    if 'PlayerAttributesLargeBlock' in objs and 'PlayerTraitsTooltipBlock' in objs:
        t = Tree(objs['PlayerAttributesLargeBlock']); tip = Tree(objs['PlayerTraitsTooltipBlock'])
        none_frame = tip.named('NoTraits-Frame'); none_txt = [k['rid'] for k in tip.refs[none_frame[0]]['data']['m_Children']] if none_frame else []
        empties = [rid for rid, r in t.refs.items() if 'ctrl-profile-traits-empty' in (r.get('data', {}).get('m_Classes') or [])]
        n = 0
        for e in empties:
            if t.refs[e]['data']['m_Children']: continue
            sw = t.refs[e]['data']['m_Parent']['rid']
            content = [k['rid'] for k in t.refs[sw]['data']['m_Children'] if 'ctrl-profile-traits-content' in (t.refs[k['rid']]['data'].get('m_Classes') or [])]
            title = [k['rid'] for k in t.refs[content[0]]['data']['m_Children'] if t.sd(t.refs[k['rid']])['data'].get('name') == 'TraitsTitleFrame'] if content else []
            if not title or not none_txt: continue
            t.refs[e]['data']['m_Children'].append({'rid': t.clone(t, title[0], e, 1710005001)})
            t.refs[e]['data']['m_Children'].append({'rid': t.clone(tip, none_txt[0], e, 1710005101, ['body-sm', 'global-text-secondary', 'ctrl-profile-traits-none'])})
            n += 1
        t.save(); print('profile traits: empty state filled in', n)
    else: print('SKIP: traits templates not found')
    # 6. Player profile footedness: each foot's number (1-20) after its bar, coloured like an attribute.
    #    The colour setter and number are copied from the staff attribute cell, pointed at the foot's value.
    if 'PlayerAttributesLargeBlock' in objs and 'NonPlayerAttributeCell' in objs:
        t = Tree(objs['PlayerAttributesLargeBlock']); npc = Tree(objs['NonPlayerAttributeCell'])
        val = npc.named('attribute-value')
        setter = npc.refs[val[0]]['data']['m_Parent']['rid'] if val else None
        meters = [rid for rid, r in t.refs.items() if 'ctrl-profile-foot-meter' in (r.get('data', {}).get('m_Classes') or [])]
        n = 0
        for m in meters:
            box = t.refs[m]['data']['m_Parent']['rid']
            if any('ctrl-profile-foot-number' in (t.refs[k['rid']]['data'].get('m_Classes') or []) for k in t.refs[box]['data']['m_Children']): continue
            if not setter: break
            st = t.clone(npc, setter, box, 1710007001, ['ctrl-profile-foot-number'])
            f = t.sd(t.refs[st])['data']['BindFunction']['m_inputs']['m_variable']
            f['m_argumentBytes'] = list(retarget(bytes(f['m_argumentBytes']), 'footednessValue'))
            txt = t.refs[st]['data']['m_Children'][0]['rid']
            d = t.sd(t.refs[txt])['data']; d['TextBinding']['m_direct']['Path']['m_path'] = 'footednessValue'; d['DebugDisplay'] = '15'
            t.refs[txt]['data']['m_Classes'] = ['body-md-strong', 'ctrl-profile-foot-number-text']
            t.refs[box]['data']['m_Children'].append({'rid': st}); n += 1
        t.save(); print('profile footedness numbers added', n)
    save(env, name)

def global_trees():
    """Staff search: a line under the attribute filter giving each word's number range (staff only)."""
    name = 'ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle'
    if not os.path.exists(os.path.join(SRC, name)): print('SKIP: no', name); return
    env = load(name); objs = objects_by_name(env)
    vta = 'PersonSearchAttributeFiltersMainBlock'
    if vta not in objs: print('SKIP: no', vta); return
    o = objs[vta]; tt = o.read_typetree(); R = tt['references']['RefIds']; refs = {r['rid']: r for r in R}
    def sd(r):
        x = refs.get(r.get('data', {}).get('m_SerializedData', {}).get('rid')); return x if x and 'data' in x else None
    def named(n): return [rid for rid, r in refs.items() if sd(r) and sd(r)['data'].get('name') == n]
    cv = named('conditions-visible'); andt = named('and-text')
    staff_vis = [rid for rid, r in refs.items() if sd(r) and sd(r)['data'].get('Binding', {}).get('m_direct', {}).get('Path', {}).get('m_path') == 'isstaffsearch']
    if not cv or not andt or not staff_vis: print('SKIP: staff filter parts not found'); return
    bv = refs[cv[0]]['data']['m_Children'][0]['rid']          # BindingVariables holding the row
    ids = {r['data'].get('m_Id') for r in R if 'data' in r}; nxt = [max(refs) + 1]
    def newrid():
        nxt[0] += 1; return nxt[0] - 1
    def newuid(u):
        while u in ids: u += 1
        ids.add(u); return u
    def copy_el(src, parent, uid0, classes, sd_update):
        el = copy.deepcopy(refs[src]); s = copy.deepcopy(sd(refs[src])); erid, srid, uid = newrid(), newrid(), newuid(uid0)
        el['rid'] = erid; el['data'].update({'m_Id': uid, 'm_Parent': {'rid': parent}, 'm_Children': [], 'm_Classes': classes, 'm_SerializedData': {'rid': srid}, 'm_RuleIndex': -1})
        s['rid'] = srid; s['data']['uxmlAssetId'] = uid; s['data'].update(sd_update)
        R.extend([el, s]); refs[erid] = el; refs[srid] = s; return erid
    vis = copy_el(staff_vis[0], bv, 1710006001, [], {})
    text = ('Ranges:  Unsuited 1-3  ·  Reasonable 4-6  ·  Competent 7-9  ·  Average 10-11  ·  Good 12-14  ·  '
            'Very Good 15-17  ·  Outstanding 18-19  ·  Elite 20')
    tb = copy.deepcopy(sd(refs[andt[0]])['data']['TextBinding']); tb['m_kind'] = 0
    tb['m_visualFunction'] = {'m_target': {'m_guid': ''}, 'm_inputs': {'m_variable': {'m_argumentBytes': []}}, 'm_outputs': {'m_variable': {'m_argumentBytes': []}}}
    lab = copy_el(andt[0], vis, 1710006011, ['body-sm', 'ctrl-staff-filter-ranges'],
                  {'name': 'ctrl-staff-filter-ranges', 'text': text, 'text_UxmlAttributeFlags': 1, 'DebugDisplay': text, 'TextBinding': tb})
    refs[vis]['data']['m_Children'] = [{'rid': lab}]
    refs[bv]['data']['m_Children'].append({'rid': vis})
    o.save_typetree(tt); print('staff search: attribute ranges line added')
    # Player attribute numbers (AttributeBadge, used on profiles, tables and cards) take the same colour classes as staff
    # attributes (the coaching-rating bands), so both are coloured by the skin rather than by FM's colour scheme, and 20s
    # lose their outline. FM's three colour setters (text, background, border) all get the staff colour function instead.
    gw = UnityPy.load(os.path.join(SRC, 'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle'))
    staff_fn = None
    for go in gw.objects:
        if go.type.name != 'MonoBehaviour': continue
        try:
            if go.peek_name() != 'NonPlayerAttributeCell': continue
        except Exception: continue
        for r in go.read_typetree()['references']['RefIds']:
            bf = r.get('data', {}).get('BindFunction')
            if isinstance(bf, dict) and b'StyleColumn' in bytes(bf['m_inputs']['m_variable']['m_argumentBytes']): staff_fn = bf
        break
    if 'AttributeBadge' in objs and staff_fn:
        o = objs['AttributeBadge']; tt = o.read_typetree(); n = 0
        for r in tt['references']['RefIds']:
            bf = r.get('data', {}).get('BindFunction')
            if isinstance(bf, dict) and bytes(bf['m_inputs']['m_variable']['m_argumentBytes']).endswith(b'minValue'):
                nf = copy.deepcopy(staff_fn); v = nf['m_inputs']['m_variable']
                v['m_argumentBytes'] = list(retarget(bytes(v['m_argumentBytes']), 'minValue'))
                r['data']['BindFunction'] = nf; n += 1
        o.save_typetree(tt); print('player attribute badges use the staff colour bands', n)
    else: print('SKIP: AttributeBadge or staff colour function not found')
    save(env, name)

# ---------------------------------------------------------------- tile layouts
def tile_layouts():
    name = 'ui-tileslayouts_assets_all.bundle'
    env = load(name); objs = objects_by_name(env)
    o = objs.get('PlayerReportTooltipGridComposition')
    if not o: print('SKIP: no PlayerReportTooltipGridComposition'); return
    tt = o.read_typetree(); by = {g['m_elementID']: g for g in tt['m_gridComponents']}
    for el, x in (('CoachScoutReportBlock', 0), ('PlayerPositionalTooltip', 5)):
        g = by[el]; g['m_location'].update({'x': x, 'y': 6, 'width': 5, 'height': 2}); g['m_minSize'] = {'x': 5, 'y': 2}
        g['m_gridElementConfigs'][0]['Size'] = {'x': 5, 'y': 2}
    tt['m_gridComponents'] = [g for g in tt['m_gridComponents'] if g['m_elementID'] != 'PlayerHappiness']
    tt['m_placementBindings'] = [p for p in tt['m_placementBindings'] if p['m_elementID'] != 'PlayerHappiness']
    o.save_typetree(tt); print('player hover card: Coach Report and Positional Ability half each, Happiness removed')
    # Standard and large layouts (large is the one used at 21:9): where a screen or card has one block that already stretches to the full width and a row of
    # fixed-size tiles beside or below it, those tiles may now grow sideways too, so the row fills the screen instead of
    # stopping short (Club overview, Recruitment, player overview, Staff, Youth Setup, Medical Centre and others).
    import collections as _c
    comps = 0; tiles = 0
    for n, o in objs.items():
        if 'Composition' not in n: continue
        tt = o.read_typetree()
        if tt.get('m_gridBreakpoint') not in (2, 3) or not tt.get('m_gridComponents'): continue
        gcs = tt['m_gridComponents']
        if not any(g['m_maxSize']['x'] >= 100 for g in gcs): continue
        rows = _c.defaultdict(list)
        for g in gcs:
            if g['m_maxSize']['x'] < 100 and g['m_location']['height'] <= 3: rows[g['m_location']['y']].append(g)
        full = max(g['m_location']['x'] + g['m_location']['width'] for g in gcs)    # the layout's own width in columns
        hit = [gs for gs in rows.values() if len(gs) >= 2 and sum(g['m_location']['width'] for g in gs) >= full]
        if not hit: continue
        for gs in hit:
            for g in gs: g['m_maxSize']['x'] = 100; tiles += 1
        o.save_typetree(tt); comps += 1
    print('wide-screen tile rows may widen:', comps, 'layouts,', tiles, 'tiles')
    # Bottom rows that stop part-way across (Club Vision, Staff search, squad and scouting reports, agent and contract cards...):
    # the tiles are spread over the whole row, in proportion to their own widths, and may grow from there.
    def spread(gs, full):
        gs = sorted(gs, key=lambda g: g['m_location']['x']); tot = sum(g['m_location']['width'] for g in gs); x = 0
        for i, g in enumerate(gs):
            w = full - x if i == len(gs) - 1 else round(g['m_location']['width'] * full / tot)
            g['m_location']['x'] = x; g['m_location']['width'] = w; g['m_maxSize']['x'] = 100; x += w
    rows_done = 0
    for n, o in objs.items():
        if 'Composition' not in n: continue
        tt = o.read_typetree(); gcs = tt.get('m_gridComponents') or []
        if not gcs: continue
        bar = n in ('StaffSearchReportBottomBarGridComposition', 'UnemployedStaffSearchReportBottomBarGridComposition')
        if not bar and tt.get('m_gridBreakpoint') not in (2, 3): continue
        full = 20 if bar else max(g['m_location']['x'] + g['m_location']['width'] for g in gcs)
        ybot = max(g['m_location']['y'] for g in gcs)
        gs = sorted([g for g in gcs if g['m_location']['y'] == ybot], key=lambda g: g['m_location']['x'])
        if len(gs) < 2 or any(g['m_location']['height'] > 3 or g['m_maxSize']['x'] >= 100 for g in gs): continue
        if any(g not in gs and g['m_location']['y'] + g['m_location']['height'] > ybot for g in gcs): continue
        if gs[0]['m_location']['x'] != 0 or any(a['m_location']['x'] + a['m_location']['width'] != b['m_location']['x'] for a, b in zip(gs, gs[1:])): continue
        if full - sum(g['m_location']['width'] for g in gs) < 4: continue
        spread(gs, full); o.save_typetree(tt); rows_done += 1
    print('part-width bottom rows spread across:', rows_done)
    # Match day > Team News: the three panels (opposition changes, team sheet, staff advice) span the screen instead of
    # sitting in the middle 16 of 20 columns; the opposition panel is wide enough for players' full positions.
    o = objs.get('TeamNewsPanelGridComposition-Large')
    if o:
        tt = o.read_typetree(); lay = {'OppositionTeamChanges': (0, 5), 'DisplayMatchSquad': (5, 10), 'StaffAdvice': (15, 5)}
        for g in tt['m_gridComponents']:
            if g['m_elementID'] in lay:
                g['m_location']['x'], g['m_location']['width'] = lay[g['m_elementID']]; g['m_maxSize']['x'] = 100
        o.save_typetree(tt); print('team news panels: 5 / 10 / 5 columns')
    else: print('SKIP: no TeamNewsPanelGridComposition-Large')
    # Match day > Team Talk: the player table is 12 columns wide instead of 8, so Body Language and Form are not cut off.
    o = objs.get('TeamTalkCardGridComposition')
    if o:
        tt = o.read_typetree()
        for g in tt['m_gridComponents']:
            if g['m_elementID'] == 'TeamTalk': g['m_location']['width'] = 12; g['m_maxSize']['x'] = 100
        o.save_typetree(tt); print('team talk: 12 columns')
    else: print('SKIP: no TeamTalkCardGridComposition')
    save(env, name)

def patch(src, out):
    """read the original bundles from src, write the patched ones to out"""
    global SRC, OUT
    SRC, OUT = src, out
    os.makedirs(OUT, exist_ok=True)
    table_views(); ui_trees(); global_trees(); tile_layouts()

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    patch(sys.argv[1], sys.argv[2])

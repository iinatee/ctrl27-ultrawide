"""ctrl27-ultrawide installer.

Installs, updates or removes the add-on:
  1. copies widescreen.uss into the CTRL 27 skin and adds its @import line to main.uss; headings use FM's built-in font
  2. backs up FM's four layout files, patches them (patch_bundles.py) and copies the patched files into the game
  3. backs up the game's catalog.bin and turns off its load-time CRC check for the bundles skins have changed

Backups and a record of what was installed are kept in
  Documents\\Sports Interactive\\Football Manager 27\\skins\\ctrl27-ultrawide-backup\\
so running it again after a game update or a CTRL 27 re-apply patches the new files, and Uninstall puts the
originals back.

Options (mainly for testing):  --skin-dir <ctrl-27 folder>  --game-dir <FM27 install folder>
                               --install | --uninstall      (skip the menu)   --yes (no questions)
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

VERSION = '1.0.2'
NAME = 'ctrl27-ultrawide'
IMPORT_LINE = '@import url("styles/widescreen.uss"); /* ctrl27-ultrawide */'
LAYOUT_SUBDIR = os.path.join('fm_Data', 'StreamingAssets', 'aa', 'StandaloneWindows64')
GAME_FOLDER = 'Football Manager 27'
ARGS = sys.argv[1:]


def here(*p):
    """files bundled with the installer (PyInstaller unpacks them to _MEIPASS)"""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *p)


def opt(name):
    if name in ARGS:
        i = ARGS.index(name)
        if i + 1 < len(ARGS): return ARGS[i + 1]
    return None


def say(msg=''):
    print(msg, flush=True)


def ask(q, default='y'):
    if '--yes' in ARGS: return True
    a = input(f'{q} [{"Y/n" if default == "y" else "y/N"}] ').strip().lower()
    return (a or default) == 'y'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- finding things
def documents_folder():
    """the real Documents folder (it may have been moved, e.g. into OneDrive)"""
    if os.name == 'nt':
        try:
            import ctypes, uuid
            from ctypes import wintypes
            fid = uuid.UUID('{FDD39AD0-238F-46AF-ADB4-6C85480369C7}')   # FOLDERID_Documents
            buf = ctypes.c_wchar_p()
            guid = (ctypes.c_byte * 16).from_buffer_copy(fid.bytes_le)
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(buf)) == 0:
                path = buf.value; ctypes.windll.ole32.CoTaskMemFree(buf); return path
        except Exception:
            pass
    return os.path.join(os.path.expanduser('~'), 'Documents')


def find_skin():
    d = opt('--skin-dir')
    if d: return d
    return os.path.join(documents_folder(), 'Sports Interactive', GAME_FOLDER, 'skins', 'ctrl-27')


def steam_libraries():
    libs = []
    if os.name == 'nt':
        try:
            import winreg
            for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                              (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
                try:
                    with winreg.OpenKey(hive, key) as k:
                        for v in ('SteamPath', 'InstallPath'):
                            try: libs.append(winreg.QueryValueEx(k, v)[0])
                            except OSError: pass
                except OSError:
                    pass
        except Exception:
            pass
        libs.append(r'C:\Program Files (x86)\Steam')
    found = []
    for s in libs:
        s = os.path.normpath(s)
        if s not in found: found.append(s)
        vdf = os.path.join(s, 'steamapps', 'libraryfolders.vdf')
        try:
            for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='ignore').read()):
                p = os.path.normpath(p.replace('\\\\', '\\'))
                if p not in found: found.append(p)
        except OSError:
            pass
    return found


def find_game():
    d = opt('--game-dir')
    if d: return d
    for lib in steam_libraries():
        g = os.path.join(lib, 'steamapps', 'common', GAME_FOLDER)
        if os.path.isdir(os.path.join(g, LAYOUT_SUBDIR)): return g
    return None


def fm_running():
    if os.name != 'nt': return False
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq fm.exe', '/NH'], capture_output=True, text=True,
                             creationflags=0x08000000).stdout
        return 'fm.exe' in out.lower()
    except Exception:
        return False


def ask_folder(what, check):
    while True:
        p = input(f'Paste the full path of {what} (or press Enter to stop): ').strip().strip('"')
        if not p: return None
        if check(p): return p
        say('  That folder doesn\'t look right. Try again.')


# ---------------------------------------------------------------- state
def backup_dir(skin):
    return os.path.join(os.path.dirname(os.path.normpath(skin)), NAME + '-backup')


def load_state(bdir):
    try: return json.load(open(os.path.join(bdir, 'state.json')))
    except Exception: return {'originals': {}, 'patched': {}}


def save_state(bdir, st):
    st['version'] = VERSION; st['updated'] = time.strftime('%Y-%m-%d %H:%M')
    json.dump(st, open(os.path.join(bdir, 'state.json'), 'w'), indent=2)


# ---------------------------------------------------------------- part 1: stylesheet
def install_styles(skin):
    styles = os.path.join(skin, 'styles')
    shutil.copyfile(here('styles', 'widescreen.uss'), os.path.join(styles, 'widescreen.uss'))
    main = os.path.join(skin, 'main.uss')
    raw = open(main, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    text = raw.decode('utf-8-sig')
    if 'styles/widescreen.uss' in text:
        say('  Stylesheet updated (main.uss already imports it).'); return
    bak = main + '.before-ctrl27-ultrawide'
    if not os.path.exists(bak): shutil.copyfile(main, bak)
    lines = text.split(nl)
    at = next((i for i, l in enumerate(lines) if 'TESTING.uss' in l and '@import' in l), None)
    if at is None:
        while lines and lines[-1] == '': lines.pop()
        lines += [IMPORT_LINE, '']
    else:
        lines.insert(at, IMPORT_LINE)
    open(main, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    say('  Stylesheet installed and added to main.uss.')


# CTRL 27's heading font is a TTF in the skin folder. FM can't prepare a skin TTF for Unity's background text jobs, so every
# heading drawn in it is shaped on the main thread and logs a warning with a stack trace, which adds hitches on every screen
# change (Continue most of all). The add-on switches headings back to FM's own heading font (FM Universe), which is built in.
FONT_RE = re.compile(r'^(\s*)(--typography-family-thematic:\s*url\("fonts/CTRLThematic[^;]*;)\s*$')
FONT_MARK = '/* ctrl27-ultrawide: FM\'s heading font */ /* '


def install_font(skin):
    theme = os.path.join(skin, 'styles', 'theme.uss')
    if not os.path.exists(theme): return
    raw = open(theme, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    lines = raw.decode('utf-8-sig').split(nl); n = 0
    for i, l in enumerate(lines):
        m = FONT_RE.match(l)
        if m: lines[i] = m.group(1) + FONT_MARK + m.group(2) + ' */'; n += 1
    if n:
        bak = theme + '.before-ctrl27-ultrawide'
        if not os.path.exists(bak): shutil.copyfile(theme, bak)
        open(theme, 'w', encoding='utf-8', newline='').write(nl.join(lines)); say('  Headings use FM\'s built-in font.')


def remove_font(skin):
    theme = os.path.join(skin, 'styles', 'theme.uss')
    if not os.path.exists(theme): return
    raw = open(theme, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    lines = raw.decode('utf-8-sig').split(nl); n = 0
    for i, l in enumerate(lines):
        if FONT_MARK in l and l.rstrip().endswith('*/'):
            lines[i] = l.replace(FONT_MARK, '')[:-2].rstrip() if l.rstrip().endswith(' */') else l; n += 1
    if n: open(theme, 'w', encoding='utf-8', newline='').write(nl.join(lines)); say('  CTRL 27\'s heading font restored.')


def remove_styles(skin):
    main = os.path.join(skin, 'main.uss')
    if os.path.exists(main):
        raw = open(main, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
        lines = raw.decode('utf-8-sig').split(nl)
        keep = [l for l in lines if 'styles/widescreen.uss' not in l]
        if len(keep) != len(lines):
            open(main, 'w', encoding='utf-8', newline='').write(nl.join(keep)); say('  Import line removed from main.uss.')
    w = os.path.join(skin, 'styles', 'widescreen.uss')
    if os.path.exists(w): os.remove(w); say('  widescreen.uss removed.')


# ---------------------------------------------------------------- part 2: layout files
def install_layouts(game, bdir):
    import patch_bundles
    lay = os.path.join(game, LAYOUT_SUBDIR)
    orig = os.path.join(bdir, 'originals'); os.makedirs(orig, exist_ok=True)
    st = load_state(bdir)
    for b in patch_bundles.BUNDLES:
        cur = os.path.join(lay, b)
        if not os.path.exists(cur): raise SystemExit(f'  Not found: {cur}')
        h = sha(cur)
        if st['patched'].get(b) == h and os.path.exists(os.path.join(orig, b)):
            say(f'  {b}: already patched; patching again from the backup.')
        else:
            shutil.copyfile(cur, os.path.join(orig, b)); st['originals'][b] = h
            say(f'  {b}: backed up.')
    save_state(bdir, st)
    out = tempfile.mkdtemp(prefix='ctrl27uw-')
    try:
        say('  Patching (this takes a minute)...')
        patch_bundles.patch(orig, out)
        for b in patch_bundles.BUNDLES:
            shutil.copyfile(os.path.join(out, b), os.path.join(lay, b))
            st['patched'][b] = sha(os.path.join(lay, b))
        save_state(bdir, st)
        say('  Layout files patched.')
    finally:
        shutil.rmtree(out, ignore_errors=True)


def remove_layouts(game, bdir):
    import patch_bundles
    lay = os.path.join(game, LAYOUT_SUBDIR); orig = os.path.join(bdir, 'originals'); st = load_state(bdir)
    for b in patch_bundles.BUNDLES:
        cur = os.path.join(lay, b); src = os.path.join(orig, b)
        if os.path.exists(cur) and st['patched'].get(b) == sha(cur) and os.path.exists(src):
            shutil.copyfile(src, cur); say(f'  {b}: original restored.')
        else:
            say(f'  {b}: not patched (left as it is).')
    st['patched'] = {}; save_state(bdir, st)


# ---------------------------------------------------------------- part 3: load-time checksums
# The game's Addressables catalog (catalog.bin) holds a CRC for every asset bundle. A bundle changed by a skin (CTRL 27 changes a
# dozen, this add-on four) no longer matches it, so at every start FM reads the whole bundle to check it, logs "CRC Mismatch ...
# Will not load AssetBundle", and then loads it anyway. Some of these bundles are over 100 MB. Setting the CRC of each changed
# bundle to 0 tells Unity not to check that bundle; every other bundle keeps its check.
CATALOG = os.path.join('fm_Data', 'StreamingAssets', 'aa', 'catalog.bin')


def catalog_crc_offset(cat, bundle):
    """position of a bundle's CRC in catalog.bin (Addressables 2.x binary catalog), found from the bundle's file name"""
    import struct
    key = ('\\StandaloneWindows64\\' + bundle).encode()
    hits = [m.start() for m in re.finditer(re.escape(key), cat)]
    if len(hits) != 1: return None
    start = cat.rfind(b'{UnityEngine.AddressableAssets.Addressables.RuntimePath}', 0, hits[0])
    if start < 4 or struct.unpack('<I', cat[start - 4:start])[0] != hits[0] + len(key) - start: return None
    ptr = struct.pack('<I', start)              # a string is referenced by the position of its text; its length comes before it
    found = []
    for m in re.finditer(re.escape(ptr), cat):
        off = m.start() - 24                    # the request options: ..., hash string, CRC, ..., bundle path
        if m.start() % 2 or off < 4: continue
        hs = struct.unpack('<I', cat[off - 4:off])[0]
        if 4 <= hs < len(cat) - 32 and struct.unpack('<I', cat[hs - 4:hs])[0] == 32 and re.fullmatch(rb'[0-9a-f]{32}', cat[hs:hs + 32]):
            found.append(off)
    return found[0] if len(found) == 1 else None


def install_catalog(game, bdir):
    path = os.path.join(game, CATALOG); orig = os.path.join(bdir, 'originals', 'catalog.bin')
    if not os.path.exists(path): say('  catalog.bin not found; skipped the load-time check.'); return
    st = load_state(bdir); cur = sha(path)
    if not (st.get('catalog') == cur and os.path.exists(orig)):        # not ours: the game's own (new after a game update)
        os.makedirs(os.path.dirname(orig), exist_ok=True); shutil.copyfile(path, orig); st['catalog_date'] = os.path.getmtime(path)
    cat = bytearray(open(orig, 'rb').read())
    # the bundles changed since the game installed them: newer than the catalog that came with them
    lay = os.path.join(game, LAYOUT_SUBDIR); since = st.get('catalog_date') or os.path.getmtime(orig)
    names = [n for n in os.listdir(lay) if n.endswith('.bundle') and os.path.getmtime(os.path.join(lay, n)) > since + 60]
    done = []
    for n in names:
        off = catalog_crc_offset(bytes(cat), n)
        if off is not None: cat[off:off + 4] = b'\0\0\0\0'; done.append(n)
    open(path, 'wb').write(bytes(cat))
    st['catalog'] = sha(path); st['catalog_unchecked'] = done; save_state(bdir, st)
    say(f'  Load-time check skipped for the {len(done)} changed bundles.')


def remove_catalog(game, bdir):
    path = os.path.join(game, CATALOG); orig = os.path.join(bdir, 'originals', 'catalog.bin'); st = load_state(bdir)
    if os.path.exists(path) and st.get('catalog') == sha(path) and os.path.exists(orig):
        shutil.copyfile(orig, path); say('  catalog.bin restored.')
    st.pop('catalog', None); st.pop('catalog_unchecked', None); save_state(bdir, st)


# ---------------------------------------------------------------- main
def main():
    say(f'{NAME} installer {VERSION}')
    say('Add-on for the CTRL 27 skin for Football Manager 27.  https://github.com/iinatee/ctrl27-ultrawide')
    say()
    skin = find_skin()
    if not os.path.exists(os.path.join(skin, 'main.uss')):
        say(f'The CTRL 27 skin wasn\'t found at:\n  {skin}')
        say('Install CTRL 27 first (FM27 Skins Manager), or point to its folder.')
        skin = ask_folder('the ctrl-27 skin folder', lambda p: os.path.exists(os.path.join(p, 'main.uss')))
        if not skin: return
    game = find_game()
    if not game:
        say('Football Manager 27 wasn\'t found in your Steam libraries.')
        game = ask_folder('the Football Manager 27 game folder', lambda p: os.path.isdir(os.path.join(p, LAYOUT_SUBDIR)))
        if not game: return
    say(f'Skin: {skin}'); say(f'Game: {game}'); say()

    if '--install' in ARGS: choice = '1'
    elif '--uninstall' in ARGS: choice = '2'
    else:
        say('1  Install or update'); say('2  Uninstall'); say('3  Quit')
        choice = input('Choose 1, 2 or 3: ').strip()
    if choice not in ('1', '2'): return

    while fm_running():
        say('Football Manager is running. Close it, then press Enter.'); input()

    bdir = backup_dir(skin); os.makedirs(bdir, exist_ok=True)
    try:
        if choice == '1':
            say('Installing...')
            install_styles(skin)
            install_font(skin)
            install_layouts(game, bdir)
            install_catalog(game, bdir)
            say(); say('Done. Start Football Manager 27.')
            say('Tip: in a match, Settings cog > Interface > Match Information Display: Small.')
        else:
            say('Removing...')
            remove_styles(skin)
            remove_font(skin)
            remove_layouts(game, bdir)
            remove_catalog(game, bdir)
            say(); say('Done. The add-on has been removed.')
    except PermissionError as e:
        say(f'\nWindows refused to write a file:\n  {e.filename}\nRight-click the installer and choose "Run as administrator", then try again.')
    except SystemExit as e:
        say(str(e))
    say(f'Backups and a record of this install: {bdir}')


def selftest():
    import UnityPy, patch_bundles
    from UnityPy.helpers import TypeTreeHelper
    assert os.path.exists(here('styles', 'widescreen.uss')), 'widescreen.uss missing'
    assert len(patch_bundles.BUNDLES) == 4
    say(f'selftest ok: UnityPy {UnityPy.__version__}')


if __name__ == '__main__':
    if '--selftest' in ARGS:
        selftest(); sys.exit(0)
    try:
        main()
    except Exception as e:
        say(f'\nSomething went wrong: {e!r}')
    if '--yes' not in ARGS:
        input('\nPress Enter to close.')

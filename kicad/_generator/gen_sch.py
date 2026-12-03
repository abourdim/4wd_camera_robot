"""Generate new_robot.kicad_sch (+ project files, symbol library) from circuit.py."""
import copy, json, os, uuid
from sexp import parse, dump, find, findall, Sym
import symlib
from circuit import parts

PRJ = r'D:/work/dev/16_workshop/1000_share/01_new_design/kicad'
NAME = 'new_robot'
U = lambda: str(uuid.uuid4())

# ---------------------------------------------------------------- project symbol library
RENAME = {'esp32_cam:ESP32-CAM': 'ESP32-CAM', 'l9110s:L9110': 'L9110S', '02_SK12D07VG4:SK12D07VG4': 'SK12D07VG4',
          'claude_micro_switch:DS037-01C-30-C': 'DS037-01C-30-C'}


def make_custom():
    out = {}
    for src, nm in RENAME.items():
        s = symlib.load(src)
        for sub in findall(s, 'symbol'):
            for p in findall(sub, 'pin'):
                pname = find(p, 'name')[1]
                if nm == 'ESP32-CAM' and (pname.startswith('GND') or pname == '3V3'):
                    p[1] = Sym('power_in')
                elif nm == 'SK12D07VG4':
                    p[1] = Sym('passive')
        out[nm] = s
    # NeoPixel: from haksys led, pin types fixed
    s = symlib.load('haksys:led_tx1812db_3528')
    types = {'1': 'power_in', '2': 'output', '3': 'power_in', '4': 'input'}
    for sub in findall(s, 'symbol'):
        for p in findall(sub, 'pin'):
            p[1] = Sym(types[find(p, 'number')[1]])
    out['NeoPixel_5050'] = s
    # TCRT5000: CNY70 graphics, pin numbers of the TCRT5000 (1 C, 2 E, 3 A, 4 K)
    s = symlib.load('Sensor_Proximity:CNY70')
    ren = {'1': '3', '2': '4', '3': '1', '4': '2'}
    for sub in findall(s, 'symbol'):
        for p in findall(sub, 'pin'):
            p[1] = Sym('passive')
            find(p, 'number')[1] = ren[find(p, 'number')[1]]
    out['TCRT5000'] = s
    # PCA9546A 4-channel I2C switch (no symbol in the KiCad library)
    F = '(effects (font (size 1.27 1.27)))'
    def pin(t, x, y, a, name, num):
        return '(pin %s line (at %s %s %s) (length 2.54) (name "%s" %s) (number "%s" %s))' % (t, x, y, a, name, F, num, F)
    L = [('bidirectional', 'SDA', '15', 10.16), ('input', 'SCL', '14', 7.62), ('input', '~{RESET}', '3', 2.54),
         ('input', 'A0', '1', -2.54), ('input', 'A1', '2', -5.08), ('input', 'A2', '13', -7.62)]
    Rr = [('SD0', '4', 10.16), ('SC0', '5', 7.62), ('SD1', '6', 5.08), ('SC1', '7', 2.54),
          ('SD2', '9', -2.54), ('SC2', '10', -5.08), ('SD3', '11', -7.62), ('SC3', '12', -10.16)]
    pins = [pin(t, -10.16, y, 0, n, k) for t, n, k, y in L] + [pin('bidirectional', 10.16, y, 180, n, k) for n, k, y in Rr]
    pins += [pin('power_in', 0, 15.24, 270, 'VDD', '16'), pin('power_in', 0, -15.24, 90, 'VSS', '8')]
    txt = ('(symbol "PCA9546APW" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)'
           '(property "Reference" "U" (at -7.62 13.97 0) %s)(property "Value" "PCA9546APW" (at 7.62 -13.97 0) %s)'
           '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
           '(property "Datasheet" "https://www.nxp.com/docs/en/data-sheet/PCA9546A.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
           '(property "Description" "4-channel I2C-bus switch with reset, TSSOP-16" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
           '(symbol "PCA9546APW_0_1" (rectangle (start -7.62 12.7) (end 7.62 -12.7) (stroke (width 0.254) (type default)) (fill (type background))))'
           '(symbol "PCA9546APW_1_1" %s))') % (F, F, ' '.join(pins))
    m = parse(txt)
    m[1] = 'new_robot:PCA9546APW'
    out['PCA9546APW'] = m
    lib = [Sym('kicad_symbol_lib'), [Sym('version'), Sym('20241209')], [Sym('generator'), 'kicad_symbol_editor'],
           [Sym('generator_version'), '9.0']]
    for nm, s in out.items():
        s = copy.deepcopy(s)
        old = s[1].split(':', 1)[1]
        s[1] = nm
        for sub in findall(s, 'symbol'):
            sub[1] = nm + sub[1][len(old):]
        for pr in findall(s, 'property'):
            if pr[1] == 'Footprint':
                pr[2] = ''
        lib.append(s)
    os.makedirs(PRJ + '/kicad_parts/symbols', exist_ok=True)
    open(PRJ + '/kicad_parts/symbols/new_robot.kicad_sym', 'w', encoding='utf-8').write(dump(lib) + '\n')
    symlib.PROJ_EXTRA = PRJ + '/kicad_parts/symbols/new_robot.kicad_sym'


make_custom()
_lib_cache = {}


def libsym(libid):
    if libid in RENAME:
        libid = 'new_robot:' + RENAME[libid]
    if libid not in _lib_cache:
        if libid.startswith('new_robot:'):
            tree = parse(open(PRJ + '/kicad_parts/symbols/new_robot.kicad_sym', encoding='utf-8').read())
            nm = libid.split(':')[1]
            s = copy.deepcopy([x for x in findall(tree, 'symbol') if x[1] == nm][0])
            s[1] = libid
        else:
            s = symlib.load(libid)
        _lib_cache[libid] = s
    return libid, _lib_cache[libid]


for p in parts:
    p['lib'], sym = libsym(p['lib'])
    p['_pins'] = [x for x in symlib.pins(sym) if x['unit'] in (0, 1)]

# ---------------------------------------------------------------- nets / checks
nets = {}
for p in parts:
    nums = {x['number'] for x in p['_pins']}
    for n, net in p['pins'].items():
        assert n in nums, (p['ref'], n, sorted(nums))
        nets.setdefault(net, []).append((p['ref'], n))
single = [n for n, v in nets.items() if len(v) < 2]
print('nets:', len(nets), 'single-pin nets:', single)
refs = [p['ref'] for p in parts]
dups = {r for r in refs if refs.count(r) > 1}
assert not dups, dups

# power flags: nets with a power_in pin and no power_out pin
ptype = {}
for p in parts:
    for x in p['_pins']:
        net = p['pins'].get(x['number'])
        if net:
            ptype.setdefault(net, set()).add(x['type'])
flags = sorted(n for n, t in ptype.items() if 'power_in' in t and 'power_out' not in t)
print('PWR_FLAG on:', flags)

# ---------------------------------------------------------------- layout
SECTIONS = [
    ('Brain: ESP32-CAM, I²C pull-ups, buttons', ['esp', 'btn', 'btn2', 'buzz']),
    ('USB-C (data + charge-only), USB-serial and auto-boot', ['usbc', 'usbc2', 'usb']),
    ('Battery, charger, protection, load sharing', ['bat', 'bat2', 'chg', 'prot', 'ls']),
    ('Soft power (option A button / option B slide switch) and 3.3 V buck-boost', ['pwr', 'pwrsw', 'pwrsw2', 'bb', 'bulk']),
    ('I²C: I/O expander, ADC, I²C switch for the 2 OLEDs, IMU, OLEDs, Qwiic, sensor-bar link', ['tca', 'adc', 'mux', 'muxr', 'imu', 'oledl', 'oledr', 'qwiic', 'idc']),
    ('Motors: PCA9685 #1 (0x40) and 4 x L9110S', ['pca1', 'pwmhdr', 'drvFL', 'drvFR', 'drvRL', 'drvRR']),
    ('Bumpers', ['bumpFL', 'bumpFR', 'bumpRL', 'bumpRR']),
    ('LED rings: PCA9685 #2 (0x41) FL/FR, #3 (0x42) RL/RR, ring-centre NeoPixels', ['pca2', 'pca3', 'ringFL', 'ringFR', 'ringRL', 'ringRR', 'rresFL', 'rresFR', 'rresRL', 'rresRR']),
    ('FRONT SENSOR BAR (separate board): 3 x VL53L1X, 5 x TCRT5000', ['bar_idc', 'tof', 'bar_ir', 'floor', 'floor0', 'floor1', 'floor2', 'floor3', 'floor4']),
]
G = 2.54
snap = lambda v: round(v / G) * G
CH = 1.05   # label char width, mm


def extents(p):
    """bbox of pins + labels relative to symbol origin, in schematic coords (y down)."""
    xs, ys = [], []
    for x in p['_pins']:
        px, py = x['x'], -x['y']
        net = p['pins'].get(x['number'])
        L = (len(net) * CH + 1.5) if net else 1.0
        a = x['angle']
        dx, dy = {0: (-L, 0), 180: (L, 0), 90: (0, L), 270: (0, -L)}[a]
        xs += [px, px + dx]; ys += [py, py + dy]
    # body: assume between pins
    return min(xs) - 1, min(ys) - 3, max(xs) + 1, max(ys) + 3


W = 1500
x0, y = 20.0, 30.0
placed = []
texts = []
for title, grps in SECTIONS:
    texts.append((title, x0, y))
    y += 8
    x = x0
    rowh = 0
    for p in parts:
        if p['grp'] not in grps:
            continue
        l, t, r, b = extents(p)
        w, h = r - l, b - t
        if x + w > W - 20:
            x = x0; y += rowh + 6; rowh = 0
        ox, oy = snap(x - l + 1), snap(y - t + 1)
        p['_at'] = (ox, oy)
        x += w + 5
        rowh = max(rowh, h + 6)
    y += rowh + 14
# power flags row
texts.append(('Power flags', x0, y)); y += 8
flag_at = []
x = x0
for n in flags:
    flag_at.append((n, snap(x + 5), snap(y + 6)))
    x += max(20, len(n) * CH + 12)
y += 25
H = max(y + 10, 300)

# ---------------------------------------------------------------- write schematic
root = U()
lib_ids = sorted({p['lib'] for p in parts} | {'power:PWR_FLAG'})
libsyms = [libsym(l)[1] for l in lib_ids]


def font(size=1.27, hide=False, justify=None):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if justify:
        e.append([Sym('justify')] + [Sym(j) for j in justify])
    if hide:
        e.append([Sym('hide'), Sym('yes')])
    return e


def prop(name, val, x, y, hide=False, ang=0, justify=None):
    return [Sym('property'), name, val, [Sym('at'), x, y, ang], font(hide=hide, justify=justify)]


items = []
for title, tx, ty in texts:
    items.append([Sym('text'), title, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), tx, ty, 0],
                  font(2.5, justify=['left', 'bottom']), [Sym('uuid'), U()]])


def label(net, x, y, ang):
    j = ['left', 'bottom'] if ang in (0, 90) else ['right', 'bottom']
    return [Sym('label'), net, [Sym('at'), x, y, ang], font(justify=j), [Sym('uuid'), U()]]


LANG = {0: 180, 180: 0, 90: 270, 270: 90}
for p in parts:
    ox, oy = p['_at']
    p['_uuid'] = U()
    l, t, r, b = extents(p)
    fields = [prop('Reference', p['ref'], ox, oy + t - 1.5),
              prop('Value', p['value'], ox, oy + b + 1.5),
              prop('Footprint', p['fp'], ox, oy, hide=True),
              prop('Datasheet', '', ox, oy, hide=True),
              prop('Description', p.get('note', ''), ox, oy, hide=True),
              prop('LCSC', p['lcsc'], ox, oy, hide=True),
              prop('LCSC_status', p['lcsc_status'], ox, oy, hide=True),
              prop('MPN', p['mpn'], ox, oy, hide=True)]
    if p.get('board') == 'bar':
        fields.append(prop('Board', 'front sensor bar', ox, oy, hide=True))
    sym = [Sym('symbol'), [Sym('lib_id'), p['lib']], [Sym('at'), ox, oy, 0], [Sym('unit'), 1],
           [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes')], [Sym('on_board'), Sym('yes')],
           [Sym('dnp'), Sym('no')], [Sym('uuid'), p['_uuid']]] + fields
    for x in p['_pins']:
        sym.append([Sym('pin'), x['number'], [Sym('uuid'), U()]])
    sym.append([Sym('instances'), [Sym('project'), NAME, [Sym('path'), '/' + root, [Sym('reference'), p['ref']], [Sym('unit'), 1]]]])
    items.append(sym)
    done = {}
    for x in p['_pins']:
        px, py = round(ox + x['x'], 3), round(oy - x['y'], 3)
        net = p['pins'].get(x['number'])
        k = (px, py)
        if net:
            if done.get(k) is True:
                continue
            done[k] = True
            items.append(label(net, px, py, LANG[x['angle']]))
        else:
            done.setdefault(k, False)
    for k, v in done.items():
        if v is False:
            items.append([Sym('no_connect'), [Sym('at'), k[0], k[1]], [Sym('uuid'), U()]])

for i, (n, fx, fy) in enumerate(flag_at):
    items.append([Sym('symbol'), [Sym('lib_id'), 'power:PWR_FLAG'], [Sym('at'), fx, fy, 0], [Sym('unit'), 1],
                  [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes')], [Sym('on_board'), Sym('yes')],
                  [Sym('dnp'), Sym('no')], [Sym('uuid'), U()],
                  prop('Reference', '#FLG%02d' % (i + 1), fx, fy - 5, hide=True), prop('Value', 'PWR_FLAG', fx, fy - 4),
                  prop('Footprint', '', fx, fy, hide=True), prop('Datasheet', '', fx, fy, hide=True),
                  [Sym('pin'), '1', [Sym('uuid'), U()]],
                  [Sym('instances'), [Sym('project'), NAME, [Sym('path'), '/' + root, [Sym('reference'), '#FLG%02d' % (i + 1)], [Sym('unit'), 1]]]]])
    items.append(label(n, fx, fy, 270))

sch = [Sym('kicad_sch'), [Sym('version'), Sym('20250114')], [Sym('generator'), 'eeschema'], [Sym('generator_version'), '9.0'],
       [Sym('uuid'), root], [Sym('paper'), 'User', W, round(H)],
       [Sym('title_block'), [Sym('title'), 'New 4WD camera robot - placement validation'], [Sym('date'), '2026-12-03'],
        [Sym('rev'), 'draft 0.1'], [Sym('comment'), 1, 'Generated from new_robot_spec.html draft 0.23 - not routed'],
        [Sym('comment'), 2, 'LCSC field per part; LCSC_status = ok (checked) or check (confirm before ordering)']],
       [Sym('lib_symbols')] + libsyms] + items + [[Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]],
                                                 [Sym('embedded_fonts'), Sym('no')]]
os.makedirs(PRJ, exist_ok=True)
open(f'{PRJ}/{NAME}.kicad_sch', 'w', encoding='utf-8').write(dump(sch) + '\n')

# project files
if not os.path.exists(f'{PRJ}/{NAME}.kicad_pro'):
    json.dump({'meta': {'filename': NAME + '.kicad_pro', 'version': 3}, 'sheets': [[root, 'Root']]},
              open(f'{PRJ}/{NAME}.kicad_pro', 'w'), indent=2)
open(f'{PRJ}/sym-lib-table', 'w').write(
    '(sym_lib_table\n  (version 7)\n  (lib (name "new_robot")(type "KiCad")(uri "${KIPRJMOD}/kicad_parts/symbols/new_robot.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
open(f'{PRJ}/fp-lib-table', 'w').write(
    '(fp_lib_table\n  (version 7)\n  (lib (name "new_robot")(type "KiCad")(uri "${KIPRJMOD}/kicad_parts/footprints/new_robot.pretty")(options "")(descr "Copies from earlier boards + hand-solder variants"))\n)\n')

# save the placement data for the PCB step
json.dump([{k: v for k, v in p.items() if k not in ('_pins',)} for p in parts],
          open(os.path.dirname(os.path.abspath(__file__)) + '/parts.json', 'w'), indent=1, default=str)
print('parts:', len(parts), 'sheet', W, 'x', round(H))

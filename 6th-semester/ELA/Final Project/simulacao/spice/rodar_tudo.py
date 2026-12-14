"""Roda todas as simulações do amplificador (passos S7 a S14) e grava os dados em ../../dados."""
import json, re, numpy as np
from scipy.optimize import brentq
from sim import run, tran
OUT = '../../dados/'
R = {}

def save(name, header, cols, n=700):
    cols = [np.asarray(c) for c in cols]
    idx = np.linspace(0, len(cols[0]) - 1, min(n, len(cols[0]))).astype(int)
    with open(OUT + name, 'w') as fp:
        fp.write(header + '\n')
        for i in idx:
            fp.write(' '.join(f'{c[i]:.6g}' for c in cols) + '\n')

# S7: ponto de operação
log = run('op\nprint v(vref) v(o1) v(o2) v(vo) v(in) v(a) v(b) v(n2)\nprint i(vcc)', 'Vg g 0 DC 0')
for k in ['vref', 'o1', 'o2', 'vo', 'in', 'a', 'b', 'n2']:
    R['op_' + k] = float(re.search(rf'v\({k}\) = ([-0-9.eE+]+)', log).group(1))
R['op_icc'] = -float(re.search(r'i\(vcc\) = ([-0-9.eE+]+)', log).group(1))

# S8 e S14: AC
log = run('''ac dec 40 1 1Meg
let gdb = db(v(vo))
let fase = 180/pi*cph(v(vo))
let g1db = db(v(o1))
let f1 = 180/pi*cph(v(o1))
let zin = mag(v(in)/(-i(vg)))
wrdata ac.txt gdb fase g1db f1 zin''', 'Vg g 0 DC 0 AC 1')
d = np.loadtxt('ac.txt'); f = d[:, 0]; g = d[:, 1]; ph = d[:, 3]; g1 = d[:, 5]; p1 = d[:, 7]; zin = d[:, 9]
gi = lambda x, y=g: np.interp(np.log10(x), np.log10(f), y)
g0 = gi(800); lvl = g0 - 3.0103
R['ac_g0_db'] = g0; R['ac_g0'] = 10 ** (g0 / 20)
R['ac_fL'] = brentq(lambda x: gi(x) - lvl, 10, 800)
R['ac_fH'] = brentq(lambda x: gi(x) - lvl, 800, 1e5)
R['ac_fase800'] = gi(800, ph)
R['ac_u1_800'] = gi(800, g1)
R['ac_u1_f3'] = brentq(lambda x: gi(x, g1) - (gi(800, g1) - 3.0103), 10, 800)
R['ac_rin800'] = gi(800, zin)
R['ac_g_80'] = 10 ** (gi(80) / 20); R['ac_g_8k'] = 10 ** (gi(8000) / 20)
save('sim_ac.dat', 'f mag fase mag1 fase1', [f, g, ph, g1, p1], n=241)

# S9 e S10: transitórios com 0,6 V de pico
for fr, nm in [(800, 't800'), (80, 't80'), (8000, 't8k')]:
    t, c, thd, _ = tran(fr, 0.6, name=nm)
    vg, vin, vo1, vo2, vref, vo = c.T
    R[nm + '_vo_pk'] = (vo.max() - vo.min()) / 2
    R[nm + '_vo1_pk'] = (vo1.max() - vo1.min()) / 2
    R[nm + '_thd'] = thd
    save('sim_' + nm + '.dat', 't vg vo1 vo', [(t - t[0]) * 1e3, vg, vo1 - vo1.mean(), vo])

# S11: excursão (varredura de amplitude em 800 Hz)
sweep = []
for vp in np.arange(0.60, 0.851, 0.01):
    t, c, thd, _ = tran(800, vp, name='tmp')
    vo = c[:, 5]; vo2 = c[:, 3]
    sweep.append((vp, vo.max(), vo.min(), vo2.max(), vo2.min(), thd))
sweep = np.array(sweep)
R['clip_sweep'] = sweep.tolist()
on = [s for s in sweep if s[5] >= 1.0]
R['clip_onset_vp'] = on[0][0] if on else None
t, c, thd, _ = tran(800, 0.8, name='tclip')
R['clip08_thd'] = thd; R['clip08_vo2max'] = c[:, 3].max(); R['clip08_vo2min'] = c[:, 3].min()
R['clip08_vomax'] = c[:, 5].max(); R['clip08_vomin'] = c[:, 5].min()
save('sim_clip.dat', 't vg vo2 vo', [(t - t[0]) * 1e3, c[:, 0], c[:, 3], c[:, 5]])

# S12: taxa de variação
for fr, nm in [(8000, 'sr8k'), (20000, 'sr20k')]:
    gf = 10 ** (gi(fr) / 20)
    vp = 6.0 / gf
    t, c, thd, _ = tran(fr, vp, name=nm, tstop=0.1)
    vo = c[:, 5]
    dv = np.max(np.abs(np.diff(c[:, 3]) / np.diff(t))) / 1e6
    R[nm + '_vin_pk'] = vp; R[nm + '_vo_pk'] = (vo.max() - vo.min()) / 2
    R[nm + '_thd'] = thd; R[nm + '_dvdt'] = dv
    save('sim_' + nm + '.dat', 't vg vo', [(t - t[0]) * 1e6, c[:, 0], vo])

# Onda quadrada (comparação com o ensaio)
for fr, vpp, nm in [(200, 0.740, 'sq200'), (2000, 0.752, 'sq2k')]:
    t, c, thd, _ = tran(fr, vpp / 2, square=True, name=nm, nper_keep=1, tstop=0.15)
    vo = c[:, 5]; vg = c[:, 0]
    e = np.where(np.diff(np.sign(vg)) > 0)[0][0]
    n = len(t); T = 1 / fr; dt = t[1] - t[0]; half = int(round(T / 2 / dt))
    seg = vo[e + 1:e + half - 2]
    before = vo[e - 1]
    pk = seg.min() if seg.mean() < before else seg.max()
    end = seg[-1]
    a, b = before, pk
    def cross(fr_):
        lv = a + fr_ * (b - a)
        i = np.where((seg - lv) * np.sign(b - a) >= 0)[0]
        return i[0] * dt
    R[nm + '_pk'] = abs(pk); R[nm + '_end'] = abs(end); R[nm + '_tilt'] = 100 * (abs(pk) - abs(end)) / abs(pk)
    R[nm + '_tr'] = cross(0.9) - cross(0.1)
    save('sim_' + nm + '.dat', 't vg vo', [(t - t[0]) * 1e3, vg, vo])

json.dump(R, open('resultados.json', 'w'), indent=1, default=float)
for k, v in R.items():
    if k != 'clip_sweep': print(k, v)
print('varredura (vp, vomax, vomin, vo2max, vo2min, thd):')
for s in sweep: print(' '.join(f'{x:.3f}' if i < 5 else f'{x:.3g}' for i, x in enumerate(s)))

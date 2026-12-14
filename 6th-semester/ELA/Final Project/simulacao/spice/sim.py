"""Simulações do amplificador no ngspice (valores montados, modelo comportamental do 741)."""
import subprocess, numpy as np, re, sys, os
BASE = open('amp.cir').read().split('.control')[0]

def run(ctrl, src):
    net = BASE.replace('Vg g 0 DC 0 AC 1 SIN(0 0.6 800)', src) + '.control\n' + ctrl + '\n.endc\n.end\n'
    open('tmp.cir', 'w').write(net)
    out = subprocess.run(['ngspice', '-b', 'tmp.cir'], capture_output=True, text=True)
    return out.stdout + out.stderr

def tran(f, vp, nper_keep=2, tstop=None, square=False, name=None, step=None):
    T = 1 / f
    tstop = tstop or max(0.15, 20 * T)
    step = step or T / 2000
    if square:
        tr = T / 1e4
        src = f'Vg g 0 DC 0 PULSE({-vp} {vp} 0 {tr} {tr} {T/2-tr} {T})'
    else:
        src = f'Vg g 0 DC 0 SIN(0 {vp} {f})'
    t0 = tstop - nper_keep * T
    ctrl = f'''tran {step} {tstop} {t0} {step}
linearize v(g) v(in) v(o1) v(o2) v(vref) v(vo)
wrdata {name or "tmp_tran"}.txt v(g) v(in) v(o1) v(o2) v(vref) v(vo)
fourier {f} v(vo)'''
    log = run(ctrl, src)
    d = np.loadtxt((name or 'tmp_tran') + '.txt')
    t = d[:, 0]; cols = d[:, 1::2]
    thd = re.search(r'THD:\s*([0-9.eE+-]+)\s*%', log)
    return t, cols, (float(thd.group(1)) if thd else None), log

if __name__ == '__main__':
    t, c, thd, log = tran(800, 0.6, name='t800')
    vg, vin, vo1, vo2, vref, vo = c.T
    print('800 Hz: vo pico', vo.max(), vo.min(), 'THD', thd)

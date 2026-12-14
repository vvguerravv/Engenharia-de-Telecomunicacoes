"""Simulações do regulador (S1 a S6), do aspecto a investigar e do conjunto (S15)."""
import subprocess, re, json, numpy as np
from scipy.optimize import brentq
BASE = open('reg.cir').read().split('.control')[0]
OUT = '../../dados/'
R = {}

def net(vnr=25, rl=900, xr=0.567, vnr_src=None, rl_el=None, extra=''):
    s = BASE.replace('.param vnr=25 rl=900 xr=0.567', f'.param vnr={vnr} rl={rl} xr={xr}')
    if vnr_src: s = s.replace('Vnr nr 0 DC {vnr}', vnr_src)
    if rl_el: s = s.replace('RL vo 0 {rl}', rl_el)
    return s + extra

def run(n, ctrl):
    open('r.cir', 'w').write(n + '.control\n' + ctrl + '\n.endc\n.end\n')
    o = subprocess.run(['ngspice', '-b', 'r.cir'], capture_output=True, text=True)
    return o.stdout + o.stderr

def op(**kw):
    log = run(net(**kw), 'op\nprint v(vo) v(z) v(fb) v(ctl) v(base) i(vnr) @q1[ib] @q1[ic] @dz[id]')
    g = lambda k: float(re.search(re.escape(k) + r' = ([-0-9.eE+]+)', log).group(1))
    return dict(vo=g('v(vo)'), vz=g('v(z)'), vfb=g('v(fb)'), vctl=g('v(ctl)'), vb=g('v(base)'),
                iin=-g('i(vnr)'), ib=g('@q1[ib]'), ic=g('@q1[ic]'), iz=-g('@dz[id]'))

# S1: ajuste de P1 para 18,00 V com Vnr = 25 V e carga de 20 mA (900 ohm)
xr = brentq(lambda x: op(xr=x)['vo'] - 18.0, 0.3, 0.9, xtol=1e-5)
R['p1_cursor'] = xr
o = op(xr=xr); R['s1'] = o
o['pq1'] = (25 - o['vo']) * o['ic']
print('S1', xr, o)

# S2: varredura de Vnr (linha e dropout)
log = run(net(xr=xr), 'dc Vnr 15 36 0.05\nwrdata dcline.txt v(vo) v(ctl)')
d = np.loadtxt('dcline.txt'); vn, vo, vctl = d[:, 0], d[:, 1], d[:, 3]
with open(OUT + 'sim_reg_linha.dat', 'w') as fp:
    fp.write('vnr vo vctl\n')
    for a, b, c in zip(vn[::4], vo[::4], vctl[::4]): fp.write(f'{a:.4g} {b:.6g} {c:.6g}\n')
vo_i = lambda x: np.interp(x, vn, vo)
R['s2_vo23'] = vo_i(23); R['s2_vo25'] = vo_i(25); R['s2_vo30'] = vo_i(30); R['s2_vo36'] = vo_i(36)
R['s2_linha_23_30'] = vo_i(30) - vo_i(23)
# dropout: menor Vnr com Vo a menos de 1 % do valor em 25 V
def dropout(vn, vo):
    sl = np.gradient(vo, vn)
    bad = np.where(sl >= 0.1)[0]
    return vn[bad.max() + 1] if len(bad) else vn[0]
R['s2_dropout_vnr'] = dropout(vn, vo)
R['s2_vo_dropout'] = vo_i(R['s2_dropout_vnr'])
print('S2', {k: R[k] for k in R if k.startswith('s2')})

# S3: regulação de carga (corrente de 0 a 40 mA com fonte de corrente)
log = run(net(xr=xr, rl_el='IL vo 0 DC 0'), 'dc IL 0 0.04 0.0005\nwrdata dcload.txt v(vo)')
d = np.loadtxt('dcload.txt'); il, vol = d[:, 0], d[:, 1]
with open(OUT + 'sim_reg_carga.dat', 'w') as fp:
    fp.write('il vo\n')
    for a, b in zip(il[::2] * 1e3, vol[::2]): fp.write(f'{a:.4g} {b:.6g}\n')
R['s3_vo0'] = vol[0]; R['s3_vo20'] = np.interp(0.02, il, vol); R['s3_vo40'] = np.interp(0.04, il, vol)
R['s3_reg_0_20'] = R['s3_vo0'] - R['s3_vo20']
print('S3', {k: R[k] for k in R if k.startswith('s3')})

# S4: ondulação de 1 Vpp em 120 Hz sobre Vnr = 25 V
log = run(net(xr=xr, vnr_src='Vnr nr 0 DC 25 SIN(25 0.5 120)'),
          'tran 20u 0.3 0.25 20u\nlinearize v(nr) v(vo)\nwrdata rip.txt v(nr) v(vo)')
d = np.loadtxt('rip.txt'); t = d[:, 0]; vnrt = d[:, 1]; vot = d[:, 3]
R['s4_rip_in'] = vnrt.max() - vnrt.min(); R['s4_rip_out'] = vot.max() - vot.min()
R['s4_rej_db'] = 20 * np.log10(R['s4_rip_in'] / R['s4_rip_out'])
with open(OUT + 'sim_reg_ripple.dat', 'w') as fp:
    fp.write('t vnr vo\n')
    for i in np.linspace(0, len(t) - 1, 600).astype(int): fp.write(f'{(t[i]-t[0])*1e3:.5g} {vnrt[i]:.6g} {vot[i]:.6g}\n')
print('S4', {k: R[k] for k in R if k.startswith('s4')})

# S5: degrau de linha (23 -> 30 V) e de carga (10 -> 20 mA)
log = run(net(xr=xr, vnr_src='Vnr nr 0 DC 23 PULSE(23 30 5m 10u 10u 10m 40m)'),
          'tran 2u 20m 0 2u\nlinearize v(nr) v(vo)\nwrdata stepl.txt v(nr) v(vo)')
d = np.loadtxt('stepl.txt'); t, vnrt, vot = d[:, 0], d[:, 1], d[:, 3]
pre = vot[(t > 4e-3) & (t < 5e-3)].mean(); post = vot[(t > 14e-3) & (t < 15e-3)].mean()
R['s5_linha_pico'] = (vot[(t > 5e-3) & (t < 15e-3)].max() - post); R['s5_linha_dv'] = post - pre
with open(OUT + 'sim_reg_degrau_linha.dat', 'w') as fp:
    fp.write('t vnr vo\n')
    for i in np.linspace(0, len(t) - 1, 700).astype(int): fp.write(f'{t[i]*1e3:.5g} {vnrt[i]:.6g} {vot[i]:.6g}\n')
log = run(net(xr=xr, rl_el='RL vo 0 1800\nRL2 vo sw 1800\nSW sw 0 ctlsw 0 swm\nVsw ctlsw 0 PULSE(0 1 5m 1u 1u 10m 40m)\n.model swm SW(VT=0.5 RON=0.01 ROFF=1e9)'),
          'tran 2u 20m 0 2u\nlinearize v(vo) i(vnr)\nwrdata stepc.txt v(vo)')
d = np.loadtxt('stepc.txt'); t, vot = d[:, 0], d[:, 1]
pre = vot[(t > 4e-3) & (t < 5e-3)].mean(); post = vot[(t > 14e-3) & (t < 15e-3)].mean()
seg = vot[(t > 5e-3) & (t < 15e-3)]
R['s5_carga_sub'] = post - seg.min(); R['s5_carga_dv'] = post - pre
seg2 = vot[(t > 15e-3)]
R['s5_carga_sobre'] = seg2.max() - vot[t > 19e-3].mean()
with open(OUT + 'sim_reg_degrau_carga.dat', 'w') as fp:
    fp.write('t vo\n')
    for i in np.linspace(0, len(t) - 1, 700).astype(int): fp.write(f'{t[i]*1e3:.5g} {vot[i]:.6g}\n')
print('S5', {k: R[k] for k in R if k.startswith('s5')})

# S6: dissipação em Q1 no pior caso (Vnr = 30 V, 20 mA) e em curto
o30 = op(vnr=30, xr=xr); R['s6'] = o30
R['s6_pq1'] = (30 - o30['vo']) * o30['ic']
print('S6', R['s6_pq1'], o30)

# Aspecto a investigar: grupos de 14, 16 e 18 V (mesma carga de 20 mA, divisor equivalente)
def net_div(vnr, rl, kf, vnr_src=None):
    s = net(vnr=vnr, rl=rl, vnr_src=vnr_src)
    for lin in ['R6 vo p1t 4.7k', 'RP1a p1t fb {2k*(1-xr)}', 'RP1b fb p1b {2k*xr}', 'R7 p1b 0 10k']:
        s = s.replace(lin, '')
    return s.replace('RL vo 0 {rl}', 'RL vo 0 {rl}\nRtop vo fb %g\nRbot fb 0 %g' % (16.7e3 * (1 - kf), 16.7e3 * kf))
def vo_div(vnr, rl, kf):
    log = run(net_div(vnr, rl, kf), 'op\nprint v(vo)')
    return float(re.search(r'v\(vo\) = ([-0-9.eE+]+)', log).group(1))
asp = []
for vo_alvo in (14, 16, 18):
    rl = vo_alvo / 0.02
    kf = brentq(lambda k: vo_div(25, rl, k) - vo_alvo, 0.5, 0.95, xtol=1e-6)
    log = run(net_div(25, rl, kf), 'dc Vnr 10 36 0.05\nwrdata asp.txt v(vo)')
    d = np.loadtxt('asp.txt'); vn, vo = d[:, 0], d[:, 1]
    vmin = dropout(vn, vo)
    ie = vo_alvo / rl + vo_alvo / 16.7e3
    asp.append(dict(vo=vo_alvo, kf=kf, vnr_min=vmin, janela=36 - vmin,
                    pq1_vmin=(vmin - vo_alvo) * ie, pq1_36=(36 - vo_alvo) * ie))
    with open(OUT + 'sim_reg_aspecto_%d.dat' % vo_alvo, 'w') as fp:
        fp.write('vnr vo\n')
        for a, b in zip(vn[::4], vo[::4]): fp.write(f'{a:.4g} {b:.6g}\n')
R['aspecto'] = asp
print('Aspecto', asp)
json.dump(R, open('resultados_reg.json', 'w'), indent=1, default=float)

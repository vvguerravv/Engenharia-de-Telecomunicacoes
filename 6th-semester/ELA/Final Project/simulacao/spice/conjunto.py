"""S15: amplificador alimentado pelo regulador, com Vnr ondulado (25 V + 1 Vpp em 120 Hz)."""
import subprocess, re, json, numpy as np
reg = open('reg.cir').read().split('.control')[0]
amp = open('amp.cir').read().split('.control')[0]
xr = json.load(open('resultados_reg.json'))['p1_cursor']
reg = reg.replace('.param vnr=25 rl=900 xr=0.567', f'.param vnr=25 rl=900 xr={xr}')
reg = reg.replace('Vnr nr 0 DC {vnr}', 'Vnr nr 0 DC 25 SIN(25 0.5 120)').replace('RL vo 0 {rl}', '')
reg = re.sub(r'\bvo\b', 'vreg', reg).replace('.nodeset v(vreg)=18', '.nodeset v(vreg)=18')
reg = '\n'.join(l for l in reg.splitlines() if not l.startswith('.include') and not l.startswith('*'))
amp = amp.replace('Vcc vcc 0 DC 18', 'Rlig vreg vcc 0.001')
R = {}
def run(src, ctrl, nome):
    a = amp.replace('Vg g 0 DC 0 AC 1 SIN(0 0.6 800)', src)
    open('c.cir', 'w').write(a + '\n' + reg + '\n.control\n' + ctrl + '\n.endc\n.end\n')
    o = subprocess.run(['ngspice', '-b', 'c.cir'], capture_output=True, text=True)
    return o.stdout + o.stderr
# sem sinal: ondulação na saída do regulador e do amplificador
log = run('Vg g 0 DC 0', 'tran 20u 0.5 0.4 20u\nlinearize v(nr) v(vreg) v(vref) v(vo)\nwrdata c0.txt v(nr) v(vreg) v(vref) v(vo)', 'c0')
d = np.loadtxt('c0.txt'); t = d[:, 0]; nr, vreg, vref, vo = d[:, 1], d[:, 3], d[:, 5], d[:, 7]
R['rip_nr'] = np.ptp(nr); R['rip_vreg'] = np.ptp(vreg); R['rip_vref'] = np.ptp(vref); R['rip_vo'] = np.ptp(vo)
R['vreg_med'] = vreg.mean()
# com sinal de 0,6 V de pico em 800 Hz
log = run('Vg g 0 DC 0 SIN(0 0.6 800)', 'tran 2u 0.5 0.45 2u\nlinearize v(g) v(vreg) v(vo)\nwrdata c1.txt v(g) v(vreg) v(vo)\nfourier 800 v(vo)', 'c1')
d = np.loadtxt('c1.txt'); vg, vreg1, vo1 = d[:, 1], d[:, 3], d[:, 5]
R['sinal_vo_pk'] = np.ptp(vo1) / 2; R['sinal_ganho'] = R['sinal_vo_pk'] / 0.6
R['sinal_rip_vreg'] = np.ptp(vreg1)
m = re.search(r'THD:\s*([0-9.eE+-]+)\s*%', log); R['sinal_thd'] = float(m.group(1)) if m else None
json.dump(R, open('resultados_conjunto.json', 'w'), indent=1, default=float)
print(R)

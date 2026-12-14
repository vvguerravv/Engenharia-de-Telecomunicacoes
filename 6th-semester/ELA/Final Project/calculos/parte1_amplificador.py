"""Memorial de cálculo, Parte 1 (amplificador). Projeto do Grupo C, Eletrônica I.

Resolve o circuito completo por análise nodal (MNA) no domínio da frequência:
gerador com Rs, Sallen-Key passa-altas com U1 seguidor, rede de Vref (R3, R4, CB),
inversor U2 com Rf || Cf, Cout e RL. Os AmpOps são modelados com polo único
(A0 = 200 V/mV, GBW ajustável) e resistência de saída de 75 ohms.

Uso:
    python3 parte1_amplificador.py            # imprime os resultados
    python3 parte1_amplificador.py --mc       # inclui Monte Carlo de tolerâncias
Os dados do diagrama de Bode são gravados em ../dados/.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

VCC = 18.0
RO = 75.0  # resistência de saída do 741 (ohms)

# Valores comerciais adotados
P = dict(
    Rs=50.0, RL=1200.0,
    R3=47e3, R4=47e3, CB=10e-6,
    R1=22e3, R2=47e3, C1=56e-9, C2=56e-9,
    R5=10e3, Rf=100e3, Cf=180e-12,
    Cout=22e-6,
    A0=2e5, GBW=1e6,
)


def nodal(f, p):
    """Tensões de nó para vg = 1 V. Índices: 0 g, 1 n1, 2 A, 3 B, 4 O1i, 5 O1,
    6 Vref, 7 N2, 8 O2i, 9 O2, 10 L (carga)."""
    s = 2j * np.pi * f
    A = p["A0"] / (1 + s * p["A0"] / (2 * np.pi * p["GBW"]))
    n = 11
    Y = np.zeros((n + 3, n + 3), complex)
    b = np.zeros(n + 3, complex)

    def adm(i, j, y):
        Y[i, i] += y; Y[j, j] += y; Y[i, j] -= y; Y[j, i] -= y

    adm(0, 1, 1 / p["Rs"]); adm(1, 2, s * p["C1"]); adm(2, 5, 1 / p["R1"])
    adm(2, 3, s * p["C2"]); adm(3, 6, 1 / p["R2"])
    Y[6, 6] += 1 / p["R3"] + 1 / p["R4"] + s * p["CB"]
    adm(4, 5, 1 / RO); adm(5, 7, 1 / p["R5"]); adm(7, 9, 1 / p["Rf"] + s * p["Cf"])
    adm(8, 9, 1 / RO); adm(9, 10, s * p["Cout"]); Y[10, 10] += 1 / p["RL"]
    k = n;     Y[0, k] = 1; Y[k, 0] = 1; b[k] = 1.0          # fonte vg
    k = n + 1; Y[4, k] = 1; Y[k, 4] = 1; Y[k, 3] = -A; Y[k, 5] = A  # U1
    k = n + 2; Y[8, k] = 1; Y[k, 8] = 1; Y[k, 6] = -A; Y[k, 7] = A  # U2
    return np.linalg.solve(Y, b)


def vo(f, p):
    return nodal(f, p)[10]


def banda(p, fc=800.0):
    g0 = abs(vo(fc, p))
    alvo = g0 / np.sqrt(2)
    h = lambda f: abs(vo(f, p)) - alvo
    return g0, brentq(h, 10, 500), brentq(h, 1e3, 5e4)


def main():
    p = P
    print("== Passo 2: ganho necessário")
    print(f"|Av| = {6/0.6:.2f} V/V = {20*np.log10(10):.2f} dB")

    print("== Passo 3: viabilidade")
    print(f"SR exigido (8 kHz, 6 V) = {2*np.pi*8e3*6/1e6:.3f} V/us")
    print(f"SR exigido (8,8 kHz)    = {2*np.pi*8.8e3*6/1e6:.3f} V/us")
    print(f"banda de potência plena = {0.5e6/(2*np.pi*6)/1e3:.1f} kHz")
    print(f"GBW/(1+Rf/R5)           = {p['GBW']/(1+p['Rf']/p['R5'])/1e3:.1f} kHz")
    print(f"pico em RL              = {6/p['RL']*1e3:.2f} mA")

    print("== Passo 4: Vref")
    idiv = VCC / (p["R3"] + p["R4"]); rth = p["R3"] * p["R4"] / (p["R3"] + p["R4"])
    fcb = 1 / (2 * np.pi * rth * p["CB"])
    att = 0.5 / np.sqrt(1 + (120 / fcb) ** 2)
    print(f"I_div = {idiv*1e6:.1f} uA, Rth = {rth/1e3:.1f} k, CB(1 Hz) = {1/(2*np.pi*rth)*1e6:.2f} uF")
    print(f"f_CB = {fcb:.3f} Hz, atenuação em 120 Hz = {att:.2e} ({20*np.log10(att):.1f} dB)")

    print("== Passo 6: resistência de entrada")
    v = nodal(800, p); i = (v[0] - v[1]) / p["Rs"]
    print(f"Rin(800 Hz) = {abs(v[1]/i)/1e3:.1f} k, vin/vg = {abs(v[1]):.4f}, ganho U1 = {abs(v[5]):.4f}")

    print("== Passo 7: corte inferior")
    c = p["C1"]; r1 = 1 / (2 * np.pi * 80 * c * np.sqrt(2))
    print(f"R1 calc = {r1/1e3:.2f} k, R2 calc = {2*r1/1e3:.2f} k")
    f0 = 1 / (2 * np.pi * c * np.sqrt(p["R1"] * p["R2"])); q = 0.5 * np.sqrt(p["R2"] / p["R1"])
    print(f"comercial: f0 = {f0:.1f} Hz, Q = {q:.3f}")
    print(f"Cout min = {1/(2*np.pi*8*p['RL'])*1e6:.1f} uF, polo de Cout = {1/(2*np.pi*p['RL']*p['Cout']):.2f} Hz")

    print("== Passo 8: corte superior")
    taut = (1 + p["Rf"] / p["R5"]) / (2 * np.pi * p["GBW"])
    cf1 = 1 / (2 * np.pi * p["Rf"] * 8e3)
    print(f"Cf ideal = {cf1*1e12:.1f} pF, tau_GBW = {taut*1e6:.2f} us, fH com Cf ideal = {1/(2*np.pi*(p['Rf']*cf1+taut)):.0f} Hz")
    print(f"Cf corrigido = {(1/(2*np.pi*8e3)-taut)/p['Rf']*1e12:.1f} pF")
    for g in (0.5e6, 1e6, 1.5e6):
        t = (1 + p["Rf"] / p["R5"]) / (2 * np.pi * g)
        print(f"  GBW {g/1e6:.1f} MHz: fH = {1/(2*np.pi*(p['Rf']*p['Cf']+t)):.0f} Hz")

    print("== Passo 9: banda resultante")
    g0, fl, fh = banda(p)
    print(f"G0 = {g0:.4f} V/V ({20*np.log10(g0):.2f} dB), fL = {fl:.2f} Hz, fH = {fh:.0f} Hz")
    print(f"erros: G0 {100*(g0/10-1):+.2f} %, fL {100*(fl/80-1):+.2f} %, fH {100*(fh/8e3-1):+.2f} %")

    out = Path(__file__).resolve().parent.parent / "dados"
    out.mkdir(exist_ok=True)
    f = np.logspace(0, 6, 301)
    vv = np.array([nodal(x, p) for x in f])
    for nome, idx in (("bode_vo.dat", 10), ("bode_u1.dat", 5)):
        h = vv[:, idx]
        fase = np.degrees(np.unwrap(np.angle(h)))
        fase -= 360 * np.round(fase[np.argmin(abs(f - 800))] / 360)  # referência em 800 Hz
        with open(out / nome, "w") as fo:
            fo.write("f mag fase\n")
            for x, m, ph in zip(f, 20 * np.log10(abs(h)), fase):
                fo.write(f"{x:.6g} {m:.6g} {ph:.6g}\n")

    print("== Passo 10: consumo")
    ip = 6 / p["RL"]
    imed = 2 * 1.7e-3 + idiv + ip / np.pi
    ipk = 2 * 2.8e-3 + idiv + ip + 0.6 / p["R5"] + 6 / p["Rf"]
    print(f"I média típica = {imed*1e3:.2f} mA, I pico pior caso = {ipk*1e3:.2f} mA")

    print("== Passo 11: potências")
    rlac = 1 / (1 / p["RL"] + 1 / p["Rf"])
    pout = (2 * 6 / rlac) * (9 / np.pi - 6 / 4)
    print(f"P(R3) = {9**2/p['R3']*1e3:.2f} mW, P(Rf) = {36/2/p['Rf']*1e3:.2f} mW, P(RL) = {36/2/p['RL']*1e3:.1f} mW")
    print(f"P(U2) = {(pout+VCC*2.8e-3)*1e3:.1f} mW, Tj(40 C) = {40+100*(pout+VCC*2.8e-3):.1f} C")

    print("== Desvio CC na saída de U2")
    for nome, ib, vos in (("típico", 80e-9, 2e-3), ("pior caso", 500e-9, 6e-3)):
        print(f"{nome}: Ib -> {(10*ib*p['R2']+ib*p['Rf'])*1e3:.0f} mV, Vos -> +/-{21*vos*1e3:.0f} mV")

    if "--mc" in sys.argv:
        rng = np.random.default_rng(1)
        tol = dict(R3=.01, R4=.01, R1=.01, R2=.01, R5=.01, Rf=.01,
                   C1=.05, C2=.05, Cf=.05, Cout=.2, CB=.2)
        res = []
        for _ in range(1500):
            q = dict(p)
            for k, t in tol.items():
                q[k] = p[k] * (1 + rng.uniform(-t, t))
            q["GBW"] = rng.uniform(0.6e6, 1.4e6)
            res.append(banda(q))
        res = np.array(res)
        for j, (nome, ref) in enumerate((("ganho", 10), ("fL", 80), ("fH", 8e3))):
            e = 100 * (res[:, j] / ref - 1)
            print(f"MC {nome}: {e.min():+.1f} % a {e.max():+.1f} %, dentro de 10 %: {100*np.mean(abs(e)<=10):.1f} %")


if __name__ == "__main__":
    main()

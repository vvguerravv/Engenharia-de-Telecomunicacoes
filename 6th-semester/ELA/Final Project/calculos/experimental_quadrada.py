"""Onda quadrada (passo 15): resposta calculada e valores medidos em 08/12/2026.

A resposta calculada usa a mesma função de transferência do memorial:
Sallen-Key passa-altas (C1 = C2 = 56 nF, R1 = 22 kΩ, R2 = 47 kΩ),
inversor com Rf = 100 kΩ, Cf = 180 pF e GBW de 1 MHz, e Cout = 22 µF com RL.

Os valores medidos vêm das fotos da tela do osciloscópio:
- máximo e mínimo da saída: medidas automáticas do osciloscópio;
- nível no fim do semiciclo, inclinação e tempo de subida: lidos na foto,
  convertendo a posição do traço em tensão (referência: máximo e mínimo
  medidos) e em tempo (referência: período do sinal). Em 2 kHz o tempo de
  subida é a média de oito bordas (desvio de 14 µs entre elas).
"""
import numpy as np
from scipy import signal

C, R1, R2 = 56e-9, 22e3, 47e3
RF, CF, K, GBW = 100e3, 180e-12, 10.0, 1e6
TC = 22e-6 * 1.2e3

MEDIDO = {
    200:  dict(vin_pp=0.740, vmax=6.40, vmin=-6.20, fim=0.3, incl=95, tr=None),
    2000: dict(vin_pp=0.752, vmax=3.44, vmin=-3.38, fim=3.1, incl=7, tr=51e-6),
}


def sistema():
    wt = 2 * np.pi * GBW
    tau = RF * CF
    num = np.polymul(np.polymul([1, 0, 0], [-K]), [TC, 0])
    den = np.polymul([1, 2 / (R2 * C), 1 / (R1 * R2 * C**2)],
                     [tau / wt, tau + (1 + K) / wt, 1])
    den = np.polymul(den, [TC, 1])
    return signal.lti(num, den)


def resposta(f, vpp):
    T = 1 / f
    dt = T / 4000
    t = np.arange(0, 40 * T, dt)
    u = vpp / 2 * signal.square(2 * np.pi * f * t)
    _, y, _ = signal.lsim(sistema(), u, t)
    n = int(round(T / dt))
    yl, ul = y[-n:], u[-n:]
    e = np.where(np.diff(np.sign(ul)) != 0)[0][0]
    seg = yl[e + 1:e + n // 2 - 2]
    antes = yl[e - 2]
    pico = seg.max() if seg.mean() > antes else seg.min()
    fim = seg[-1]
    a, b = antes, pico

    def cruza(fr):
        nivel = a + fr * (b - a)
        i = np.where((seg - nivel) * np.sign(b - a) >= 0)[0]
        return i[0] * dt
    tr = cruza(0.9) - cruza(0.1)
    return abs(pico), abs(fim), 100 * (abs(pico) - abs(fim)) / abs(pico), tr


if __name__ == "__main__":
    for f, m in MEDIDO.items():
        pico, fim, incl, tr = resposta(f, m["vin_pp"])
        print(f"{f} Hz")
        print(f"  calculado: pico ±{pico:.2f} V, fim do semiciclo ±{fim:.2f} V, "
              f"inclinação {incl:.0f} %, tempo de subida {tr*1e6:.0f} µs")
        trm = f"{m['tr']*1e6:.0f} µs" if m["tr"] else "não medido"
        print(f"  medido:    pico {m['vmax']:+.2f} / {m['vmin']:+.2f} V, fim do semiciclo ±{m['fim']:.1f} V, "
              f"inclinação {m['incl']} %, tempo de subida {trm}")
    print(f"\n0,35/fH com fH medido de 7,02 kHz: {0.35/7.02e3*1e6:.0f} µs")
    print(f"10 a 90 % de um degrau de 6,5 V limitado por 0,5 V/µs: {0.8*6.5/0.5:.1f} µs")

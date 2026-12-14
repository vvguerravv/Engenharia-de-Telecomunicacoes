"""Resposta em frequência medida em laboratório (08/12/2026), passo 13.

Valores lidos das fotos da tela do osciloscópio TBS1052B.
CH1 na entrada do amplificador, CH2 sobre RL (acoplamento CA, ponta 10X).
Colunas: frequência nominal (Hz), V_in RMS (mV), V_o RMS (V),
V_in pico a pico (mV), V_o pico a pico (V), escala do CH2 (V/div), foto.

Nas fotos de 400 Hz a 1 kHz o CH2 estava em 5 V/div; a resolução vertical
fica perto de 0,2 V por nível e o pico a pico aparece sempre como 7,00 V.
Nessas frequências o RMS é a leitura usada.
As frequências de 400, 500 e 600 Hz foram conferidas contando os ciclos
na tela, porque o frequencímetro do trigger ainda mostrava o valor anterior.
"""
import numpy as np
from pathlib import Path

DADOS = [
    # f,     vin_rms, vo_rms, vin_pp, vo_pp, ch2_div, foto
    (20,     241, 0.121, 700, 0.376, 0.2, "10.41.13"),
    (30,     239, 0.277, 740, 0.920, 0.2, "10.41.14"),
    (40,     240, 0.490, 720, 1.44,  0.5, "10.41.14 (1)"),
    (50,     242, 0.750, 740, 2.18,  0.5, "10.41.14 (2)"),
    (60,     240, 1.03,  720, 3.00,  1.0, "10.41.14 (3)"),
    (70,     240, 1.32,  760, 3.76,  2.0, "10.41.15"),
    (80,     240, 1.57,  720, 4.48,  2.0, "10.41.15 (1)"),
    (90,     241, 1.78,  720, 5.12,  2.0, "10.41.15 (2)"),
    (100,    241, 1.94,  720, 5.60,  2.0, "10.41.16"),
    (200,    240, 2.37,  700, 6.80,  2.0, "10.41.16 (1)"),
    (300,    239, 2.39,  800, 6.88,  2.0, "10.41.16 (2)"),
    (400,    240, 2.39,  720, 7.00,  5.0, "10.41.16 (3)"),
    (500,    241, 2.38,  720, 7.00,  5.0, "10.41.17"),
    (600,    241, 2.38,  700, 7.00,  5.0, "10.41.17 (1)"),
    (700,    239, 2.38,  700, 7.00,  5.0, "10.41.17 (2)"),
    (800,    240, 2.37,  720, 7.00,  5.0, "10.41.17 (3)"),
    (900,    240, 2.36,  700, 7.00,  5.0, "10.41.18"),
    (1000,   240, 2.35,  780, 7.00,  5.0, "10.41.18 (1)"),
    (2000,   241, 2.25,  720, 6.40,  2.0, "10.41.18 (2)"),
    (3000,   241, 2.16,  712, 6.24,  2.0, "10.41.18 (3)"),
    (4000,   243, 2.06,  712, 6.08,  2.0, "10.41.19"),
    (5000,   242, 1.94,  744, 5.68,  2.0, "10.41.19 (1)"),
    (6000,   243, 1.82,  712, 5.36,  2.0, "10.41.19 (2)"),
    (7000,   244, 1.71,  712, 5.12,  2.0, "10.41.19 (3)"),
    (8000,   244, 1.59,  760, 4.80,  2.0, "10.41.20"),
    (9000,   243, 1.48,  720, 4.56,  2.0, "10.41.20 (1)"),
    (10000,  243, 1.38,  712, 4.16,  2.0, "10.41.20 (2)"),
    (20000,  244, 0.737, 760, 2.28,  1.0, "10.41.20 (3)"),
]

ESPEC = dict(G=10.0, fL=80.0, fH=8000.0)
PROJ = dict(G=9.94, fL=79.0, fH=8150.0)


def corte(f, g, alvo, faixa):
    """Interpolação em log(f) do ponto onde o ganho cruza 'alvo'."""
    f, g = np.asarray(f, float), np.asarray(g, float)
    m = (f >= faixa[0]) & (f <= faixa[1])
    f, g = f[m], g[m]
    for i in range(len(f) - 1):
        if (g[i] - alvo) * (g[i + 1] - alvo) <= 0:
            t = (alvo - g[i]) / (g[i + 1] - g[i])
            return f[i] * (f[i + 1] / f[i]) ** t
    return float("nan")


def main():
    f = np.array([d[0] for d in DADOS], float)
    vin = np.array([d[1] for d in DADOS], float) / 1000
    vo = np.array([d[2] for d in DADOS], float)
    g = vo / vin
    gdb = 20 * np.log10(g)

    banda = (f >= 200) & (f <= 1000)
    g0 = g[banda].mean()
    alvo = g0 / np.sqrt(2)
    fL = corte(f, g, alvo, (20, 800))
    fH = corte(f, g, alvo, (800, 20000))

    print("f(Hz)   Vin(mV)  Vo(V)   G(V/V)  G(dB)")
    for fi, vi, voi, gi, gdi in zip(f, vin, vo, g, gdb):
        print(f"{fi:7.0f} {vi*1000:7.0f} {voi:7.3f} {gi:7.3f} {gdi:7.2f}")
    print()
    print(f"Ganho na banda média (200 Hz a 1 kHz): {g0:.3f} V/V = {20*np.log10(g0):.2f} dB")
    print(f"Nível de -3 dB: {alvo:.3f} V/V")
    print(f"fL = {fL:.1f} Hz   fH = {fH:.0f} Hz")
    for nome, med in [("G", g0), ("fL", fL), ("fH", fH)]:
        e = ESPEC[nome]
        p = PROJ[nome]
        print(f"{nome}: medido {med:.4g}  especificado {e:.4g} ({100*(med/e-1):+.1f} %)"
              f"  projetado {p:.4g} ({100*(med/p-1):+.1f} %)")

    raiz = Path(__file__).resolve().parent.parent
    saida = raiz / "dados" / "bode_medido.dat"
    with open(saida, "w") as fp:
        fp.write("f vin vo g gdb\n")
        for fi, vi, voi, gi, gdi in zip(f, vin, vo, g, gdb):
            fp.write(f"{fi:g} {vi:.4f} {voi:.4f} {gi:.4f} {gdi:.3f}\n")
    print(f"\nArquivo gerado: {saida}")


if __name__ == "__main__":
    main()

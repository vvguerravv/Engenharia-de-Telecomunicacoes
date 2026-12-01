"""Memorial de cálculo, Parte 2 (regulador série básico). Projeto do Grupo C, Eletrônica I.

Componentes: LM741 como amplificador de erro (U3), transistor NPN de média potência (Q1)
e zener de 12 V / 1 W (DZ, indicado pelo professor), com os parâmetros adotados no memorial.
Inclui a análise de estabilidade do laço (margem de fase) em função de C4 e da sua ESR.

Uso:
    python3 parte2_regulador.py
"""
import numpy as np

VO = 18.0
VT = 0.025

# Requisitos (Parte 1, passo 10)
I_AMP_PICO = 10.9e-3       # consumo de pico do amplificador no pior caso
I_CARGA = 20e-3            # corrente de projeto (com margem)

# LM741C (TI SNOSC25D)
V_741_MAX = 36.0           # +-18 V absoluto
V_SAT_741 = 3.0            # folga de saída até o trilho, pior caso (RL >= 10 k)
IQ_741 = 2.8e-3            # corrente quiescente máxima
ISC_741 = 25e-3            # corrente de curto típica
A0, GBW, P2 = 2e5, 1e6, 3e6
RO_741 = 75.0

# Q1: NPN de média potência (parâmetros adotados)
HFE_MIN = 25               # IC = 5 mA, VCE = 2 V
VBE = 0.7
RTH_JA, RTH_JC, TJ_MAX = 100.0, 10.0, 150.0
PTOT_25 = 1.25

# DZ: zener 12 V / 1 W (parâmetros adotados)
VZ_NOM, VZ_MIN, VZ_MAX = 12.0, 11.4, 12.6
IZ_TEST = 10e-3            # corrente de operação escolhida (IZT de catálogo: 21 mA)
RDIF_MAX = 20.0            # estimada em 10 mA (<= 9 ohm em 21 mA)
PZ_MAX = 1.0

# Escolhas
VRB_MAX = 1.3              # orçamento de queda em RB
VNR_MAX = 30.0
VNR_NOM = 25.0
RZ = 1.1e3
R6, P1, R7 = 4.7e3, 2e3, 10e3
RB = 1.5e3
TA = 40.0


def main():
    rt = R6 + P1 + R7
    i_div = VO / rt
    ie_max = I_CARGA + i_div

    print("== Passo 1: requisitos")
    print(f"Vo = {VO} V, I_carga = {I_CARGA*1e3:.0f} mA, I_div = {i_div*1e3:.2f} mA, IE_max = {ie_max*1e3:.2f} mA")

    print("== Passo 2: Vnr")
    vnr_min = VO + VBE + VRB_MAX + V_SAT_741
    print(f"Vnr_min = {VO} + {VBE} + {VRB_MAX} + {V_SAT_741} = {vnr_min:.2f} V -> 23 V")
    print(f"margem até o limite do 741: {V_741_MAX - VNR_MAX:.1f} V ({100*(V_741_MAX-VNR_MAX)/V_741_MAX:.0f} %)")
    i_in = ie_max + (23 - VZ_NOM) / RZ + IQ_741
    c3 = i_in / (120 * 1.0)
    print(f"I_entrada = {i_in*1e3:.1f} mA, C3 >= {c3*1e6:.0f} uF (1 Vpp em 120 Hz)")

    print("== Passo 3: zener e RZ")
    print(f"RZ calc = {(23 - VZ_NOM)/IZ_TEST/1e3:.2f} k")
    for vnr in (23, VNR_NOM, VNR_MAX):
        for vz in (VZ_MIN, VZ_NOM, VZ_MAX):
            print(f"  Vnr={vnr} Vz={vz}: IZ = {(vnr-vz)/RZ*1e3:.2f} mA")
    print(f"P_RZ max = {(VNR_MAX-VZ_MIN)**2/RZ*1e3:.0f} mW, P_Z max = {max(v*(VNR_MAX-v)/RZ for v in (VZ_MIN,VZ_MAX))*1e3:.0f} mW")
    print(f"IZ max permitido = {PZ_MAX/VZ_MAX*1e3:.0f} mA")

    print("== Passo 4: divisor")
    print(f"Rt = {rt/1e3:.1f} k, k_min = {R7/rt:.4f}, k_max = {(R7+P1)/rt:.4f}, k necessário {VZ_MIN/VO:.4f} a {VZ_MAX/VO:.4f}")
    for vz in (VZ_MIN, VZ_NOM, VZ_MAX):
        print(f"  Vz={vz}: Vo de {vz*rt/(R7+P1):.2f} V a {vz*rt/R7:.2f} V")
    x = (VZ_NOM / VO * rt - R7) / P1
    print(f"posição do cursor para 18 V (Vz nominal) = {100*x:.1f} %")
    # pior caso com tolerâncias (resistores 1 %, trimpot 10 %)
    kmin_w = R7*1.01 / (R6*0.99 + P1*0.9 + R7*1.01)
    kmax_w = (R7*0.99 + P1*0.9) / (R6*1.01 + P1*0.9 + R7*0.99)
    print(f"pior caso: k_min = {kmin_w:.4f} (<= {VZ_MIN/VO:.4f}), k_max = {kmax_w:.4f} (>= {VZ_MAX/VO:.4f})")
    for nome, r in (("R6", R6), ("P1", P1), ("R7", R7)):
        print(f"  P({nome}) = {i_div**2*r*1e3:.1f} mW")

    print("== Passo 5: Q1")
    vce_max = VNR_MAX - VO
    pq1 = vce_max * ie_max
    tj = TA + RTH_JA * pq1
    pd_40 = PTOT_25 * (TJ_MAX - TA) / (TJ_MAX - 25)
    print(f"IC_max = {ie_max*1e3:.2f} mA, VCE_max = {vce_max:.0f} V (até {VNR_MAX:.0f} V na partida), P_Q1 = {pq1*1e3:.0f} mW")
    print(f"Tj sem dissipador = {tj:.1f} C, P permitida a {TA:.0f} C = {pd_40:.2f} W")
    print(f"theta_SA necessário = {(TJ_MAX-TA)/pq1 - RTH_JC - 1:.0f} C/W")
    for ilim in (45e-3, 50e-3):
        iq1 = ilim - (VNR_MAX - VZ_MIN) / RZ - IQ_741
        p = VNR_MAX * iq1
        print(f"  curto com limite {ilim*1e3:.0f} mA e Vnr mantido: I_Q1 = {iq1*1e3:.1f} mA, P = {p:.2f} W, Tj = {TA+RTH_JA*p:.0f} C")
    i_in_max = ie_max + (VNR_MAX - VZ_MIN) / RZ + IQ_741
    print(f"I_entrada máxima = {i_in_max*1e3:.1f} mA")

    print("== Passo 6: excitação")
    ib = ie_max / (HFE_MIN + 1)
    print(f"IB_max = {ib*1e3:.3f} mA ({100*ib/ISC_741:.1f} % de 25 mA)")
    print(f"RB <= {VRB_MAX/ib/1e3:.2f} k (queda), RB >= {(VNR_MAX-1-VBE)/ISC_741/1e3:.2f} k (falha abaixo de 25 mA)")
    print(f"RB = {RB/1e3} k: queda {ib*RB:.2f} V, corrente de falha {(VNR_MAX-1-VBE)/RB*1e3:.1f} mA")
    v3 = VO + VBE + ib * RB
    print(f"saída de U3 = {v3:.2f} V, Vnr necessário = {v3+V_SAT_741:.2f} V")
    p3 = VNR_MAX * IQ_741 + (VNR_MAX - v3) * ib
    print(f"P(U3) = {p3*1e3:.0f} mW, Tj = {TA+100*p3:.0f} C")

    print("== Regulação esperada")
    x18 = (VZ_NOM / VO * rt - R7) / P1
    k = (R7 + x18 * P1) / rt
    dvo_line = RDIF_MAX / (RZ + RDIF_MAX) / k
    svrr = 10 ** (-77 / 20)
    print(f"dVo/dVnr (zener) = {dvo_line:.4f}, (SVRR) = {svrr/k:.5f}")
    tot = (dvo_line + svrr / k) * (VNR_MAX - 23)
    print(f"variação de Vo de 23 V a 30 V = {tot*1e3:.0f} mV ({100*tot/VO:.2f} %)")
    print(f"ondulação de 1 Vpp -> {(dvo_line+svrr/k)*1e3:.1f} mVpp na saída")
    t0 = A0 * k
    zo = (RB + RO_741) / (HFE_MIN + 1) + VT / ie_max
    print(f"ganho de malha CC = {t0:.0f}, Zout aberta = {zo:.1f} ohm, fechada = {zo/t0*1e3:.2f} mohm")

    print("== Estabilidade (margem de fase)")
    loads = {"vazio": None, "10,9 mA": VO / I_AMP_PICO, "20 mA": VO / I_CARGA}
    for c4 in (0, 10e-6, 47e-6, 100e-6):
        for esr in ((0.05,) if c4 == 0 else (0.1, 0.5, 1.0, 2.0)):
            piores = []
            for beta in (25, 100, 250):
                for rl in loads.values():
                    ie = i_div + (VO / rl if rl else 0)
                    piores.append(margem(c4, esr, rl, ie, beta, rt, k))
            print(f"C4 = {c4*1e6:5.0f} uF, ESR = {esr:4.2f} ohm: margem mínima = {min(piores):5.1f} graus")


def margem(c4, esr, rl, ie, beta, rt, k, cdec=200e-9):
    f = np.logspace(0, 8, 40000)
    s = 2j * np.pi * f
    a = A0 / ((1 + s * A0 / (2 * np.pi * GBW)) * (1 + s / (2 * np.pi * P2)))
    rpi = beta * VT / ie
    y = 1 / rt + s * cdec
    if rl:
        y = y + 1 / rl
    if c4:
        y = y + 1 / (esr + 1 / (s * c4))
    zl = 1 / y
    hf = (beta + 1) * zl / (RO_741 + RB + rpi + (beta + 1) * zl)
    t = a * k * hf
    i = np.where(abs(t) < 1)[0][0]
    return 180 + np.degrees(np.unwrap(np.angle(t)))[i]


if __name__ == "__main__":
    main()

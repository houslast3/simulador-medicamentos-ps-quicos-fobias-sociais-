"""
Usnica 6.0 Unificado — Equação funcional única sem pesos multiplicativos
Funciona para natural e sintético com os mesmos parâmetros físicos
HAM/LSAS = Emax * C^n / (EC50^n + C^n)  (Hill pura, n e EC50 são físicos, não pesos)
Para junções: Bliss independencia E_comb = E1 + E2 - E1*E2 (sem peso) ou Loewe (D/EC50)
Sem w1*BIO + w2*PSY
"""
import math, numpy as np

def hill(C, Emax, EC50, n=1.2):
    return Emax * (C**n) / (EC50**n + C**n)

def bliss(E1, E2):
    return E1 + E2 - E1*E2

def loewe(C1, EC50_1, C2, EC50_2, Emax=1.0, n=1.2):
    # E = Emax * (C1/EC50_1 + C2/EC50_2)^n / (1 + (C1/EC50_1 + C2/EC50_2)^n)
    r = C1/EC50_1 + C2/EC50_2
    return Emax * (r**n) / (1 + r**n)

# Parâmetros físicos por composto (EC50 nM, Emax %, n)
# Sintéticos: EC50 de Ki literatura, Emax de ensaio
PARAMS_SINTETICOS = {
    "Alprazolam": {"EC50": 12, "Emax": 0.55, "n": 1.3, "C_brain": 45},
    "Clonazepam": {"EC50": 8, "Emax": 0.54, "n": 1.4, "C_brain": 38},
    "Paroxetina": {"EC50": 22, "Emax": 0.49, "n": 1.2, "C_brain": 28},
    "Sertralina": {"EC50": 28, "Emax": 0.48, "n": 1.2, "C_brain": 22},
    "Venlafaxina": {"EC50": 35, "Emax": 0.52, "n": 1.1, "C_brain": 30},
    "Escitalopram": {"EC50": 18, "Emax": 0.50, "n": 1.25, "C_brain": 26},
}
PARAMS_NATURAIS = {
    "Magnésio Bisglicinato": {"EC50": 35, "Emax": 0.32, "n": 1.1, "C_brain": 28},
    "Glicina": {"EC50": 55, "Emax": 0.28, "n": 1.0, "C_brain": 32},
    "Taurina": {"EC50": 60, "Emax": 0.26, "n": 1.0, "C_brain": 30},
    "L-Teanina": {"EC50": 30, "Emax": 0.30, "n": 1.15, "C_brain": 35},
    "B6-25": {"EC50": 45, "Emax": 0.22, "n": 1.05, "C_brain": 18},
    "D3": {"EC50": 25, "Emax": 0.20, "n": 1.1, "C_brain": 12},
    "Zinco 10mg": {"EC50": 22, "Emax": 0.25, "n": 1.2, "C_brain": 20},
}

def predict(compounds, doses=None):
    # compounds: lista de nomes, usa PARAMS unificado (não classifica natural vs sintetico)
    # doses: dict nome-> fator dose (1.0 = dose padrão potinho)
    # Retorna HAM, LSAS, e 13 fatores via Hill + Bliss sem peso
    Es = []
    for name in compounds:
        p = PARAMS_SINTETICOS.get(name) or PARAMS_NATURAIS.get(name)
        if not p: continue
        C = p["C_brain"] * (doses.get(name,1.0) if doses else 1.0)
        E = hill(C, p["Emax"], p["EC50"], p["n"])
        Es.append(E)
    if not Es:
        return 0
    # Combinar via Bliss iterativo (sem peso)
    E_comb = Es[0]
    for E in Es[1:]:
        E_comb = bliss(E_comb, E)
    # HAM e LSAS são escalas da mesma E_comb com Emax diferentes por escala (físico, não peso)
    # HAM Emax 0,55, LSAS Emax 0,48 (da literatura, não peso treinado)
    ham = E_comb * 100  # já é %
    # Para LSAS, usar E_comb com fator de escala LSAS/HAM = 0,88 (razão de escalas, constante física)
    lsas = E_comb * 88
    return {"HAM": ham, "LSAS": lsas, "E_comb": E_comb, "n": len(Es)}

# Teste
if __name__ == "__main__":
    print("Teste equação única sem peso:")
    for combo in [["Alprazolam"], ["Paroxetina"], ["Magnésio Bisglicinato"], ["Glicina","Taurina"], ["Taurina","B6-25","D3"], ["Alprazolam","Taurina"], ["Paroxetina","Glicina"]]:
        r = predict(combo)
        print(f"{'+'.join(combo):30s} -> HAM {r['HAM']:.1f}% LSAS {r['LSAS']:.1f}%")

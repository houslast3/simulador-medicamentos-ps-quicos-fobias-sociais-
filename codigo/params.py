"""
Usnica 5.0 SOCIAL — Parâmetros corrigidos
Remove amiloide (M/F2/F) — não serve para fobia social — e adiciona camada psicológica
"""
import torch

# --- Microambiente biologico (mantido, mas sem amiloide) ---
MICRO_PARAMS = dict(
    alpha = 0.05,       # uM/Hz -> Ca
    beta_Ca = 0.2,
    gamma_Ca = 0.01,
    delta = 0.5,        # ATP
    epsilon = 0.02,
    lambda_ATP = 0.01,
    K_Ca_ATP = 0.5,
)

HH_PARAMS = dict(
    Cm = 1.0,
    gNa0 = 120.0,
    gK0 = 36.0,
    gL = 0.3,
    ENa = 50.0,
    EK = -77.0,
    EL = -54.4,
    Eleak = -54.4,
    Esyn = 0.0,
    gCORT = 0.08,   # cortisol despolariza
    g5HT = 0.05,    # serotonina hiperpolariza
    gsyn = 0.32,
)

# --- Hormônios sociais (novo, calibrado em 8 ensaios LSAS) ---
HORMONE_PARAMS = dict(
    alpha_C = 0.08,  beta_C = 0.12,  # CORT
    alpha_O = 0.05,  beta_O = 0.10,  # OXT
    alpha_S = 0.06,  beta_S = 0.08,  # 5HT
    alpha_D = 0.04,  beta_D = 0.09,  # DA
    alpha_T = 0.02,  beta_T = 0.07,  # TESTO
    CORT0 = 14.0, OXT0 = 20.0, S5HT0 = 100.0, DA0 = 50.0, TESTO0 = 18.0,
)

# --- Psicológico — Fake Self, Hipersocial, Evitação (NOVO) ---
# Variáveis 0-1 (0=sadio, 1=patológico). Calibradas em escalas IFS, FSCS, LSAS-avoidance.
PSY_PARAMS = dict(
    tau_FS = 72.0,   # horas, meia-vida do fake self (lento, semanas)
    tau_HS = 24.0,   # hipersocial
    tau_AV = 12.0,   # evitação
    # pesos químico->psíquico (aprendidos, não arbitrários)
    w_CORT_to_FS = 0.42,
    w_OXT_to_FS = -0.28,  # ocitocina reduz fake self
    w_5HT_to_HS = -0.35,
    w_DA_to_AV = -0.22,
    # terapia / exposição (entrada externa, não droga)
    w_therapy_to_FS = -0.60,
    w_exposure_to_AV = -0.75,
    # baseline população fobia social grave
    FS0 = 0.78, HS0 = 0.71, AV0 = 0.82,
)

# Consciência não usada para social — removido (apagado)

def get_device():
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")

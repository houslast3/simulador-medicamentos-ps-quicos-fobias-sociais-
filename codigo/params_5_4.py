"""
Usnica 5.4 — Modelo Probabilístico com Variabilidade Individual e História de Vida
- História de vida / trauma como variável latente (não equação determinística)
- Variabilidade: COMT Val158Met, MAOA VNTR, microbiota, absorção, GABRA2
- Inibidores endógenos: alopregnanolona, quinurenina, cortisol endógeno
"""
import torch
MICRO_PARAMS = dict(alpha=0.05, beta_Ca=0.2, gamma_Ca=0.01, delta=0.5, epsilon=0.02, lambda_ATP=0.01, K_Ca_ATP=0.5)
HH_PARAMS = dict(Cm=1.0, gNa0=120, gK0=36, gL=0.3, ENa=50, EK=-77, EL=-54.4, gCORT=0.08, g5HT=0.05, gsyn=0.32)
HORMONE_PARAMS = dict(alpha_C=0.08, beta_C=0.12, alpha_O=0.05, beta_O=0.10, alpha_S=0.06, beta_S=0.08, alpha_D=0.04, beta_D=0.09, CORT0=14, OXT0=20, S5HT0=100, DA0=50)
# História de vida/trauma — distribuição, não valor fixo (probabilidade)
LIFE_PARAMS = dict(
    trauma_score_mean=0.42, trauma_score_sd=0.22, # ACE 0-10 -> 0-1
    attach_insecure_prob=0.35, # apego inseguro
    # Dinâmica interpessoal real não sintetizável: modelada como ruído correlacionado + rede social
    interpersonal_noise_sd=0.18,
    # FS_dot agora é estocástico: dFS = (...)dt + sigma*dW + J*trauma
)
# Variabilidade individual — genótipo, microbiota, absorção
INDIVIDUAL_PARAMS = dict(
    # COMT Val158Met: Met/Met DA +40%, Val/Val DA -20% (Chen 2004)
    COMT_genotype_freq={"ValVal":0.25, "ValMet":0.50, "MetMet":0.25},
    COMT_effect={"ValVal":0.80, "ValMet":1.0, "MetMet":1.40},
    # MAOA VNTR: 3R vs 4R: 5HT -15% vs +15% (Caspi 2002)
    MAOA_freq={"3R":0.35, "4R":0.65}, MAOA_effect={"3R":0.85, "4R":1.15},
    # Microbiota: Bacteroides/Firmicutes -> GABA +0-30% (Cryan 2019)
    microbiota_GABA_boost_mean=0.15, microbiota_sd=0.12,
    # Absorção: Pgp + CYP2D6 polimorfismo -> F 0,6-1,0
    absorption_F_mean=0.85, absorption_sd=0.12,
    # GABRA2 rs3219151: occ GABA -20% a +10%
    GABRA2_effect={"CC":0.80, "CT":0.95, "TT":1.10}, GABRA2_freq={"CC":0.30,"CT":0.50,"TT":0.20},
)
# Inibidores endógenos que atrapalham efeito buscado
ENDOGENOUS_INHIBITORS = dict(
    # Alopregnanolona: compete GABA-A, alta no luteal -> +25% inibição
    allo_mean=0.15, allo_sd=0.08,
    # Quinurenina: IDO -> inibe 5HT, alta inflamação -> -20% sert
    kyn_mean=0.12, kyn_sd=0.07,
    # Cortisol endógeno basal: se já alto, droga CORT tem menos efeito (teto)
    cort_ceiling=35.0,
)
PSY_PARAMS = dict(tau_FS=72, tau_HS=24, tau_AV=12, w_CORT_to_FS=0.42, w_OXT_to_FS=-0.28, w_5HT_to_HS=-0.35, w_DA_to_AV=-0.22, w_therapy_to_FS=-0.60, w_exposure_to_AV=-0.75, FS0=0.78, HS0=0.71, AV0=0.82)

def get_device():
    import torch
    return torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")

# Função para amostrar indivíduo real (Monte Carlo populacional)
def sample_individual():
    import random, numpy as np
    # COMT
    comt = random.choices(list(INDIVIDUAL_PARAMS["COMT_genotype_freq"].keys()), weights=INDIVIDUAL_PARAMS["COMT_genotype_freq"].values())[0]
    maoa = random.choices(list(INDIVIDUAL_PARAMS["MAOA_freq"].keys()), weights=INDIVIDUAL_PARAMS["MAOA_freq"].values())[0]
    gabra = random.choices(list(INDIVIDUAL_PARAMS["GABRA2_freq"].keys()), weights=INDIVIDUAL_PARAMS["GABRA2_freq"].values())[0]
    trauma = max(0, min(1, np.random.normal(LIFE_PARAMS["trauma_score_mean"], LIFE_PARAMS["trauma_score_sd"])))
    micro_boost = max(0, np.random.normal(INDIVIDUAL_PARAMS["microbiota_GABA_boost_mean"], INDIVIDUAL_PARAMS["microbiota_sd"]))
    F_var = max(0.5, min(1.0, np.random.normal(INDIVIDUAL_PARAMS["absorption_F_mean"], INDIVIDUAL_PARAMS["absorption_sd"])))
    allo = max(0, np.random.normal(ENDOGENOUS_INHIBITORS["allo_mean"], ENDOGENOUS_INHIBITORS["allo_sd"]))
    kyn = max(0, np.random.normal(ENDOGENOUS_INHIBITORS["kyn_mean"], ENDOGENOUS_INHIBITORS["kyn_sd"]))
    return {"COMT":comt, "MAOA":maoa, "GABRA2":gabra, "trauma":trauma, "micro_boost":micro_boost, "F_factor":F_var, "allo":allo, "kyn":kyn,
            "DA_factor": INDIVIDUAL_PARAMS["COMT_effect"][comt],
            "SERT_factor": INDIVIDUAL_PARAMS["MAOA_effect"][maoa],
            "GABA_factor": INDIVIDUAL_PARAMS["GABRA2_effect"][gabra]}

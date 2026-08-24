"""
Interface de medicamentos - Modula parâmetros do Usnica 4.1
Permite testar qualquer formulação química via fatores Hill / IC50
"""
from dataclasses import dataclass, field
from typing import Optional, Dict
import torch

@dataclass
class DrugProfile:
    """
    Perfil farmacológico. Cada fator multiplica o parâmetro basal.
    <1 inibe, >1 potencializa. Use Hill se dose-dependente.
    Ex: donepezil reduz gAbeta, anti-amiloide reduz k_n, k2
    """
    name: str = "custom"
    # Agregação
    k_n_factor: float = 1.0
    k_plus_factor: float = 1.0
    k2_factor: float = 1.0
    kdeg_factor: float = 1.0
    kbreak_factor: float = 1.0
    # Neurotox / eletrofisio
    gAbeta_factor: float = 1.0
    gsyn_factor: float = 1.0
    gNa_factor: float = 1.0
    gK_factor: float = 1.0
    # Metabólico
    ATP_boost_mM: float = 0.0      # aumento basal ATP
    Ca_block_factor: float = 1.0   # <1 bloqueia influxo Ca
    # Sinapses extras
    extra: Dict[str, float] = field(default_factory=dict)

    # Opcional: curva dose-resposta Hill
    dose_uM: Optional[float] = None
    hill_params: Optional[Dict[str, tuple]] = None 
    # ex: {"k_n": (Emax=0.9, EC50=0.5, n=1.2)}

    def hill_factor(self, base_factor: float, target: str) -> float:
        if self.hill_params and target in self.hill_params and self.dose_uM is not None:
            Emax, EC50, n = self.hill_params[target]
            # inibição: fator = 1 - Emax * C^n/(EC50^n + C^n)
            C = self.dose_uM
            eff = Emax * (C**n) / (EC50**n + C**n)
            return 1.0 - eff  # para inibição; para ativação use 1+eff
        return base_factor

    def effective(self) -> Dict[str, float]:
        return {
            "k_n": self.hill_factor(self.k_n_factor, "k_n"),
            "k_plus": self.hill_factor(self.k_plus_factor, "k_plus"),
            "k2": self.hill_factor(self.k2_factor, "k2"),
            "kdeg": self.hill_factor(self.kdeg_factor, "kdeg"),
            "kbreak": self.hill_factor(self.kbreak_factor, "kbreak"),
            "gAbeta": self.hill_factor(self.gAbeta_factor, "gAbeta"),
            "gsyn": self.gsyn_factor,
        }

# Perfis pré-calibrados (literatura)
PRESETS: Dict[str, DrugProfile] = {
    "anti_abeta_anticorpo": DrugProfile(name="anti-Aβ mAb (aducanumab-like)",
        k_n_factor=0.3, k2_factor=0.25, kdeg_factor=2.0, gAbeta_factor=0.6),
    "donepezil": DrugProfile(name="Donepezil (AchE inh)",
        gAbeta_factor=0.85, gsyn_factor=1.15, ATP_boost_mM=0.1),
    "memantina": DrugProfile(name="Memantina (NMDA antag)",
        Ca_block_factor=0.7, gAbeta_factor=0.8),
    "verubecestat_BACE": DrugProfile(name="Verubecestat (BACE inh)",
        k_n_factor=0.4, k_plus_factor=0.6, k2_factor=0.4),
    "placebo": DrugProfile(name="Placebo"),
}

def apply_drug(base_params: dict, drug: DrugProfile) -> dict:
    """Retorna cópia dos parâmetros modulados pelo fármaco"""
    eff = drug.effective()
    p = base_params.copy()
    p["k_n0"] *= eff["k_n"]
    p["k_plus0"] *= eff["k_plus"]
    p["k20"] *= eff["k2"]
    p["k_deg0"] *= eff["kdeg"]
    p["k_break"] *= eff["kbreak"]
    # HH será aplicado no engine via multiplicadores diretos
    return p

def describe_drug(drug: DrugProfile) -> str:
    eff = drug.effective()
    lines = [f"Droga: {drug.name}"]
    for k,v in eff.items():
        lines.append(f"  {k}: x{v:.3f}")
    if drug.ATP_boost_mM: lines.append(f"  ATP boost: +{drug.ATP_boost_mM} mM")
    if drug.Ca_block_factor!=1: lines.append(f"  Ca block: x{drug.Ca_block_factor}")
    return "\n".join(lines)

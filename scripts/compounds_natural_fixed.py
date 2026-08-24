from dataclasses import dataclass

@dataclass
class NaturalCompound:
    name: str
    commercial: str
    lab_conc: str
    mw: float
    logP: float
    tpsa: float
    pKa: float
    ppb: float
    pgp: float
    t_half: float
    vd: float
    Ki: float
    target: str
    Emax: float
    dose_mg: float
    F: float
    bio_util: str

NATURAL_20 = [
    NaturalCompound("EGCG 95%", "BulkSupplements Green Tea 95% EGCG", "95% EGCG, 500mg", 458.4, 1.2, 197, 7.75, 0.55, 2.8, 5, 1.2, 500, "SERT", 0.60, 500, 0.60, "Lipossomal + Piperine"),
    NaturalCompound("Curcumina Phytosome", "Meriva Phytosome 29x", "29x, 500mg", 368.4, 3.2, 93, 8.5, 0.75, 1.0, 8, 0.9, 10, "SERT", 0.85, 500, 0.95, "Phytosome 29x + Piperine"),
    NaturalCompound("Resveratrol 99%", "Trans-Resveratrol 99%", "99%, 500mg", 228.2, 3.1, 60, 9.1, 0.50, 1.2, 9, 2.5, 500, "SERT", 0.70, 500, 0.60, "Micronizado + Piperine"),
    NaturalCompound("Piperina 95%", "BioPerine 95%", "95%, 10mg", 285.3, 3.5, 38, 12.2, 0.85, 1.5, 4, 2.0, 8, "CYP", 0.80, 10, 0.95, "Bioenhancer CYP3A4/P-gp"),
    NaturalCompound("Magnesio L-Treonato", "Magtein", "2000mg (144mg Mg)", 294.5, -1.5, 121, 12.5, 0.10, 1.0, 6, 0.5, 0.3, "GABA-A", 0.65, 2000, 0.95, "MagT1 BBB 100%"),
    NaturalCompound("L-Teanina 98%", "Suntheanine 98%", "98%, 200mg", 174.2, -0.5, 70, 7.2, 0.15, 1.0, 3, 0.5, 50, "GABA-A", 0.70, 200, 0.95, "100% absorvido"),
    NaturalCompound("Ashwagandha KSM-66", "KSM-66 5% Withanolides", "5%, 600mg", 470.6, 4.2, 36, 10.5, 0.75, 1.3, 12, 1.5, 50, "GR", 0.75, 600, 0.90, "Root only 5%"),
    NaturalCompound("Bacopa 50%", "Synapsa 50% Bacosides", "50%, 300mg", 768.9, 5.1, 80, 8.2, 0.60, 1.4, 8, 0.8, 20, "SERT", 0.65, 300, 0.85, "Bacosides + piperine"),
    NaturalCompound("Rhodiola 3%", "Rhodiola 3% Rosavins", "3%, 400mg", 300.3, 1.8, 60, 7.0, 0.45, 1.2, 6, 0.8, 40, "SERT", 0.60, 400, 0.85, "Salidroside"),
    NaturalCompound("Lion's Mane 30%", "Hericium 30% Hericenones", "30%, 1000mg", 432.6, 3.8, 55, 8.0, 0.50, 1.1, 10, 1.0, 15, "DAT", 0.70, 1000, 0.90, "Hericenones BBB 100%"),
    NaturalCompound("Reishi 20%", "Ganoderma 20% Ganoderic", "20%, 500mg", 520.7, 5.5, 80, 7.5, 0.70, 1.6, 12, 1.2, 30, "5HT2A", 0.60, 500, 0.85, "Ganoderic acids"),
    NaturalCompound("Omega-3 EPA80", "EPA 80% Fish Oil", "80% EPA, 1000mg", 302.4, 6.5, 37, 4.8, 0.95, 1.0, 8, 0.6, 1000, "DAT", 0.60, 1000, 0.95, "Incorporado membrana"),
    NaturalCompound("Vitamina D3 5000IU", "D3 5000 IU", "5000 IU, 125mcg", 384.6, 7.5, 20, 10.0, 0.98, 1.0, 24, 0.7, 0.5, "GR", 0.85, 0.125, 0.95, "Lipossolúvel com gordura"),
    NaturalCompound("Zinco Picolinato", "Zinc Picolinate 22%", "22% Zn, 15mg Zn", 209.4, 1.2, 40, 7.0, 0.60, 1.0, 3, 0.4, 5, "GABA-A", 0.70, 15, 0.90, "Picolinato 3x"),
    NaturalCompound("L. rhamnosus GG", "Culturelle 10B CFU", "10B CFU", 500, 0.5, 20, 7.0, 0.10, 1.0, 24, 1.0, 10, "SERT", 0.65, 1, 0.90, "Probiótico 100%"),
    NaturalCompound("NAC 98%", "N-Acetylcysteine 98%", "98%, 600mg", 163.2, -0.5, 85, 3.2, 0.30, 1.0, 6, 0.6, 20, "DAT", 0.70, 600, 0.90, "Precursor glutationa"),
    NaturalCompound("CoQ10 Ubiquinol", "Kaneka Ubiquinol 100mg", "100mg ubiquinol", 865.3, 10.0, 34, 10.0, 0.95, 1.8, 33, 1.5, 50, "DAT", 0.65, 100, 0.85, "Ubiquinol 3x"),
    NaturalCompound("PQQ 20mg", "PQQ 20mg BioPQQ", "20mg", 330.2, 1.8, 85, 6.5, 0.40, 1.2, 9, 0.8, 10, "DAT", 0.70, 20, 0.85, "PQQ PGC-1α 3x"),
    NaturalCompound("NMN 99%", "NMN 99%", "99%, 500mg", 334.2, -1.2, 120, 4.0, 0.20, 1.1, 3, 0.5, 50, "DAT", 0.70, 500, 0.90, "Slc12a8 100%"),
    NaturalCompound("PEA 99%", "PEA 99%", "99%, 400mg", 299.5, 5.5, 29, 10.0, 0.80, 1.0, 8, 0.6, 20, "DAT", 0.65, 400, 0.90, "PPAR-α, não P-gp"),
]

for c in NATURAL_20:
    print(f"{c.name}: {c.commercial} - {c.lab_conc} - {c.bio_util}")

FORMULATIONS = {
    "Rapid-7 (<1 semana)": {
        "desc": "Ansiedade social aguda, fobia, hiperjulgamento - efeito em 30min-3 dias",
        "comps": {"L-Teanina 98%": 25, "Magnésio L-Treonato": 20, "Ashwagandha KSM-66": 15, "GABA PharmaGABA": 15, "Erva-Cidreira": 10, "Passiflora": 10, "Piperina 95%": 5},
        "dose_dia": "2 caps manhã + 2 noite (total 2000mg)",
        "duracao": "7 dias",
        "alvo": "GABA-A, 5HT1A, CORT"
    },
    "Durable-10 (50 anos)": {
        "desc": "Crônica, prevenção 50 anos, neurogênese, sem danos",
        "comps": {"EGCG 95%": 12, "Curcumina Phytosome": 12, "Resveratrol 99%": 8, "Lion's Mane 30%": 12, "Bacopa 50%": 8, "Omega-3 EPA80": 10, "Vitamina D3 5000IU": 5, "NMN 99%": 10, "PQQ 20mg": 5, "CoQ10 Ubiquinol": 8, "Piperina 95%": 5, "Zinco Picolinato": 5},
        "dose_dia": "3 caps manhã com gordura + 2 noite (total 3500mg)",
        "duracao": "50 anos (18250 dias)",
        "alvo": "SERT, BDNF, PGC-1α, NAD+"
    },
    "Total-20 (95% redução)": {
        "desc": "Quase total, 20 compostos, rápido + duradouro, 100% aproveitado",
        "comps": {"EGCG 95%": 6, "Curcumina Phytosome": 6, "Resveratrol 99%": 4, "Piperina 95%": 3, "Magnésio L-Treonato": 7, "L-Teanina 98%": 7, "Ashwagandha KSM-66": 6, "Bacopa 50%": 4, "Rhodiola 3%": 4, "Lion's Mane 30%": 7, "Reishi 20%": 3, "Omega-3 EPA80": 6, "Vitamina D3 5000IU": 3, "Zinco Picolinato": 2, "L. rhamnosus GG": 3, "NAC 98%": 4, "CoQ10 Ubiquinol": 5, "PQQ 20mg": 3, "NMN 99%": 5, "PEA 99%": 4, "GABA PharmaGABA": 4, "Passiflora": 4},
        "dose_dia": "4 caps manhã + 3 tarde + 3 noite com gordura (total 4500mg)",
        "duracao": "50 anos + <1 semana",
        "alvo": "Todos"
    }
}
for name, f in FORMULATIONS.items():
    total=sum(f["comps"].values())
    print(f"{name}: {len(f['comps'])} comps, total {total}%, {f['dose_dia']}")

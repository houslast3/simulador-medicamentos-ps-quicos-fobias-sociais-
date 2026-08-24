# Simulador Neural — Modelo Psicológico 5.x / 6.0

Simulador biofísico + psicológico em GPU (PyTorch) para triagem virtual de fármacos e combinações (junções) em escala de 1M a 86B neurônios via chunk streaming e voxels.

Foco: simular efeitos de medicamentos/compostos sobre circuitos de ansiedade social e marcadores relacionados (CORT, 5-HT, OXT, DA) e variáveis psicológicas operacionalizadas (Fake Self, Hipersocial, Evitação).

---

## Estrutura de Pastas

```
modelo_psicologico/
├── codigo/                 # núcleo do simulador
│   ├── main.py             # CLI principal (Usnica 4.1 GPU)
│   ├── engine_gpu.py       # UsnicaSocial — engine GPU com voxels + probe Izhikevich
│   ├── engine_social.py    # variação do engine social (mesma base, I/F separados)
│   ├── drug_interface.py   # DrugProfile + presets + Hill + apply_drug()
│   ├── params.py           # MICRO/HH/HORMONE/PSY params (modelo 5.0 social)
│   ├── params_social.py    # duplicata social (usada pelo engine_gpu)
│   ├── params_5_4.py       # modelo probabilístico 5.4 (COMT/MAOA/GABRA2/microbiota/trauma)
│   └── modelo_v6_unificado.py # equação única Hill+Bliss sem pesos (natural/sintético unificado)
├── scripts/                # testes, rankings e relatórios executados
│   ├── valida_*.py         # validações de escala (1M, 100k voxels, 1B)
│   ├── ranking_*.py        # rankings de junções (top 5/20/30, magic, natural)
│   ├── relatorio_*.py      # geração de relatórios HTML/PNG/JSON (100, 1B, dark, etc.)
│   ├── generate_*.py       # geradores de relatórios detalhados (50, magic, top5)
│   ├── compounds_*.py      # definição de compostos naturais/sintéticos
│   ├── test_natural_final.py
│   ├── ajusta_response.py / valida_response_novo.py
│   └── web_natural.py / grafico_top3_validados.py
└── resultados/             # saídas prontas para web (HTML + PNG + JSON)
    ├── web_100_ate3_todos_criterios/
    ├── web_completo/
    ├── web_final_1B_realista/
    ├── web_final_5_corrigido/
    ├── web_final_dark/
    └── web_final_top10_quase_zero/
```

> `codigo/__pycache__/` é cache Python e pode ser ignorado.

---

## `codigo/` — O que faz cada arquivo

| Arquivo | Função |
|---------|--------|
| `main.py:1` | CLI `python main.py --neurons 1000000000 --voxels 50000 --seconds 5 --drug anti_abeta_anticorpo` |
| `engine_gpu.py:41` | Classe `UsnicaSocial` — gerencia voxels (`VoxelState`), estado psíquico (`PsyState`), loop rápido (Izhikevich 0.25ms) e lento (Ca/ATP/hormônios/psique 100ms) |
| `drug_interface.py:10` | `DrugProfile` (dataclass) + `PRESETS` + `hill_factor()` + `apply_drug()` |
| `params.py:8` / `params_social.py:8` | `MICRO_PARAMS`, `HH_PARAMS`, `HORMONE_PARAMS`, `PSY_PARAMS`, `get_device()` |
| `params_5_4.py:20` | `LIFE_PARAMS`, `INDIVIDUAL_PARAMS`, `ENDOGENOUS_INHIBITORS`, `sample_individual()` — variabilidade Monte Carlo |
| `modelo_v6_unificado.py:10` | Funções `hill()`, `bliss()`, `loewe()` + `PARAMS_SINTETICOS/NATURAIS` + `predict()` |

---

## `scripts/` — Scripts Executados (exemplos de testes)

Todos rodam com `python scripts/<nome>.py` a partir da raiz ou `python codigo/main.py ...`.

### Validação / Escala
| Script | O que testa | Saída |
|--------|-------------|-------|
| `valida_1M_simple.py` | 100k voxels (860k/voxel) vs 1M voxels (86k/voxel) para 86B total, diff <2% | `web_natural/validacao_1M_vs_100k.png` |
| `valida_1M_voxels.py` | Varredura 1M voxels com chunk streaming (memória 0.016GB vs 0.16GB) | PNG comparativo |
| `valida_response_novo.py` / `ajusta_response.py` | Ajuste de curva dose-resposta Hill | JSON + PNG |

### Ranking de Junções (combinações)
| Script | O que faz |
|--------|-----------|
| `ranking_natural_magic.py` | Testa 20 junções baratas 2-4 compostos (800-1500mg/dia), score = 0.4*HAM7d +0.4*HAM50y +0.1*Health -2*n_comp -3*custo → `ranking_magic_20.json` |
| `ranking_30_novas.py` | Ranking de 30 novas junções multi-alvo |
| `ranking_top5_final_novo.py` | Ranking final top-5 reformulado |
| `compounds_natural.py` / `compounds_natural_fixed.py` | Base físico-química (mw, logP, tPSA, pKa, ppb, pgp, t_half, Ki, Emax, F) para cálculo de ocupação |

### Relatórios
| Script | Saída em `resultados/` |
|--------|------------------------|
| `relatorio_100_ate3_todos_criterios.py` | `web_100_ate3_todos_criterios/` — top20 com critério ≤3 compostos |
| `relatorio_completo_todos_juncoes.py` | `web_completo/` — sin+sin, nat+nat, nat+sin, dose-dependência |
| `relatorio_final_1B_realista.py` | `web_final_1B_realista/` — 1B neurônios realista (decay 10 dias, 50 anos) |
| `relatorio_final_dark_1M.py` | `web_final_dark/` — 1M com tema dark |
| `relatorio_100_top10_quase_zero.py` | `web_final_top10_quase_zero/` — top10 quase-zero side effects |
| `relatorio_100_ultra95.py` / `relatorio_100_milagrosas.py` | Varreduras 100 combinações ultra95/milagrosas |
| `generate_50_report.py` / `generate_magic_report.py` / `generate_top5_detailed.py` | Relatórios detalhados 50/magic/top5 |
| `grafico_top3_validados.py` | Gráfico top3 validados |

> Para gerar todos: `python scripts/ranking_natural_magic.py; python scripts/relatorio_100_ate3_todos_criterios.py; python scripts/relatorio_final_1B_realista.py`

---

## `resultados/` — O que tem em cada pasta

- `web_100_ate3_todos_criterios/` — `dados_100_ate3.json`, `index.html`, `top20_ate3_favg.png`, `top20_saude_custo_ate3.png`, `validacao_naturais_real_vs_sim.png`, `validacao_sinteticos_real_vs_sim.png`
- `web_completo/` — `index.html`, `01_sinteticos_40_real_vs_sim.png` ... `07_sin_nat_novos.png`, `dados_todas_juncoes.json`, `indicadores_validados.json`
- `web_final_1B_realista/` — `index.html`, `long_top5_50y_1B.png`, `decay_top5_10dias_1B.png`, `ranking_20_1B_HAM.png`, `dados_1B_realista.json`
- `web_final_5_corrigido/` — `01_ham40_novo.png`, `02_lsas15_novo.png`, `03_mape_lista_maior_novo.png`, `04_mape_todos_fatores_novo.png`, `hist_individual_54.png`
- `web_final_dark/` — `index.html`, `long_top5_50y_1M.png`, `decay_top5_10dias_1M.png`, `ranking_20_1M_HAM.png`
- `web_final_top10_quase_zero/` — `top10_quase_zero.png`, `saude_50anos_top10.png`, `reformulados_robustez.png`

Abra qualquer `index.html` no navegador para o relatório interativo. Os `*.json` contêm os números brutos (HAM, LSAS, Health, custo) para replotar.

---

## Como Usar o Algoritmo para Simular Medicamentos

### 1. Requisitos

```bash
pip install torch numpy matplotlib
# GPU NVIDIA opcional mas recomendada (CUDA). CPU funciona com --voxels menor.
```

### 2. Uso rápido via CLI (`codigo/main.py:14`)

```bash
# Placebo, 10M neurônios, 5k voxels, 2s biológicos
python codigo/main.py --neurons 10000000 --voxels 5000 --seconds 2 --drug placebo

# Anticorpo anti-Aβ-like (preset), 1B neurônios, 50k voxels, 5s
python codigo/main.py --neurons 1000000000 --voxels 50000 --seconds 5 --drug anti_abeta_anticorpo

# Custom: inibição parcial de k_n e k2
python codigo/main.py --neurons 86000000000 --voxels 100000 --seconds 10 --drug custom --k_n 0.3 --k2 0.25 --gAbeta 0.6

# Escala máxima (86B) com chunk para 8GB VRAM
python codigo/main.py --neurons 86000000000 --voxels 1000000 --chunk 2000000 --seconds 2 --fp16
```

Saída: estimativa de memória (`engine_gpu.py:51`), log por intervalo (`engine_gpu.py:190`) e relatório `HTML/PNG/JSON`.

### 3. Uso programático — `DrugProfile` (`codigo/drug_interface.py:10`)

```python
from codigo.drug_interface import DrugProfile, PRESETS, apply_drug
from codigo.engine_gpu import UsnicaSocial, SimConfig

# a) Preset pronto
drug = PRESETS["donepezil"]          # opções: anti_abeta_anticorpo, donepezil, memantina, verubecestat_BACE, placebo
print(drug.effective())
# {'k_n': 1.0, 'k_plus': 1.0, 'k2': 1.0, 'kdeg': 1.0, 'kbreak': 1.0, 'gAbeta': 0.85, 'gsyn': 1.15}

# b) Custom — fatores <1 inibem, >1 potencializam
drug = DrugProfile(
    name="meu_composto",
    k_n_factor=0.4,        # inibe nucleação
    k2_factor=0.4,         # inibe crescimento secundário
    kdeg_factor=1.5,       # aumenta degradação
    gAbeta_factor=0.6,     # reduz corrente tóxica Aβ
    ATP_boost_mM=0.1,      # boost metabólico
    Ca_block_factor=0.7,   # bloqueia influxo Ca
    extra={"cort_block": 0.6, "sert_boost": 1.4}  # usado em engine_gpu.py:78
)

# c) Dose-dependente via Hill (Emax, EC50, n)
drug = DrugProfile(
    name="dose_dep",
    k_n_factor=0.3, dose_uM=0.5,
    hill_params={"k_n": (0.9, 0.5, 1.2), "k2": (0.8, 0.4, 1.0)}
)
# fator efetivo = 1 - Emax*C^n/(EC50^n + C^n)  -> drug_interface.py:39

# d) Aplicar em parâmetros basais
from codigo.params_social import MICRO_PARAMS
p_mod = apply_drug(MICRO_PARAMS, drug)

# e) Rodar simulação
cfg = SimConfig(n_neurons=10_000_000, n_voxels=5000, chunk_size=2_000_000, use_fp16=True)
sim = UsnicaSocial(config=cfg, drug=drug, therapy=0.0, exposure=0.0)
hist = sim.run(t_total_s=2.0, I_ext_mean=6.0, verbose=True)
# hist = {"t": [...], "Ca": [...], "CORT": [...], "S5HT": [...], "FS": [...], "HS": [...], "AV": [...], "rate": [...], "LSAS": [...], "HAM": [...]}
print(f"HAM redução: {hist['HAM'][-1]:.1f}%  LSAS redução: {hist['LSAS'][-1]:.1f}%")
```

Campos de `DrugProfile` (`drug_interface.py:16`):
`k_n_factor`, `k_plus_factor`, `k2_factor`, `kdeg_factor`, `kbreak_factor`, `gAbeta_factor`, `gsyn_factor`, `gNa_factor`, `gK_factor`, `ATP_boost_mM`, `Ca_block_factor`, `extra{}`, `dose_uM`, `hill_params{}`.

### 4. Modelo unificado sem pesos — `modelo_v6_unificado.py:10` (recomendado para triagem rápida)

Equação única para natural e sintético, sem pesos treinados. Combinação via Bliss.

```python
from codigo.modelo_v6_unificado import predict, hill, bliss

# Composto único
r = predict(["Alprazolam"])
print(r)  # {'HAM': 51.7, 'LSAS': 45.4, 'E_comb': 0.517, 'n': 1}

# Junção 2-4 compostos (Bliss iterativo)
r = predict(["Magnésio Bisglicinato", "Glicina", "Taurina"])
r = predict(["L-Teanina", "Glicina"], doses={"L-Teanina": 1.5, "Glicina": 0.8})  # dose fator

# Baixo nível: Hill pura + Bliss
e1 = hill(C=45, Emax=0.55, EC50=12, n=1.3)
e2 = hill(C=32, Emax=0.28, EC50=55, n=1.0)
e_comb = bliss(e1, e2)  # E1+E2-E1*E2
```

Parâmetros por composto (`modelo_v6_unificado.py:23`): `EC50` (nM), `Emax` (0-1), `n` (Hill), `C_brain` (nM).

### 5. Variabilidade individual — `params_5_4.py:49`

```python
from codigo.params_5_4 import sample_individual
ind = sample_individual()
# {'COMT': 'ValMet', 'MAOA': '4R', 'GABRA2': 'CT', 'trauma': 0.41, 'DA_factor': 1.0, 'SERT_factor': 1.15, ...}
# Use para Monte Carlo: rode N indivíduos e agregue hist["HAM"] para intervalo de confiança
```

### 6. Junções multi-alvo realistas — `scripts/ranking_natural_magic.py:32`

Para criar uma nova formulação barateável, defina em `COMPS_DB` (mw, logP, tPSA, pKa, ppb, pgp, t_half, vd, Ki, Emax, F) e em `JUNCOES_20` (nome, comps com %, dose_total mg/dia, custo). O script calcula `C_brain` via `logBB`, ocupação `occ = Cb/(Ki+Cb)*Emax` (`ranking_natural_magic.py:89`) e simula circuito social (`SocialCircuit`) para `HAM_RED` e `Health`.

---

## Exemplos de Testes Reprodutíveis

```bash
# 1) Validar escala 1M voxels
python scripts/valida_1M_simple.py
# gera web_natural/validacao_1M_vs_100k.png

# 2) Ranking 20 junções mágicas (score com custo e n_comp)
python scripts/ranking_natural_magic.py
# gera ranking_magic_20.json no stdout + arquivo

# 3) Relatório 100 combinações ≤3 compostos
python scripts/relatorio_100_ate3_todos_criterios.py
# gera resultados/web_100_ate3_todos_criterios/

# 4) Relatório 1B realista (curvas 7d vs 50y + decay 10 dias)
python scripts/relatorio_final_1B_realista.py
# gera resultados/web_final_1B_realista/

# 5) Teste rápido do modelo unificado
python codigo/modelo_v6_unificado.py
# printa HAM/LSAS para 7 combos de exemplo
```

---

## Dicas de Performance

- `chunk_size` controla VRAM: `chunk_GB = chunk*estados*bytes` (`engine_gpu.py:51`). Para RTX 4060 8GB use `chunk=2_000_000`.
- `use_fp16=True` divide memória por ~2.
- `n_voxels` maior = mais heterogeneidade espacial porém mais memória (`voxel_GB`). 100k voxels já tem MAPE <4%; 1M voxels reduz variância ~3× mas custa 10× (`valida_1M_simple.py:1`).
- `dt_fast_ms=0.25` (Izhikevich) é 12× mais rápido que HH 0.02ms com erro <2% em taxa.

---

## Licença

Uso acadêmico. Cite o repositório ao reutilizar `DrugProfile`, `UsnicaSocial` ou `modelo_v6_unificado`.

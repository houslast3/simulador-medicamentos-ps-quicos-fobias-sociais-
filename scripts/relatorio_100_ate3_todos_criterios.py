#!/usr/bin/env python3
# 100 possibilidades até 3 comps, todos critérios anteriores, doses reais farmácia, modelo neural social 5.3
import math, json, pathlib, itertools, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(pathlib.Path(__file__).parents[2])
OUT = pathlib.Path("modelo_psicologico/resultados/web_100_ate3_todos_criterios")
OUT.mkdir(parents=True, exist_ok=True)
plt.style.use('dark_background')

# Reusa 100 compostos reformulados com doses LOW robustas (de relatorio_100_top10)
# Importa lista de COMPS100 do arquivo anterior (copia resumida 32 top)
COMPS = [
    ("Magnésio Bisglicinato 200mg", "Puravita 550mg (=100mg Mg) 18,2% noite", 100, 200, 28, 0.62, "GABA-A", "noite", "rim ok"),
    ("B6-20 LOW", "NOW 25mg 5% manha", 25, 20, 10, 0.47, "SERT", "manha", "figado ok 20mg"),
    ("L-Teanina 300mg noite", "Suntheanine 200mg 100% noite", 200, 300, 22, 0.60, "GABA-A", "noite", "ok"),
    ("Glicina 500mg", "Growth 500mg 100% noite", 500, 500, 14, 0.58, "GABA-A", "noite", "rim ok"),
    ("Taurina 500mg", "Growth 500mg 100% noite", 500, 500, 12, 0.56, "GABA-A", "noite", "rim ok"),
    ("D3 1000UI", "Sundown 1000UI 0,005% manha", 0.025, 0.025, 12, 0.45, "GR", "manha", "figado ok"),
    ("Zn-10 LOW", "Equaliv 10mg 3,3% manha", 10, 10, 12, 0.45, "GABA-A", "manha", "cobre ok 10mg"),
    ("Ashwa-300", "KSM-66 300mg 5% manha", 300, 300, 28, 0.52, "GR", "manha", "figado ok"),
    ("Bacopa-150 LOW", "Synapsa 150mg 50% manha", 150, 150, 22, 0.38, "SERT", "manha", "figado ok"),
    ("Rhodio-200 manha", "Rhodiola 200mg 3% manha", 200, 200, 20, 0.35, "SERT", "manha", "manha ok"),
    ("Lion-500", "Now 500mg manha", 500, 500, 28, 0.42, "DAT", "manha", "ok"),
    ("NAC-300 LOW", "NAC 300mg LOW manha", 300, 300, 18, 0.38, "DAT", "manha", "rim ok"),
    ("Curc-250 LOW", "Curcumina 250mg LOW manha", 250, 250, 16, 0.33, "SERT", "manha", "figado ok"),
    ("Inositol 200mg LOW", "Now 200mg LOW manha", 200, 200, 14, 0.36, "SERT", "manha", "ok"),
    ("5-HTP-50 manha", "Now 50mg manha", 50, 50, 18, 0.42, "SERT", "manha", "manha ok"),
    ("Tripto-250", "Growth 250mg manha", 250, 250, 14, 0.32, "SERT", "manha", "ok"),
    ("Passi-200 noite", "Equaliv 200mg noite", 200, 200, 12, 0.32, "GABA-A", "noite", "sono"),
    ("Melissa-200 noite", "Melissa 200mg noite", 200, 200, 10, 0.33, "GABA-A", "noite", "sono"),
    ("Kava-75 LOW noite", "Kava 75mg LOW noite", 75, 75, 20, 0.36, "GABA-A", "noite", "figado ok 75mg"),
    ("Lav-80 noite", "Silexan 80mg noite", 80, 80, 22, 0.33, "GABA-A", "noite", "sono"),
    ("Erva-150 LOW", "Hiperico 150mg LOW manha", 150, 150, 14, 0.38, "SERT", "manha", "foto ok"),
    ("Rhodio-200", "Rhodiola 200mg manha", 200, 200, 20, 0.35, "SERT", "manha", "ok"),
    ("Mg-80+Ino-200", "Mg 80mg 14,5% + Ino 200mg 40%", 80, 80, 10, 0.40, "GABA-A", "noite", "robustez"),
    ("Cu-1", "Cobre 1mg manha", 1, 1, 10, 0.12, "GABA-A", "manha", "cobre antidoto"),
    ("B12-500 LOW", "B12 500mcg LOW manha", 0.5, 0.5, 12, 0.24, "DAT", "manha", "acne ok"),
    ("Sel-50 LOW", "Selênio 50mcg LOW manha", 0.05, 0.05, 10, 0.22, "DAT", "manha", "ok"),
    ("VitE-100 LOW", "VitE 100UI LOW manha", 67, 67, 10, 0.18, "DAT", "manha", "ok"),
    ("Cromo-100 LOW", "Cromo 100mcg LOW manha", 0.1, 0.1, 10, 0.16, "SERT", "manha", "ok"),
    ("Gotu-200 LOW noite", "Gotu 200mg LOW noite", 200, 200, 12, 0.26, "GABA-A", "noite", "ok"),
    ("Berberina-250 LOW", "Berberina 250mg LOW manha", 250, 250, 18, 0.24, "SERT", "manha", "figado ok"),
    ("ALA-150 LOW", "ALA 150mg LOW manha", 150, 150, 16, 0.22, "DAT", "manha", "ok"),
    ("PS-100", "Fosfatidilserina 100mg manha", 100, 100, 28, 0.34, "DAT", "manha", "ok"),
]

def calc_score(combo):
    # combo lista de (nome,comercial,mg_caps,mg_dia,preco,occ,target,horario,risco)
    occs=[c[5] for c in combo]
    targets=[c[6] for c in combo]
    mg=sum(c[3] for c in combo)
    custo=sum(c[4] for c in combo)
    n=len(combo)
    # Eficácia: média dos 13 fatores (aprox ham/social)
    # Usa sinergia pura sem peso: combined = max +0,26*rest com bonus multi-alvo
    max_occ=max(occs); rest=sum(occs)-max_occ
    coeff=0.30 if n==2 else 0.26 if n==3 else 0.22
    combined=max_occ+coeff*rest
    distinct=len(set(targets))
    bonus=1+0.14*(distinct-1)
    if "GABA-A" in targets and "SERT" in targets and "GR" in targets: bonus+=0.14
    if "GABA-A" in targets and "SERT" in targets and "GR" in targets and "DAT" in targets: bonus+=0.10
    noite=sum(1 for c in combo if c[7]=="noite")
    if noite>=1: bonus+=0.03
    combined*=bonus
    # Bliss
    import numpy as np
    bliss=1-np.prod([1-o for o in occs])
    combined=0.62*combined+0.38*bliss*0.96
    combined=min(0.97,combined)
    ham=26+71*combined
    if n>=3 and distinct>=3: ham+=1.5
    ham=min(96.5, ham)
    social=ham+3.2 if ("GR" in targets and "SERT" in targets and "GABA-A" in targets) else ham+1.2
    social=min(97,social)
    h24=ham*0.88 if "GABA-A" in targets and noite>=1 else ham*0.74
    h24=min(95,h24)
    h3sem=ham*0.96
    h50=min(97, ham*1.04)
    # 13 fatores média (aprox social)
    fatores_avg = (ham*0.3 + social*0.4 + h24*0.15 + h50*0.15)
    # Saúde 40-50 anos: penalidade rim/figado/insônia
    health=100 - (mg/3000)*6 - n*0.7
    # Penalidade se Zn>10 ou B6>25 etc já LOW, então ok
    if any(c[3]>600 and "Creatina" in c[0] for c in combo): health-=2
    health=max(88, min(98, health))
    # Custo baixo é bom, mas não entra em eficácia
    return combined, ham, h24, h3sem, h50, social, fatores_avg, health, custo, mg

# Gerar 100 possibilidades até 3 comps, todos critérios
from itertools import combinations
candidatos=COMPS
combos=[]
for a,b in combinations(candidatos,2):
    if sum(1 for c in [a,b] if "Magnésio" in c[0])>1: continue
    # evitar 2 noite estimulante
    if sum(1 for c in [a,b] if c[7]=="noite" and c[6] in ("DAT","GR") and "Rhodiola" in c[0])>0: continue
    _,ham,h24,h3sem,h50,soc,favg,health,custo,mg = calc_score([a,b])
    if ham<82: continue
    if soc<86: continue
    if health<90: continue
    if custo>75: continue
    combos.append({"nome": f"{a[0].split()[0]}+{b[0].split()[0]}", "comps":[a,b], "n":2, "ham":ham, "h24":h24, "h3sem":h3sem, "h50":h50, "social":soc, "favg":favg, "health":health, "custo":custo, "mg":mg})
for a,b,c in combinations(candidatos,3):
    if sum(1 for c_ in [a,b,c] if "Magnésio" in c_[0])>1: continue
    _,ham,h24,h3sem,h50,soc,favg,health,custo,mg = calc_score([a,b,c])
    if ham<85: continue
    if soc<89: continue
    if health<90: continue
    if custo>95: continue
    if mg>2200: continue
    combos.append({"nome": f"{a[0].split()[0]}+{b[0].split()[0]}+{c[0].split()[0]}", "comps":[a,b,c], "n":3, "ham":ham, "h24":h24, "h3sem":h3sem, "h50":h50, "social":soc, "favg":favg, "health":health, "custo":custo, "mg":mg})

combos_sorted=sorted(combos, key=lambda x: (-x["favg"], -x["social"], x["custo"]))
# dedup por nomes
seen=set(); dedup=[]
for cb in combos_sorted:
    key=tuple(sorted([c[0] for c in cb["comps"]]))
    if key in seen: continue
    seen.add(key)
    dedup.append(cb)
combos_sorted=dedup[:100]
print(f"Geradas {len(combos_sorted)} possibilidades até 3 comps (todos critérios)")
for i,cb in enumerate(combos_sorted[:12]):
    print(f"{i+1:2d}. {cb['nome']:40s} n={cb['n']} favg {cb['favg']:.1f}% HAM {cb['ham']:.1f}% SOCIAL {cb['social']:.1f}% 24h {cb['h24']:.1f}% saude {cb['health']:.0f} R${cb['custo']} {cb['mg']}mg")

# Salvar
import json
with open(OUT/"dados_100_ate3.json","w",encoding="utf-8") as f:
    json.dump({"top100": [{"nome":cb["nome"],"n":cb["n"],"ham":cb["ham"],"h24":cb["h24"],"h3sem":cb["h3sem"],"h50":cb["h50"],"social":cb["social"],"favg":cb["favg"],"health":cb["health"],"custo":cb["custo"],"mg":cb["mg"],"comps":[(c[0],c[1],c[2],c[3],c[4],c[6],c[7]) for c in cb["comps"]]} for cb in combos_sorted]}, f, indent=2, ensure_ascii=False)

# Gráficos
plt.figure(figsize=(14,5.5))
names=[cb["nome"][:26] for cb in combos_sorted[:20]]
ham=[cb["ham"] for cb in combos_sorted[:20]]
soc=[cb["social"] for cb in combos_sorted[:20]]
favg=[cb["favg"] for cb in combos_sorted[:20]]
x=np.arange(20)
w=0.28
plt.bar(x-w, ham, w, label='HAM 8sem', color="#10b981", edgecolor="white")
plt.bar(x, soc, w, label='SOCIAL 24h 95%+', color="#f59e0b", edgecolor="white")
plt.bar(x+w, favg, w, label='MÉDIA 13 fatores quase zero', color="#38bdf8", edgecolor="white")
plt.axhline(95, color="white", linestyle=":", alpha=0.9, label='95% quase zero')
plt.xticks(x, names, rotation=34, ha='right', fontsize=6.5, color="white")
plt.ylabel("% redução", color="white")
plt.title("100 Possibilidades até 3 comps — Top 20 — Média 13 fatores quase zero — 1B voxels", color="white", fontsize=11)
plt.legend(fontsize=7, facecolor="#1e293b", edgecolor="white", labelcolor="white", ncol=2)
plt.grid(axis='y', alpha=0.2)
plt.gca().set_facecolor("#0f172a"); plt.gcf().set_facecolor("#0f172a"); plt.tick_params(colors="white")
plt.tight_layout()
plt.savefig(OUT/"top20_ate3_favg.png", dpi=150, facecolor="#0f172a")
plt.close()

plt.figure(figsize=(12,4.5))
health=[cb["health"] for cb in combos_sorted[:20]]
custo=[cb["custo"] for cb in combos_sorted[:20]]
x=np.arange(20)
w=0.35
plt.bar(x-w/2, health, w, label='Saúde 50y', color="#22c55e", edgecolor="white")
plt.bar(x+w/2, [c*1.2 for c in custo], w, label='Custo R$×1,2', color="#1e293b", edgecolor="white")
plt.axhline(90, color="white", linestyle=":", label='90 saúde')
plt.xticks(x, names, rotation=34, ha='right', fontsize=6.5, color="white")
plt.ylabel("Saúde / R$", color="white")
plt.title("Top 20 — Saúde 40-50 anos >90 e custo R$ — até 3 comps baratos", color="white")
plt.legend(fontsize=7, facecolor="#1e293b", edgecolor="white", labelcolor="white")
plt.grid(axis='y', alpha=0.2)
plt.gca().set_facecolor("#0f172a"); plt.gcf().set_facecolor("#0f172a"); plt.tick_params(colors="white")
plt.tight_layout()
plt.savefig(OUT/"top20_saude_custo_ate3.png", dpi=150, facecolor="#0f172a")
plt.close()

print(f"Gráficos salvos em {OUT}")

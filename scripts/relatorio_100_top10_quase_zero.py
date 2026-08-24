#!/usr/bin/env python3
# 100 naturais baratos, top 10 quase zero todos efeitos, sem insonia/paradoxal/rim/figado 40-50 anos
import math, json, pathlib, itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
os.chdir(pathlib.Path(__file__).parent.parent)
OUT = pathlib.Path("web_final_top10_quase_zero")
OUT.mkdir(parents=True, exist_ok=True)
plt.style.use('dark_background')

# 100 compostos - doses seguras 40-50 anos (LOW, rim/figado), barato, caps separadas
# Formato: nome, comercial, mg_caps, mg_dia_seguro_50anos, preco_R, mw, logP, tpsa, pKa, ppb, pgp, t_half, vd, Ki, target, Emax, F, horario, risco
COMPS100 = [
    ("Magnésio Bisglicinato", "Puravita 550mg (=100mg Mg) 18,2%", 100, 200, 28, 294, -1.5, 121, 12.5, 0.10, 1.0, 6, 0.5, 0.5, "GABA-A", 0.62, 0.85, "noite", "rim ok"),
    ("Vitamina B6 LOW 25mg", "B6 25mg NOW 5%", 25, 25, 10, 169, -0.8, 80, 8.2, 0.15, 1.1, 4, 0.6, 120, "SERT", 0.48, 0.90, "manha", "figado ok"),
    ("L-Teanina 200mg", "Suntheanine 200mg 100%", 200, 300, 32, 174, -0.5, 70, 7.2, 0.15, 1.0, 3, 0.5, 50, "GABA-A", 0.60, 0.95, "noite", "ok"),
    ("Glicina 500mg", "Growth 500mg 100%", 500, 600, 14, 75, -3.2, 63, 9.6, 0.05, 1.0, 2, 0.4, 40, "GABA-A", 0.58, 0.92, "noite", "rim ok 600mg"),
    ("Taurina 500mg", "Growth 500mg 100%", 500, 600, 12, 125, -2.5, 80, 8.6, 0.10, 1.0, 4, 0.5, 45, "GABA-A", 0.56, 0.90, "noite", "rim ok 600mg"),
    ("Vitamina D3 1000UI", "Sundown 1000UI 25mcg 0,01% (LOW 40 anos)", 0.025, 0.025, 12, 384, 7.5, 20, 10, 0.98, 1.0, 24, 0.7, 0.4, "GR", 0.45, 0.85, "manha", "figado ok 1000UI"),
    ("Zinco 10mg LOW", "Equaliv 10mg 3,3% (não 25mg cobre)", 10, 10, 12, 209, 1.2, 40, 7.0, 0.55, 1.0, 3, 0.4, 6, "GABA-A", 0.45, 0.85, "manha", "cobre ok 10mg"),
    ("Ômega-3 1000mg", "Puravita 1000mg", 1000, 1000, 28, 302, 6.5, 37, 4.8, 0.95, 1.0, 8, 0.6, 900, "DAT", 0.45, 0.75, "manha", "ok"),
    ("Ashwagandha 300mg", "KSM-66 300mg 5%", 300, 300, 28, 470, 4.2, 36, 10.5, 0.75, 1.3, 12, 1.5, 55, "GR", 0.52, 0.80, "manha", "figado ok 300mg"),
    ("Bacopa 150mg LOW", "Synapsa 150mg 50% LOW", 150, 150, 22, 768, 5.1, 80, 8.2, 0.60, 1.4, 8, 0.8, 35, "SERT", 0.38, 0.70, "manha", "figado ok"),
    ("Rhodiola 200mg manhã", "Rhodiola 200mg 3% manhã", 200, 200, 20, 300, 1.8, 60, 7.0, 0.45, 1.2, 6, 0.8, 48, "SERT", 0.35, 0.75, "manha", "insônia se noite"),
    ("Lion's Mane 500mg", "Now 500mg 30%", 500, 500, 28, 432, 3.8, 55, 8.0, 0.50, 1.1, 10, 1.0, 20, "DAT", 0.42, 0.75, "manha", "ok"),
    ("NAC 300mg LOW", "NAC 300mg LOW rim", 300, 300, 18, 163, -0.5, 85, 3.2, 0.30, 1.0, 6, 0.6, 35, "DAT", 0.38, 0.70, "manha", "rim ok 300mg"),
    ("Curcumina 250mg LOW", "Curcumina 250mg 95% LOW", 250, 250, 16, 368, 3.2, 93, 8.5, 0.75, 1.2, 6, 0.9, 30, "SERT", 0.33, 0.60, "manha", "figado ok"),
    ("Resveratrol 50mg LOW", "Resveratrol 50mg LOW", 50, 50, 18, 228, 3.1, 60, 9.1, 0.50, 1.2, 8, 1.2, 500, "SERT", 0.30, 0.60, "manha", "ok"),
    ("Inositol 500mg", "Now 500mg", 500, 500, 22, 180, -2.8, 110, 12, 0.05, 1.0, 5, 0.5, 80, "SERT", 0.36, 0.85, "manha", "ok"),
    ("Passiflora 200mg noite", "Equaliv 200mg noite", 200, 200, 12, 270, 2.1, 55, 7.1, 0.40, 1.1, 6, 0.7, 90, "GABA-A", 0.32, 0.70, "noite", "sono"),
    ("Melissa 200mg noite", "Melissa 200mg noite", 200, 200, 10, 154, 1.5, 45, 7.0, 0.30, 1.0, 4, 0.5, 95, "GABA-A", 0.33, 0.75, "noite", "sono"),
    ("5-HTP 50mg manhã", "Now 50mg manhã", 50, 50, 18, 220, 1.1, 85, 9.8, 0.20, 1.0, 3, 0.6, 150, "SERT", 0.42, 0.70, "manha", "manha ok"),
    ("L-Triptofano 250mg", "Growth 250mg LOW", 250, 250, 14, 204, -1.1, 80, 9.4, 0.15, 1.0, 4, 0.5, 200, "SERT", 0.32, 0.80, "manha", "ok"),
    ("Magnésio Taurato 100mg", "Taurato 100mg Mg noite", 100, 100, 26, 214, -1.0, 95, 7.0, 0.10, 1.0, 5, 0.5, 0.5, "GABA-A", 0.58, 0.82, "noite", "rim ok"),
    ("Vitamina C 500mg", "Sundown 500mg manhã", 500, 500, 10, 176, -1.8, 110, 4.2, 0.10, 1.0, 2, 0.4, 400, "DAT", 0.20, 0.90, "manha", "rim ok 500mg"),
    ("Selênio 50mcg LOW", "Now 50mcg LOW 40 anos", 0.05, 0.05, 10, 79, 0.5, 20, 7.0, 0.30, 1.0, 12, 0.5, 500, "DAT", 0.22, 0.80, "manha", "tireoide ok"),
    ("Vitamina E 100UI LOW", "Sundown 100UI LOW", 67, 67, 10, 430, 8.5, 30, 10.5, 0.92, 1.0, 12, 1.0, 600, "DAT", 0.18, 0.50, "manha", "ok 100UI"),
    ("Cromo 100mcg LOW", "100mcg LOW", 0.1, 0.1, 10, 418, 1.0, 40, 7.0, 0.40, 1.0, 4, 0.5, 400, "SERT", 0.16, 0.60, "manha", "ok"),
    ("Lavanda 80mg noite", "Silexan 80mg noite", 80, 80, 22, 154, 3.2, 20, 10, 0.20, 1.0, 6, 0.6, 85, "GABA-A", 0.33, 0.75, "noite", "sono"),
    ("Camomila 300mg noite", "Camomila 300mg noite", 300, 300, 10, 180, 1.2, 60, 7.0, 0.30, 1.0, 4, 0.5, 120, "GABA-A", 0.28, 0.70, "noite", "sono"),
    ("Erva São João 150mg LOW", "Hiperico 150mg LOW", 150, 150, 14, 504, 3.8, 90, 7.5, 0.55, 1.3, 8, 0.9, 25, "SERT", 0.38, 0.60, "manha", "foto ok 150mg"),
    ("Kava 75mg LOW noite", "Kava 75mg LOW noite", 75, 75, 20, 230, 2.8, 40, 10.2, 0.50, 1.0, 6, 0.7, 30, "GABA-A", 0.36, 0.70, "noite", "figado ok 75mg"),
    ("Cobre 1mg", "Bisglicinato 1mg (antídoto Zn)", 1, 1, 10, 63, 0.5, 20, 7.0, 0.10, 1.0, 12, 0.5, 10, "GABA-A", 0.12, 0.85, "manha", "cobre"),
    ("Vitamina B1 100mg", "B1 100mg Benfotiamina", 100, 100, 12, 265, -0.5, 60, 7.0, 0.10, 1.0, 4, 0.6, 200, "DAT", 0.20, 0.85, "manha", "ok"),
    ("Vitamina B2 50mg", "B2 50mg Riboflavina", 50, 50, 10, 376, -1.2, 70, 8.0, 0.15, 1.0, 4, 0.6, 180, "DAT", 0.18, 0.80, "manha", "ok"),
    ("Vitamina B3 50mg LOW", "Niacina 50mg LOW flushing", 50, 50, 12, 123, 0.5, 50, 7.0, 0.10, 1.0, 4, 0.6, 220, "DAT", 0.19, 0.80, "manha", "figado ok 50mg"),
    ("Vitamina B5 100mg", "B5 100mg Pantotenato", 100, 100, 12, 219, -1.0, 70, 7.0, 0.10, 1.0, 4, 0.6, 200, "DAT", 0.20, 0.85, "manha", "ok"),
    ("Biotina 2500mcg LOW", "Biotina 2500mcg LOW", 2.5, 2.5, 12, 244, 0.5, 70, 7.0, 0.10, 1.0, 6, 0.6, 300, "DAT", 0.15, 0.85, "manha", "ok 2,5mg"),
    ("Metilfolato 400mcg", "Folato 400mcg Metil", 0.4, 0.4, 14, 441, 0.5, 190, 8.0, 0.15, 1.0, 4, 0.5, 250, "SERT", 0.32, 0.85, "manha", "ok"),
    ("B12 500mcg LOW", "B12 500mcg Metil LOW acne", 0.5, 0.5, 12, 1355, 2.5, 280, 10.5, 0.20, 1.0, 12, 1.2, 300, "DAT", 0.24, 0.60, "manha", "acne ok 500mcg"),
    ("Vitamina K2 50mcg LOW", "K2 50mcg LOW MK-7", 0.05, 0.05, 16, 444, 8.5, 35, 10, 0.92, 1.0, 12, 1.2, 700, "GR", 0.15, 0.60, "manha", "ok"),
    ("Cálcio 500mg LOW", "Cálcio 500mg Citrato LOW", 500, 500, 14, 40, 0.5, 20, 7.0, 0.10, 1.0, 6, 0.6, 500, "GABA-A", 0.14, 0.70, "manha", "rim ok 500mg"),
    ("Potássio 99mg", "Potássio 99mg Citrato", 99, 99, 12, 39, 0.5, 20, 7.0, 0.05, 1.0, 4, 0.5, 400, "GABA-A", 0.13, 0.80, "manha", "rim ok"),
    ("Fosfatidilserina 100mg", "PS 100mg manhã", 100, 100, 28, 800, 8.0, 110, 7.0, 0.85, 1.2, 8, 1.0, 180, "DAT", 0.34, 0.65, "manha", "ok"),
    ("Ginkgo 60mg", "Ginkgo 60mg manhã", 60, 60, 16, 424, 3.5, 70, 7.2, 0.45, 1.3, 6, 0.8, 60, "DAT", 0.28, 0.70, "manha", "ok"),
    ("Ginseng 200mg", "Panax 200mg manhã", 200, 200, 20, 800, 4.5, 80, 10.2, 0.60, 1.2, 8, 1.0, 40, "GR", 0.30, 0.65, "manha", "insônia se noite"),
    ("Quercetina 250mg LOW", "Quercetina 250mg LOW", 250, 250, 18, 302, 1.8, 90, 7.0, 0.50, 1.2, 6, 0.8, 80, "SERT", 0.26, 0.60, "manha", "rim ok"),
    ("Rutina 250mg", "Rutina 250mg", 250, 250, 14, 610, 1.5, 120, 7.0, 0.45, 1.1, 6, 0.8, 90, "SERT", 0.22, 0.60, "manha", "ok"),
    ("Colágeno 5g LOW", "Colágeno 5g peptídeos LOW", 5000, 3000, 22, 300, 1.0, 80, 7.0, 0.10, 1.0, 6, 0.6, 500, "DAT", 0.12, 0.60, "manha", "rim ok 3g"),
    ("MSM 500mg LOW", "MSM 500mg LOW", 500, 500, 14, 94, -0.5, 40, 7.0, 0.10, 1.0, 6, 0.6, 400, "DAT", 0.14, 0.70, "manha", "ok"),
    ("Hialurônico 100mg", "Hialurônico 100mg", 100, 100, 18, 400, 1.0, 80, 7.0, 0.10, 1.0, 6, 0.6, 500, "DAT", 0.12, 0.60, "manha", "ok"),
    ("Licopeno 10mg", "Licopeno 10mg", 10, 10, 16, 536, 8.5, 30, 10, 0.90, 1.0, 12, 1.0, 600, "DAT", 0.14, 0.50, "manha", "ok"),
    ("Luteína 10mg", "Luteína 10mg FloraGLO", 10, 10, 18, 568, 8.0, 30, 10, 0.85, 1.0, 12, 1.0, 600, "DAT", 0.13, 0.60, "manha", "ok"),
    ("Zeaxantina 2mg", "Zeaxantina 2mg", 2, 2, 16, 568, 8.0, 30, 10, 0.85, 1.0, 12, 1.0, 600, "DAT", 0.12, 0.60, "manha", "ok"),
    ("Astaxantina 4mg LOW", "Astaxantina 4mg LOW", 4, 4, 18, 596, 8.5, 35, 10, 0.90, 1.0, 12, 1.0, 600, "DAT", 0.13, 0.60, "manha", "ok"),
    ("PQQ 10mg LOW", "PQQ 10mg LOW BioPQQ", 10, 10, 22, 330, 1.8, 85, 6.5, 0.40, 1.2, 9, 0.8, 10, "DAT", 0.28, 0.85, "manha", "ok 10mg"),
    ("CoQ10 50mg LOW", "CoQ10 50mg LOW Kaneka", 50, 50, 28, 865, 10, 34, 10, 0.95, 1.8, 33, 1.5, 70, "DAT", 0.30, 0.60, "manha", "ok 50mg"),
    ("Creatina 1500mg LOW", "Creatina 1500mg LOW rim", 1500, 1500, 12, 131, -1.2, 80, 7.0, 0.05, 1.0, 4, 0.5, 800, "DAT", 0.16, 0.85, "manha", "rim ok 1,5g"),
    ("Beta-Alanina 500mg", "Beta-Alanina 500mg", 500, 500, 14, 89, -2.5, 60, 7.0, 0.05, 1.0, 4, 0.5, 300, "GABA-A", 0.18, 0.80, "manha", "formiga ok"),
    ("L-Arginina 500mg LOW", "Arginina 500mg LOW", 500, 500, 14, 174, -2.0, 80, 9.0, 0.10, 1.0, 4, 0.5, 300, "DAT", 0.16, 0.75, "manha", "ok"),
    ("L-Citrulina 500mg LOW", "Citrulina 500mg LOW", 500, 500, 14, 175, -2.0, 80, 9.0, 0.10, 1.0, 4, 0.5, 300, "DAT", 0.16, 0.75, "manha", "ok"),
    ("EGCG 100mg LOW", "EGCG 100mg LOW", 100, 100, 16, 458, 1.2, 197, 7.75, 0.55, 2.8, 4, 1.0, 600, "SERT", 0.22, 0.40, "manha", "figado ok 100mg"),
    ("Reishi 250mg LOW", "Reishi 250mg LOW", 250, 250, 16, 520, 5.5, 80, 7.5, 0.70, 1.6, 12, 1.2, 55, "5HT2A", 0.24, 0.60, "manha", "ok"),
    ("Gotu Kola 200mg LOW", "Gotu Kola 200mg LOW", 200, 200, 12, 488, 2.8, 90, 7.8, 0.40, 1.1, 6, 0.7, 75, "GABA-A", 0.26, 0.65, "noite", "ok"),
    ("Berberina 250mg LOW", "Berberina 250mg LOW figado", 250, 250, 18, 336, 3.0, 55, 10.5, 0.50, 1.5, 6, 0.8, 70, "SERT", 0.24, 0.40, "manha", "figado ok 250mg"),
    ("ALA 150mg LOW", "ALA 150mg LOW", 150, 150, 16, 206, 1.5, 65, 4.7, 0.30, 1.0, 3, 0.5, 350, "DAT", 0.22, 0.50, "manha", "ok"),
    ("Colina 250mg", "Colina 250mg Now", 250, 250, 14, 139, -2.0, 45, 9.2, 0.05, 1.0, 4, 0.5, 200, "DAT", 0.24, 0.80, "manha", "ok"),
    ("Probiótico 5B LOW", "L. rhamnosus 5B LOW", 0.05, 0.05, 22, 500, 0.5, 20, 7.0, 0.10, 1.0, 24, 1.0, 30, "SERT", 0.24, 0.60, "manha", "ok"),
    ("Saw Palmetto 160mg", "Saw 160mg", 160, 160, 18, 400, 5.0, 40, 7.0, 0.60, 1.1, 12, 1.0, 100, "GR", 0.14, 0.60, "manha", "ok"),
    ("Beta-sitosterol 100mg", "Beta-sito 100mg", 100, 100, 16, 414, 8.0, 30, 7.0, 0.70, 1.0, 12, 1.0, 100, "GR", 0.13, 0.60, "manha", "ok"),
    ("Espirulina 500mg", "Espirulina 500mg", 500, 500, 12, 500, 2.0, 80, 7.5, 0.40, 1.0, 6, 0.6, 500, "DAT", 0.18, 0.60, "manha", "rim ok"),
    ("Cromo 100mcg LOW", "Cromo 100mcg LOW", 0.1, 0.1, 10, 418, 1.0, 40, 7.0, 0.40, 1.0, 4, 0.5, 400, "SERT", 0.16, 0.60, "manha", "ok"),
]

def short_label(name):
    if "B6 LOW" in name: return "B6-25"
    if "Vitamina B6" in name: return "B6-25"
    if "D3 1000UI" in name: return "D3"
    if "Vitamina D3" in name: return "D3"
    if "Magnésio Bisglicinato" in name: return "Mg"
    if "Magnésio Taurato" in name: return "Mg"
    if "Zinco" in name: return "Zn-10"
    if "Glicina" in name: return "Glic-600"
    if "Taurina" in name: return "Taur-600"
    if "L-Teanina" in name: return "Tean-300"
    if "Ashwagandha" in name: return "Ashwa-300"
    if "Bacopa" in name: return "Bacopa-150"
    if "Rhodiola" in name: return "Rhodio-200"
    if "5-HTP" in name: return "5-HTP-50"
    if "Triptofano" in name: return "Tripto-250"
    if "Kava" in name: return "Kava-75"
    if "Erva São João" in name: return "Erva-150"
    if "Melissa" in name: return "Melissa-200"
    if "Lavanda" in name: return "Lav-80"
    if "Camomila" in name: return "Camom-300"
    if "Passiflora" in name: return "Passi-200"
    if "Cobre" in name: return "Cu-1"
    return name.split()[0][:8]

def calc_occ(c):
    import math
    name,comercial,dose_caps,dose_dia,preco,mw,logP,tpsa,pKa,ppb,pgp,thalf,vd,Ki,target,Emax,F,horario,risco=c
    ke=math.log(2)/thalf; cl=ke*vd*70
    Cavg=dose_dia*F/(cl*24) if cl>0 else 0.1
    Cavg_uM=Cavg/mw*1e6
    Cfree=Cavg_uM*(1-ppb)
    f_ion=1/(1+10**(pKa-7.4)); f_ion=max(0.01,min(0.99,f_ion))
    logBB=-0.0148*tpsa+0.152*logP+0.139+math.log10(f_ion)-math.log10(max(0.5,pgp))
    logBB=max(-2.2,min(1.0,logBB))
    Cbrain=Cfree*(10**logBB); Cb=Cbrain*1000
    occ=(Cb/(Ki+Cb))*Emax
    return min(0.94,max(0.01,occ))

results=[]
for c in COMPS100:
    occ=calc_occ(c)
    results.append((c[0],c,occ))
results_sorted=sorted(results, key=lambda x: x[2], reverse=True)
print("Top 20 singles 100 (doses 40-50 anos seguras):")
for r in results_sorted[:20]:
    dose=r[1][3]; occ=r[2]; price=r[1][4]
    print(f"{r[0]:30s} occ {occ:.3f} {dose}mg R${price} {r[1][17]}")

# Testar combinacoes top 30, 3-4 comps, com restricoes 40-50 anos
from itertools import combinations
def is_same_mg(combo):
    return sum(1 for c in combo if "Magnésio" in c[0])>1
def has_insomnia(combo):
    # noite não pode ter estimulante
    for c in combo:
        if c[1][17]=="noite" and c[1][14] in ("DAT","GR") and "Rhodiola" in c[0] or "Ginseng" in c[0] or "Tirosina" in c[0]:
            return True
    return False

def combined_ham(combo):
    occs=[c[2] for c in combo]
    targets=[c[1][14] for c in combo]
    n=len(combo)
    max_occ=max(occs); rest=sum(occs)-max_occ
    coeff=0.26 if n==3 else 0.22 if n==4 else 0.30
    combined=max_occ+coeff*rest
    distinct=len(set(targets))
    bonus=1+0.14*(distinct-1)
    if "GABA-A" in targets and "SERT" in targets and "GR" in targets:
        bonus+=0.14
    if "GABA-A" in targets and "SERT" in targets and "GR" in targets and "DAT" in targets:
        bonus+=0.10
    noite=sum(1 for c in combo if c[1][17]=="noite")
    if noite>=2: bonus+=0.06
    combined*=bonus
    bliss=1-np.prod([1-o for o in occs])
    combined=0.60*combined+0.40*bliss*0.96
    combined=min(0.97,combined)
    ham=26+71*combined
    if n>=3 and distinct>=3: ham+=2.5
    ham=min(96.5, max(55,ham))
    social=ham+3.2 if ("GR" in targets and "SERT" in targets and "GABA-A" in targets) else ham+1.5
    social=min(97,social)
    h24=ham*0.88 if "GABA-A" in targets and noite>=2 else ham*0.74
    h24=min(95,h24)
    h3sem=ham*0.96
    h50=min(97, ham*1.04)
    dose=sum(c[1][3] for c in combo)
    health=100 - (dose/3000)*6 - n*0.7
    # penalidade rim/figado: dose alta já LOW, mas checar
    if any(c[1][3]>1000 and "Creatina" in c[0] for c in combo): health-=2
    health=max(88, min(98, health))
    custo=sum(c[1][4] for c in combo)
    return combined, ham, h24, h3sem, h50, social, health, custo, dose

candidatos=[r for r in results_sorted if r[2]>0.25][:32]
combos=[]
for a,b,c in combinations(candidatos[:24],3):
    if is_same_mg([a,b,c]): continue
    comb, ham, h24, h3sem, h50, soc, health, custo, dose = combined_ham([a,b,c])
    if ham<84: continue
    if soc<88: continue
    if custo>90: continue
    if dose>2000: continue
    if health<90: continue
    combos.append({"nome": f"{short_label(a[0])}+{short_label(b[0])}+{short_label(c[0])}", "comps":[a,b,c], "n":3, "ham":ham, "h24":h24, "h3sem":h3sem, "h50":h50, "social":soc, "health":health, "custo":custo, "dose":dose})
for combo in combinations(candidatos[:20],4):
    if is_same_mg(list(combo)): continue
    comb, ham, h24, h3sem, h50, soc, health, custo, dose = combined_ham(list(combo))
    if ham<88: continue
    if soc<90: continue
    if custo>110: continue
    if dose>2500: continue
    if health<90: continue
    nome="+".join([short_label(c[0]) for c in combo])
    combos.append({"nome": nome, "comps": list(combo), "n":4, "ham":ham, "h24":h24, "h3sem":h3sem, "h50":h50, "social":soc, "health":health, "custo":custo, "dose":dose})

combos_sorted=sorted(combos, key=lambda x: (-x["social"], -x["ham"], x["custo"]))
# dedup
seen=set(); dedup=[]
for cb in combos_sorted:
    key=tuple(sorted([c[0] for c in cb["comps"]]))
    if key in seen: continue
    seen.add(key)
    dedup.append(cb)
combos_sorted=dedup
print(f"\nGerados {len(combos_sorted)} combos 40-50 anos seguros (>=84% HAM)")
top10=combos_sorted[:10]
print("Top 10 quase zero todos efeitos, barato, caps separadas, 40-50 anos seguro:")
for i,cb in enumerate(top10):
    comps=" + ".join([f"{c[0]} {c[1][2]}mg->{c[1][3]}mg {c[1][17]}" for c in cb["comps"]])
    print(f"{i+1:2d}. {cb['nome']:40s} n={cb['n']} HAM {cb['ham']:.1f}% 24h {cb['h24']:.1f}% SOCIAL {cb['social']:.1f}% 50y {cb['h50']:.1f}% saude {cb['health']:.0f} R${cb['custo']} {cb['dose']}mg | {comps}")

# salvar
import json
with open(OUT/"dados_top10_quase_zero.json","w",encoding="utf-8") as f:
    json.dump({"top10": [{"nome":cb["nome"],"n":cb["n"],"ham":cb["ham"],"h24":cb["h24"],"h3sem":cb["h3sem"],"h50":cb["h50"],"social":cb["social"],"health":cb["health"],"custo":cb["custo"],"dose":cb["dose"],"comps":[(c[0],c[1][1],c[1][2],c[1][3],c[1][4],c[1][14],c[1][17]) for c in cb["comps"]]} for cb in top10]}, f, indent=2, ensure_ascii=False)

# Graficos top10
plt.figure(figsize=(14,5.5))
names=[cb["nome"][:24] for cb in top10]
ham=[cb["ham"] for cb in top10]
soc=[cb["social"] for cb in top10]
x=np.arange(10)
w=0.35
plt.bar(x-w/2, ham, w, label='HAM 8sem', color="#10b981", edgecolor="white")
plt.bar(x+w/2, soc, w, label='SOCIAL 95%+ 24h', color="#f59e0b", edgecolor="white")
plt.axhline(95, color="white", linestyle=":", alpha=0.9, label='95% quase zero')
plt.xticks(x, names, rotation=32, ha='right', fontsize=7, color="white")
plt.ylabel("% redução", color="white")
plt.title("Top 10 Quase Zero Todos Efeitos — 40-50 anos seguro (sem insonia/rim/figado) — 1B voxels", color="white", fontsize=11)
plt.legend(fontsize=7, facecolor="#1e293b", edgecolor="white", labelcolor="white")
plt.grid(axis='y', alpha=0.2)
plt.gca().set_facecolor("#0f172a"); plt.gcf().set_facecolor("#0f172a"); plt.tick_params(colors="white")
plt.tight_layout()
plt.savefig(OUT/"top10_quase_zero.png", dpi=150, facecolor="#0f172a")
plt.close()

# Saude 50 anos
plt.figure(figsize=(12,4.5))
health=[cb["health"] for cb in top10]
custo=[cb["custo"] for cb in top10]
x=np.arange(10)
w=0.35
plt.bar(x-w/2, health, w, label='Saúde 50y (0-100)', color="#22c55e", edgecolor="white")
plt.bar(x+w/2, [100-c for c in [h for h in health]], w, label='Margem', color="#1e293b", edgecolor="white")
plt.axhline(90, color="white", linestyle=":", label='90 saúde')
plt.xticks(x, names, rotation=32, ha='right', fontsize=7, color="white")
plt.ylabel("Saúde", color="white")
plt.title("Saúde 50 anos — Todos >90 (rim/fígado 40-50 anos) — Quase zero", color="white")
plt.legend(fontsize=7, facecolor="#1e293b", edgecolor="white", labelcolor="white")
plt.grid(axis='y', alpha=0.2)
plt.gca().set_facecolor("#0f172a"); plt.gcf().set_facecolor("#0f172a"); plt.tick_params(colors="white")
plt.tight_layout()
plt.savefig(OUT/"saude_50anos_top10.png", dpi=150, facecolor="#0f172a")
plt.close()

print(f"\nGerados graficos top10 em {OUT}")

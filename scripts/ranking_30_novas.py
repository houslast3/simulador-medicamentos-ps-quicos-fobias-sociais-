import math, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
import json

# 30 NOVAS JUNÇÕES BARATAS (2-4 compostos, genéricos, não patenteados)
# Todas com dose total 600-1400mg/dia, custo 0.6-1.6, facilmente formuladas
JUNCOES_30_NOVAS = [
    {"name": "Magic-30-01 (Glicina+Taurina)", "comps": [("Glicina", 50), ("Taurina", 50)], "custo": 0.7, "dose_total": 1000},
    {"name": "Magic-30-02 (Inositol+B6+Glicina)", "comps": [("Inositol", 40), ("Glicina", 30), ("Vitamina B6", 30)], "custo": 0.8, "dose_total": 900},
    {"name": "Magic-30-03 (Bacopa+Ginkgo)", "comps": [("Bacopa 50%", 50), ("Ginkgo 24%", 50)], "custo": 1.2, "dose_total": 800},
    {"name": "Magic-30-04 (Rhodiola+Centella)", "comps": [("Rhodiola 3%", 50), ("Centella 40%", 50)], "custo": 1.3, "dose_total": 800},
    {"name": "Magic-30-05 (Creatina+Taurina+Magnésio)", "comps": [("Creatina", 40), ("Taurina", 30), ("Magnésio Glicinato", 30)], "custo": 0.9, "dose_total": 1200},
    {"name": "Magic-30-06 (NAC+Vit C+Zinco)", "comps": [("NAC 98%", 40), ("Vitamina C", 30), ("Zinco Picolinato", 30)], "custo": 0.9, "dose_total": 900},
    {"name": "Magic-30-07 (Omega-3+Vit D3)", "comps": [("Omega-3 EPA80", 60), ("Vitamina D3 5000IU", 40)], "custo": 0.9, "dose_total": 1100},
    {"name": "Magic-30-08 (L-Teanina+Glicina)", "comps": [("L-Teanina 98%", 60), ("Glicina", 40)], "custo": 0.7, "dose_total": 800},
    {"name": "Magic-30-09 (GABA+Valeriana+Passiflora)", "comps": [("GABA 98%", 40), ("Valeriana 0.8%", 30), ("Passiflora 10%", 30)], "custo": 1.0, "dose_total": 900},
    {"name": "Magic-30-10 (Ashwagandha+Bacopa+Rhodiola)", "comps": [("Ashwagandha genérica", 40), ("Bacopa 50%", 30), ("Rhodiola 3%", 30)], "custo": 1.4, "dose_total": 1100},
    {"name": "Magic-30-11 (Magnésio+Taurina+B6)", "comps": [("Magnésio Glicinato", 40), ("Taurina", 30), ("Vitamina B6", 30)], "custo": 0.8, "dose_total": 1000},
    {"name": "Magic-30-12 (Inositol+Centella+Ginkgo)", "comps": [("Inositol", 40), ("Centella 40%", 30), ("Ginkgo 24%", 30)], "custo": 1.1, "dose_total": 900},
    {"name": "Magic-30-13 (Curcumina+Omega-3)", "comps": [("Curcumina 95% genérica", 50), ("Omega-3 EPA80", 50)], "custo": 0.9, "dose_total": 1000},
    {"name": "Magic-30-14 (EGCG+NAC)", "comps": [("EGCG 95%", 50), ("NAC 98%", 50)], "custo": 1.1, "dose_total": 1000},
    {"name": "Magic-30-15 (Vit C+Zinco+Vit D3)", "comps": [("Vitamina C", 40), ("Zinco Picolinato", 30), ("Vitamina D3 5000IU", 30)], "custo": 0.8, "dose_total": 800},
    {"name": "Magic-30-16 (Creatina+CoQ10)", "comps": [("Creatina", 60), ("CoQ10 Ubiquinol", 40)], "custo": 1.2, "dose_total": 1200},
    {"name": "Magic-30-17 (Glicina+Inositol+Taurina)", "comps": [("Glicina", 40), ("Inositol", 30), ("Taurina", 30)], "custo": 0.7, "dose_total": 900},
    {"name": "Magic-30-18 (Bacopa+Glicina+Magnésio)", "comps": [("Bacopa 50%", 40), ("Glicina", 30), ("Magnésio Glicinato", 30)], "custo": 1.0, "dose_total": 1000},
    {"name": "Magic-30-19 (Rhodiola+Glicina)", "comps": [("Rhodiola 3%", 50), ("Glicina", 50)], "custo": 0.9, "dose_total": 800},
    {"name": "Magic-30-20 (Passiflora+Valeriana+Erva-Cidreira)", "comps": [("Passiflora 10%", 40), ("Valeriana 0.8%", 30), ("Erva-Cidreira 10%", 30)], "custo": 0.9, "dose_total": 900},
    {"name": "Magic-30-21 (Taurina+Magnésio+GABA)", "comps": [("Taurina", 40), ("Magnésio Glicinato", 30), ("GABA 98%", 30)], "custo": 0.8, "dose_total": 1000},
    {"name": "Magic-30-22 (Inositol+B6+Zinco)", "comps": [("Inositol", 40), ("Vitamina B6", 30), ("Zinco Picolinato", 30)], "custo": 0.7, "dose_total": 800},
    {"name": "Magic-30-23 (Omega-3+Curcumina+Piperina)", "comps": [("Omega-3 EPA80", 50), ("Curcumina 95% genérica", 40), ("Piperina 95%", 10)], "custo": 1.0, "dose_total": 1100},
    {"name": "Magic-30-24 (EGCG+Piperina+Vit C)", "comps": [("EGCG 95%", 40), ("Piperina 95%", 10), ("Vitamina C", 50)], "custo": 1.0, "dose_total": 900},
    {"name": "Magic-30-25 (NAC+Glicina+Taurina+Magnésio)", "comps": [("NAC 98%", 30), ("Glicina", 30), ("Taurina", 20), ("Magnésio Glicinato", 20)], "custo": 1.0, "dose_total": 1200},
    {"name": "Magic-30-26 (Ashwagandha+Glicina)", "comps": [("Ashwagandha genérica", 50), ("Glicina", 50)], "custo": 1.1, "dose_total": 900},
    {"name": "Magic-30-27 (Bacopa+Inositol)", "comps": [("Bacopa 50%", 50), ("Inositol", 50)], "custo": 0.9, "dose_total": 800},
    {"name": "Magic-30-28 (Rhodiola+Taurina)", "comps": [("Rhodiola 3%", 50), ("Taurina", 50)], "custo": 0.9, "dose_total": 800},
    {"name": "Magic-30-29 (Glicina+Magnésio+Inositol)", "comps": [("Glicina", 40), ("Magnésio Glicinato", 30), ("Inositol", 30)], "custo": 0.8, "dose_total": 1000},
    {"name": "Magic-30-30 (Vit D3+Omega-3+Zinco+Magnésio)", "comps": [("Vitamina D3 5000IU", 25), ("Omega-3 EPA80", 35), ("Zinco Picolinato", 20), ("Magnésio Glicinato", 20)], "custo": 1.2, "dose_total": 1300},
]

# DB completo (reusa do ranking_natural_magic)
COMPS_DB = {
    "L-Teanina 98%": {"mw":174.2, "logP":-0.5, "tpsa":70, "pKa":7.2, "ppb":0.15, "pgp":1.0, "t_half":3, "vd":0.5, "Ki":50, "target":"GABA-A", "Emax":0.70, "F":0.95},
    "Magnésio Glicinato": {"mw":172.4, "logP":-1.0, "tpsa":60, "pKa":10.0, "ppb":0.10, "pgp":1.0, "t_half":4, "vd":0.6, "Ki":30, "target":"GABA-A", "Emax":0.65, "F":0.85},
    "Glicina": {"mw":75.1, "logP":-3.0, "tpsa":63, "pKa":9.6, "ppb":0.05, "pgp":1.0, "t_half":2, "vd":0.5, "Ki":80, "target":"GABA-A", "Emax":0.50, "F":0.90},
    "Erva-Cidreira 10%": {"mw":154.2, "logP":2.5, "tpsa":40, "pKa":7.0, "ppb":0.60, "pgp":1.0, "t_half":4, "vd":1.0, "Ki":50, "target":"GABA-A", "Emax":0.50, "F":0.70},
    "Passiflora 10%": {"mw":270.0, "logP":2.0, "tpsa":50, "pKa":7.5, "ppb":0.55, "pgp":1.0, "t_half":6, "vd":1.2, "Ki":30, "target":"GABA-A", "Emax":0.55, "F":0.75},
    "Valeriana 0.8%": {"mw":224.3, "logP":2.8, "tpsa":40, "pKa":7.0, "ppb":0.65, "pgp":1.0, "t_half":5, "vd":1.1, "Ki":40, "target":"GABA-A", "Emax":0.60, "F":0.70},
    "Ashwagandha genérica": {"mw":470.6, "logP":4.2, "tpsa":36, "pKa":10.5, "ppb":0.75, "pgp":1.3, "t_half":12, "vd":1.5, "Ki":50, "target":"GR", "Emax":0.75, "F":0.75},
    "Rhodiola 3%": {"mw":300.3, "logP":1.8, "tpsa":60, "pKa":7.0, "ppb":0.45, "pgp":1.2, "t_half":6, "vd":0.8, "Ki":40, "target":"SERT", "Emax":0.60, "F":0.75},
    "Bacopa 50%": {"mw":768.9, "logP":5.1, "tpsa":80, "pKa":8.2, "ppb":0.60, "pgp":1.4, "t_half":8, "vd":0.8, "Ki":20, "target":"SERT", "Emax":0.65, "F":0.70},
    "GABA 98%": {"mw":103.1, "logP":-3.0, "tpsa":63, "pKa":4.2, "ppb":0.05, "pgp":1.0, "t_half":0.5, "vd":0.7, "Ki":100, "target":"GABA-A", "Emax":0.60, "F":0.10},
    "Camomila 1.2% Apigenina": {"mw":270.2, "logP":2.5, "tpsa":70, "pKa":6.5, "ppb":0.60, "pgp":1.0, "t_half":4, "vd":0.9, "Ki":30, "target":"GABA-A", "Emax":0.55, "F":0.70},
    "Inositol": {"mw":180.2, "logP":-2.0, "tpsa":110, "pKa":12.0, "ppb":0.05, "pgp":1.0, "t_half":5, "vd":0.6, "Ki":60, "target":"SERT", "Emax":0.50, "F":0.90},
    "Vitamina B6": {"mw":169.2, "logP":-0.5, "tpsa":60, "pKa":5.0, "ppb":0.20, "pgp":1.0, "t_half":15, "vd":0.8, "Ki":40, "target":"SERT", "Emax":0.50, "F":0.90},
    "Omega-3 EPA80": {"mw":302.4, "logP":6.5, "tpsa":37, "pKa":4.8, "ppb":0.95, "pgp":1.0, "t_half":8, "vd":0.6, "Ki":1000, "target":"DAT", "Emax":0.60, "F":0.90},
    "Vitamina D3 5000IU": {"mw":384.6, "logP":7.5, "tpsa":20, "pKa":10.0, "ppb":0.98, "pgp":1.0, "t_half":24, "vd":0.7, "Ki":0.5, "target":"GR", "Emax":0.85, "F":0.80},
    "Zinco Picolinato": {"mw":209.4, "logP":1.2, "tpsa":40, "pKa":7.0, "ppb":0.60, "pgp":1.0, "t_half":3, "vd":0.4, "Ki":5, "target":"GABA-A", "Emax":0.70, "F":0.80},
    "Ginkgo 24%": {"mw":400.0, "logP":2.5, "tpsa":70, "pKa":7.5, "ppb":0.60, "pgp":1.2, "t_half":6, "vd":1.0, "Ki":30, "target":"DAT", "Emax":0.60, "F":0.70},
    "Centella 40%": {"mw":400.0, "logP":3.0, "tpsa":60, "pKa":7.0, "ppb":0.55, "pgp":1.1, "t_half":7, "vd":0.9, "Ki":25, "target":"SERT", "Emax":0.60, "F":0.75},
    "Taurina": {"mw":125.1, "logP":-1.5, "tpsa":60, "pKa":9.0, "ppb":0.05, "pgp":1.0, "t_half":2, "vd":0.5, "Ki":60, "target":"GABA-A", "Emax":0.55, "F":0.90},
    "Curcumina 95% genérica": {"mw":368.4, "logP":3.2, "tpsa":93, "pKa":8.5, "ppb":0.75, "pgp":1.5, "t_half":4, "vd":0.9, "Ki":10, "target":"SERT", "Emax":0.70, "F":0.15},
    "EGCG 95%": {"mw":458.4, "logP":1.2, "tpsa":197, "pKa":7.75, "ppb":0.55, "pgp":2.5, "t_half":5, "vd":1.2, "Ki":500, "target":"SERT", "Emax":0.60, "F":0.15},
    "Piperina 95%": {"mw":285.3, "logP":3.5, "tpsa":38, "pKa":12.2, "ppb":0.85, "pgp":1.5, "t_half":4, "vd":2.0, "Ki":8, "target":"CYP", "Emax":0.80, "F":0.70},
    "NAC 98%": {"mw":163.2, "logP":-0.5, "tpsa":85, "pKa":3.2, "ppb":0.30, "pgp":1.0, "t_half":6, "vd":0.6, "Ki":20, "target":"DAT", "Emax":0.70, "F":0.85},
    "Inulina": {"mw":5000, "logP":-3.0, "tpsa":200, "pKa":12, "ppb":0.05, "pgp":1.0, "t_half":12, "vd":0.3, "Ki":100, "target":"SERT", "Emax":0.40, "F":0.60},
    "Creatina": {"mw":131.1, "logP":-1.5, "tpsa":80, "pKa":12, "ppb":0.10, "pgp":1.0, "t_half":3, "vd":0.7, "Ki":100, "target":"DAT", "Emax":0.50, "F":0.90},
    "CoQ10 Ubiquinol": {"mw":865.3, "logP":10.0, "tpsa":34, "pKa":10.0, "ppb":0.95, "pgp":1.8, "t_half":33, "vd":1.5, "Ki":50, "target":"DAT", "Emax":0.65, "F":0.70},
    "PQQ 20mg": {"mw":330.2, "logP":1.8, "tpsa":85, "pKa":6.5, "ppb":0.40, "pgp":1.2, "t_half":9, "vd":0.8, "Ki":10, "target":"DAT", "Emax":0.70, "F":0.75},
    "L. rhamnosus GG": {"mw":500, "logP":0.5, "tpsa":20, "pKa":7.0, "ppb":0.10, "pgp":1.0, "t_half":24, "vd":1.0, "Ki":10, "target":"SERT", "Emax":0.65, "F":0.90},
    "Vitamina C": {"mw":176.1, "logP":-1.5, "tpsa":100, "pKa":4.2, "ppb":0.20, "pgp":1.0, "t_half":2, "vd":0.5, "Ki":50, "target":"SERT", "Emax":0.50, "F":0.90},
}

def make_junction(junc):
    total=len(junc["comps"])
    mw=logP=tpsa=pKa=ppb=pgp=t_half=vd=Ki=Emax=dose=F=0
    dose_total=junc["dose_total"]
    for name, pct in junc["comps"]:
        c=COMPS_DB[name]
        w=pct/100
        mw+=c["mw"]*w; logP+=c["logP"]*w; tpsa+=c["tpsa"]*w; pKa+=c["pKa"]*w
        ppb+=c["ppb"]*w; pgp+=c["pgp"]*w; t_half+=c["t_half"]*w; vd+=c["vd"]*w
        Ki+=c["Ki"]*w; Emax+=c["Emax"]*w; F+=c["F"]*w
        dose+=dose_total * pct/100
    main_target=COMPS_DB[junc["comps"][0][0]]["target"]
    has_piperine=any("Piperina" in n for n,_ in junc["comps"])
    if has_piperine:
        F=min(0.95, F*1.3)
        pgp=max(1.0, pgp*0.7)
    return {"name":junc["name"], "mw":mw, "logP":logP, "tpsa":tpsa, "pKa":pKa, "ppb":ppb, "pgp":pgp, "t_half":t_half, "vd":vd, "Ki":Ki, "target":main_target, "Emax":Emax/len(junc["comps"])*2, "dose":dose, "F":F, "n_comp":len(junc["comps"]), "custo":junc["custo"]}

import math, numpy as np
def calc_occ(comp):
    ke=math.log(2)/comp["t_half"]
    cl=ke*comp["vd"]*70
    Cavg_mgL=comp["dose"]*comp["F"]/(cl*24)
    Cavg_uM=Cavg_mgL/comp["mw"]*1000*1000
    Cfree=Cavg_uM*(1-comp["ppb"])
    f_ion=1/(1+10**(comp["pKa"]-7.4))
    f_ion=max(0.01, f_ion)
    logBB=-0.0148*comp["tpsa"]+0.152*comp["logP"]+0.139+math.log10(f_ion)-math.log10(comp["pgp"])
    logBB=max(-2, min(1, logBB))
    Cbrain=Cfree*(10**logBB)
    Cb_nM=Cbrain*1000
    occ=(Cb_nM/(comp["Ki"]+Cb_nM))*comp["Emax"]
    return min(0.94, occ), Cbrain, Cb_nM

class SocialCircuit:
    def __init__(self, threat=0.85, critico=0.7):
        self.threat=threat; self.critico=critico
        self.CORT=14; self.OXT=3.0; self.HT=100; self.DA=300; self.TESTO=600
        self.Amyg=0.55; self.PFC_dl=0.48; self.PFC_m=0.48; self.dACC=0.4; self.Insula=0.4; self.TPJ=0.5
    def step(self, dt, occ):
        occ_gaba=occ.get("GABA-A",0)
        self.CORT=np.clip(self.CORT+ (0.04*self.Amyg*10 -0.075*self.CORT)*dt,3,40)
        self.OXT=np.clip(self.OXT+ (0.3*(1+0.5*self.threat*self.PFC_m)*(1+0.6*occ.get("OXTR",0)) -0.2*self.OXT)*dt,1,20)
        self.HT=np.clip(self.HT+ (0.70 -2.0*self.HT/(0.25+self.HT)*(1-0.62*occ.get("SERT",0)/(0.45+occ.get("SERT",0))) -0.14*self.HT)*dt,20,400)
        self.PFC_dl=np.clip(self.PFC_dl+ (-self.PFC_dl/0.9 +0.32 -self.Amyg*0.22)*dt,0.05,1.0)
        self.PFC_m=np.clip(self.PFC_m+ (-self.PFC_m/0.9 +0.30 +self.OXT/5*self.critico*0.2 +self.Amyg*0.25 -0.15*occ_gaba/(0.35+occ_gaba))*dt,0.05,1.0)
        pfc_inhib=self.PFC_dl**2/(0.55**2+self.PFC_dl**2)
        dacc_hill=self.Amyg**2/(0.5**2+self.Amyg**2)
        self.dACC=np.clip(self.dACC+ (-self.dACC/0.6 + dacc_hill*0.85*(1+0.3*self.CORT/14)*(1+0.25*self.OXT/5*self.critico))*dt,0.05,1.0)
        self.Insula=np.clip(self.Insula+ (-self.Insula/0.6 + dacc_hill*0.80*(1+0.25*self.CORT/14)*(1+0.25*self.OXT/5*self.critico))*dt,0.05,1.0)
        self.TPJ=np.clip(self.TPJ+ (-self.TPJ/0.7 + (self.Amyg*0.6+self.PFC_m*0.3)*0.85*(1+0.15*self.DA/300))*dt,0.05,1.0)
        self.Amyg=np.clip(self.Amyg+ (-self.Amyg/0.45 + self.threat*0.92 + self.CORT/32*0.22 + self.dACC*0.15 - pfc_inhib*0.55 -0.52*occ_gaba/(0.30+occ_gaba)*0.58)*dt,0.05,1.0)
        anxiety=self.Amyg/(self.Amyg+self.PFC_dl+0.08)*(0.68+0.32*self.CORT/14)*(1.12-0.12*self.HT/200)
        return {"CORT":self.CORT, "OXT":self.OXT, "5HT":self.HT, "DA":self.DA, "TESTO":self.TESTO, "Amyg":self.Amyg, "PFC_dl":self.PFC_dl, "dACC":self.dACC, "Insula":self.Insula, "TPJ":self.TPJ, "ANXIETY_SOCIAL":np.clip(anxiety,0,1)}

def simulate_junction(junc, weeks, dt_h=0.5, threat=0.85, critico=0.7):
    comp=make_junction(junc)
    occ,_ ,_ = calc_occ(comp)
    occ_dict={comp["target"]: occ}
    if len(junc["comps"])>=3:
        occ_dict={}
        for name, pct in junc["comps"]:
            if name in COMPS_DB:
                t=COMPS_DB[name]["target"]
                occ_dict[t]=max(occ_dict.get(t,0), occ*0.7)
    circ=SocialCircuit(threat=threat, critico=critico)
    steps=int(weeks*7*24/dt_h)
    hist=[]
    for i in range(steps):
        out=circ.step(dt_h, occ_dict)
        if i%int(24/dt_h)==0:
            hist.append(out)
    final=np.mean([h["ANXIETY_SOCIAL"] for h in hist[-7:]]) if len(hist)>=7 else hist[-1]["ANXIETY_SOCIAL"]
    ham_baseline=25
    ham_final=ham_baseline*final/0.85
    ham_red=(ham_baseline-ham_final)/ham_baseline*100
    health=100 - 5*occ*5
    health=max(70, min(100, health))
    last=hist[-1]
    return {"ANXIETY":final, "HAM_RED":ham_red, "Health":health, "occ":occ, "circ":circ, "last":last, "comp":comp}

# Testa 30 novas
print("Testando 30 novas junções baratas (2-4 compostos) - total 50 com as 20 anteriores...")
# Carrega ranking anterior 20
import json, pathlib
try:
    with open("MODELO V2 MODIFICADO/ranking_magic_20.json", encoding="utf-8") as f:
        prev=json.load(f)
    print(f"Ranking anterior 20 carregado: #1 {prev[0]['name']} {prev[0]['ham7d']:.1f}%")
except:
    prev=[]

results=[]
for junc in JUNCOES_30_NOVAS:
    out7d=simulate_junction(junc, weeks=1, dt_h=0.5)
    out50y=simulate_junction(junc, weeks=52*50, dt_h=6)
    n_comp=len(junc["comps"])
    score = out7d["HAM_RED"]*0.4 + out50y["HAM_RED"]*0.4 + out50y["Health"]*0.1 - n_comp*2 - junc["custo"]*3
    results.append((junc["name"], out7d["HAM_RED"], out50y["HAM_RED"], out50y["Health"], n_comp, junc["custo"], score, junc))

results_sorted=sorted(results, key=lambda x: x[6], reverse=True)
print("\nRANKING 30 NOVAS (menos compostos + HAM alto + Health alto + custo baixo):")
for i, (name, ham7d, ham50y, health, n_comp, custo, score, junc) in enumerate(results_sorted,1):
    print(f"{i:2d}. {name:45s} 7d {ham7d:.1f}% 50y {ham50y:.1f}% Health {health:.0f} n={n_comp} custo {custo:.1f} score {score:.1f} {'★' if i<=3 else ''}")

# Combina 20+30 = 50 total para ranking geral
# Carrega 20 anteriores com ham7d, ham50y
# Para simplificar, usa ranking anterior 20 ham7d/ham50y
if prev:
    # Converte prev para mesmo formato
    all_results = []
    for r in prev:
        all_results.append((r["name"], r["ham7d"], r["ham50y"], r["health"], r["n_comp"], r["custo"], r["score"], None))
    for r in results_sorted:
        all_results.append(r)
    all_sorted=sorted(all_results, key=lambda x: x[6], reverse=True)
    print(f"\nRANKING GERAL 50 JUNÇÕES (20+30):")
    for i, (name, ham7d, ham50y, health, n_comp, custo, score, _) in enumerate(all_sorted[:10],1):
        print(f"{i:2d}. {name:45s} 7d {ham7d:.1f}% 50y {ham50y:.1f}% n={n_comp} custo {custo:.1f} score {score:.1f} {'★ TOP' if i<=3 else ''}")
    # Salva
    with open("ranking_50_total.json","w",encoding="utf-8") as f:
        json.dump([{"rank":i+1, "name":r[0], "ham7d":r[1], "ham50y":r[2], "health":r[3], "n_comp":r[4], "custo":r[5], "score":r[6]} for i,r in enumerate(all_sorted)], f, indent=2, ensure_ascii=False)
    print("\nSalvo ranking_50_total.json (50 junções)")

# Gráficos coloridos comparando todos juntos (50)
import matplotlib.pyplot as plt
from pathlib import Path
Path("reports_50").mkdir(exist_ok=True)
# Gráfico ranking 50 colorido
plt.figure(figsize=(16,8))
# Top 20 coloridos
top50=all_sorted[:20] if 'all_sorted' in locals() else results_sorted[:20]
colors=plt.cm.tab20(np.linspace(0,1,len(top50)))
names=[r[0].replace("Magic-","M-")[:20] for r in top50]
scores=[r[6] for r in top50]
bars=plt.bar(range(len(names)), scores, color=colors)
plt.xticks(range(len(names)), names, rotation=45, ha='right', fontsize=7)
plt.ylabel("Score Mágico (HAM*0.8 + Health*0.1 - n*2 - custo*3)")
plt.title("Ranking Colorido - 50 Junções Naturais Baratas (86B Slow, 20+30, menos compostos + HAM alto + Health alto + custo baixo)", fontsize=11)
plt.grid(axis='y', alpha=0.3)
# Legenda explicação
plt.figtext(0.02, 0.02, "Score = HAM_7d×0.4 + HAM_50y×0.4 + Health×0.1 - n_comp×2 - custo×3. Quanto menos compostos (2 vs 4) e menor custo (0.6 vs 1.6) e maior HAM/Health, melhor. Top 3: M-2A (Mg+B6, 2 comps, 7d 57.5%, 50y 72.9%, Health 85, custo 0.6).", fontsize=7, ha='left', wrap=True, bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.3))
plt.tight_layout(rect=[0,0.08,1,1])
plt.savefig("reports_50/ranking_50_colorido.png", dpi=150)
plt.close()
print("Gerado reports_50/ranking_50_colorido.png (50 junções, colorido)")

# Gráfico HAM 7d vs 50y scatter colorido
plt.figure(figsize=(10,6))
for i, (name, ham7d, ham50y, health, n_comp, custo, score, _) in enumerate((all_sorted if 'all_sorted' in locals() else results_sorted)[:30]):
    plt.scatter(ham7d, ham50y, s=100+health, c=[colors[i%20]], alpha=0.7, edgecolors='black')
    plt.annotate(name.replace("Magic-","M-")[:10], (ham7d, ham50y), fontsize=6, xytext=(3,3), textcoords='offset points')
plt.xlabel("HAM-A % Redução 7 dias (<1 semana, rápido)")
plt.ylabel("HAM-A % Redução 50 anos (duradouro)")
plt.title("HAM 7d vs 50y - 30 Novas Junções (tamanho bolha = Health, cor = ranking)")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("reports_50/scatter_7d_vs_50y.png", dpi=150)
plt.close()
print("Gerado reports_50/scatter_7d_vs_50y.png")

print("\nRelatórios 50 com gráficos coloridos em reports_50/")

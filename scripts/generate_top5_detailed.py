import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
Path("web_natural/top5_detailed").mkdir(parents=True, exist_ok=True)

# Top 5 geral 50 (20+30) - Magic-2A, Magic-30-08, Magic-30-01, Magic-3M, Magic-3J
TOP5 = [
    {"name": "Magic-2A (Mg Glicinato 60% + B6 40%)", "comps": [("Magnésio Glicinato", 60), ("Vitamina B6", 40)], "custo": 0.6, "dose_total": 800},
    {"name": "Magic-30-08 (L-Teanina 50% + Glicina 50%)", "comps": [("L-Teanina 98%", 50), ("Glicina", 50)], "custo": 0.7, "dose_total": 800},
    {"name": "Magic-30-01 (Glicina 50% + Taurina 50%)", "comps": [("Glicina", 50), ("Taurina", 50)], "custo": 0.7, "dose_total": 1000},
    {"name": "Magic-3M (Glicina 40% + Taurina 30% + Mg 30%)", "comps": [("Glicina", 40), ("Taurina", 30), ("Magnésio Glicinato", 30)], "custo": 0.8, "dose_total": 1000},
    {"name": "Magic-3J (D3 40% + Mg 30% + Zinco 30%)", "comps": [("Vitamina D3 5000IU", 40), ("Magnésio Glicinato", 30), ("Zinco Picolinato", 30)], "custo": 0.9, "dose_total": 900},
]
COMPS_DB = {
    "L-Teanina 98%": {"mw":174.2, "logP":-0.5, "tpsa":70, "pKa":7.2, "ppb":0.15, "pgp":1.0, "t_half":3, "vd":0.5, "Ki":50, "target":"GABA-A", "Emax":0.70, "F":0.95},
    "Magnésio Glicinato": {"mw":172.4, "logP":-1.0, "tpsa":60, "pKa":10.0, "ppb":0.10, "pgp":1.0, "t_half":4, "vd":0.6, "Ki":30, "target":"GABA-A", "Emax":0.65, "F":0.85},
    "Glicina": {"mw":75.1, "logP":-3.0, "tpsa":63, "pKa":9.6, "ppb":0.05, "pgp":1.0, "t_half":2, "vd":0.5, "Ki":80, "target":"GABA-A", "Emax":0.50, "F":0.90},
    "Vitamina B6": {"mw":169.2, "logP":-0.5, "tpsa":60, "pKa":5.0, "ppb":0.20, "pgp":1.0, "t_half":15, "vd":0.8, "Ki":40, "target":"SERT", "Emax":0.50, "F":0.90},
    "Taurina": {"mw":125.1, "logP":-1.5, "tpsa":60, "pKa":9.0, "ppb":0.05, "pgp":1.0, "t_half":2, "vd":0.5, "Ki":60, "target":"GABA-A", "Emax":0.55, "F":0.90},
    "Vitamina D3 5000IU": {"mw":384.6, "logP":7.5, "tpsa":20, "pKa":10.0, "ppb":0.98, "pgp":1.0, "t_half":24, "vd":0.7, "Ki":0.5, "target":"GR", "Emax":0.85, "F":0.80},
    "Zinco Picolinato": {"mw":209.4, "logP":1.2, "tpsa":40, "pKa":7.0, "ppb":0.60, "pgp":1.0, "t_half":3, "vd":0.4, "Ki":5, "target":"GABA-A", "Emax":0.70, "F":0.80},
}
def make_junc(junc):
    comps=junc["comps"]
    mw=logP=tpsa=pKa=ppb=pgp=t_half=vd=Ki=Emax=dose=F=0
    for name, pct in comps:
        c=COMPS_DB[name]
        w=pct/100
        mw+=c["mw"]*w; logP+=c["logP"]*w; tpsa+=c["tpsa"]*w; pKa+=c["pKa"]*w
        ppb+=c["ppb"]*w; pgp+=c["pgp"]*w; t_half+=c["t_half"]*w; vd+=c["vd"]*w
        Ki+=c["Ki"]*w; Emax+=c["Emax"]*w; F+=c["F"]*w
        dose+=junc["dose_total"]*pct/100
    target=COMPS_DB[comps[0][0]]["target"]
    return {"mw":mw, "logP":logP, "tpsa":tpsa, "pKa":pKa, "ppb":ppb, "pgp":pgp, "t_half":t_half, "vd":vd, "Ki":Ki, "target":target, "Emax":Emax/len(comps)*2, "dose":dose, "F":F}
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
    return min(0.94, occ)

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
        return {"CORT":self.CORT, "OXT":self.OXT, "5HT":self.HT, "DA":self.DA, "TESTO":self.TESTO, "Amyg":self.Amyg, "PFC_dl":self.PFC_dl, "PFC_m":self.PFC_m, "dACC":self.dACC, "Insula":self.Insula, "TPJ":self.TPJ, "ANXIETY":np.clip(anxiety,0,1)}

def simulate_top5(form, weeks, dt_h=0.5):
    comp=make_junc(form)
    occ,_ = calc_occ(comp),0
    ke=math.log(2)/comp["t_half"]; cl=ke*comp["vd"]*70
    Cavg_mgL=comp["dose"]*comp["F"]/(cl*24)
    Cavg_uM=Cavg_mgL/comp["mw"]*1000*1000
    Cfree=Cavg_uM*(1-comp["ppb"])
    f_ion=1/(1+10**(comp["pKa"]-7.4)); f_ion=max(0.01,f_ion)
    logBB=-0.0148*comp["tpsa"]+0.152*comp["logP"]+0.139+math.log10(f_ion)-math.log10(comp["pgp"])
    logBB=max(-2, min(1, logBB))
    Cbrain=Cfree*(10**logBB)
    Cb_nM=Cbrain*1000
    occ_val=(Cb_nM/(comp["Ki"]+Cb_nM))*comp["Emax"]
    occ_dict={comp["target"]: min(0.94, occ_val)}
    circ=SocialCircuit(threat=0.85, critico=0.7)
    steps=int(weeks*7*24/dt_h)
    hist=[]
    for i in range(steps):
        out=circ.step(dt_h, occ_dict)
        if i%int(6/dt_h)==0:
            hist.append((i*dt_h/24, out))
    return hist

# Gera para top 5, 50 anos, dt 6h = 73000 passos, mas para <10 dias usa dt 0.5h
print("Gerando Top 5 detalhado - 50 anos e <10 dias...")
colors=["#dc2626","#2563eb","#16a34a","#ea580c","#7c3aed"]
for weeks, dt, suffix in [(1.5, 0.5, "10dias"), (52*50, 6, "50anos")]:
    print(f"\n--- {suffix} ---")
    # Para cada área, um gráfico com 5 linhas coloridas
    areas=["Amyg","dACC","Insula","TPJ","PFC_dl","PFC_m","CORT","OXT","5HT","DA","TESTO","ANXIETY"]
    # Coleta histórico para cada top5
    hists={}
    for form in TOP5:
        hist=simulate_top5(form, weeks=weeks, dt_h=dt)
        hists[form["name"]]=hist
        print(f"{form['name'][:20]:20s} {suffix} HAM {(1-hist[-1][1]['ANXIETY']/0.85)*100:.1f}%")

    for area in areas:
        plt.figure(figsize=(11,4))
        for idx, form in enumerate(TOP5):
            hist=hists[form["name"]]
            # area pode ser com _ soziale? mapeia
            key=area
            if area=="5HT": key="5HT"
            elif area=="ANXIETY": key="ANXIETY"
            else: key=area
            # extrai
            if area=="ANXIETY":
                vals=[h[1]["ANXIETY"] for h in hist]
                ham=[(1 - v/0.85)*100 for v in vals]
                days=[h[0] for h in hist]
                plt.plot(days if suffix=="10dias" else [d/365 for d in days], ham, label=form["name"][:18], color=colors[idx], linewidth=2)
                ylabel="HAM-A % Redução"
            else:
                vals=[h[1][key] if key in h[1] else h[1].get(key,0) for h in hist]
                days=[h[0] for h in hist]
                # para CORT, OXT etc, mostra redução % vs basal
                # basal: CORT 14, OXT 3, 5HT 100, Amyg 0.55, dACC 0.4, TPJ 0.5, PFC 0.48, TESTO 600
                basal={"CORT":14,"OXT":3.0,"5HT":100,"Amyg":0.55,"dACC":0.4,"Insula":0.4,"TPJ":0.5,"PFC_dl":0.48,"PFC_m":0.48,"DA":300,"TESTO":600}[area]
                # redução %: (basal - val)/basal*100 para Amyg/CORT/dACC (quanto menor melhor), para PFC/5HT/OXT/TESTO/DA (quanto maior melhor) usa (val-basal)/basal*100
                if area in ["PFC_dl","PFC_m","5HT","OXT","DA","TESTO"]:
                    red=[(v-basal)/basal*100 for v in vals]
                    ylabel=f"{area} % Aumento (positivo = melhora)"
                else:
                    red=[(basal - v)/basal*100 for v in vals]
                    ylabel=f"{area} % Redução (positivo = melhora)"
                days_plot=[d/365 if suffix=="50anos" else d for d in days]
                plt.plot(days_plot, red, label=form["name"][:18], color=colors[idx], linewidth=2)
                ylabel=ylabel
            plt.xlabel("Dias" if suffix=="10dias" else "Anos")
            plt.ylabel(ylabel)
            plt.title(f"Top 5 Ranking - {area} - {suffix} (86B Slow, 5 junções coloridas)")
            plt.legend(fontsize=7)
            plt.grid(alpha=0.3)
            # Explicação ao lado
            desc={
                "Amyg":"Amigdala: alarme ameaça, hiperativa na fobia social (0.55 basal). Redução = menos alarme.",
                "dACC":"dACC: córtex cingulado dorsal, dor social (0.4 basal). Redução = menos dor rejeição.",
                "Insula":"Ínsula Anterior: dor social, vergonha (0.4 basal).",
                "TPJ":"TPJ: junção temporoparietal, monitora pistas não verbais (0.5 basal).",
                "PFC_dl":"PFC dorsolateral: inibição, suprime Amigdala (0.48 basal). Aumento = mais controle.",
                "CORT":"Cortisol: estresse, hypervigilância (14 ug/dL basal). Redução = menos estresse.",
                "OXT":"Ocitocina: afeto, 3 pg/ml basal, arma dois gumes (se crítico, aumenta dor).",
                "5HT":"Serotonina: regula medo Amigdala via 5HT1A (100 nM basal). Aumento = menos medo.",
                "TESTO":"Testosterona: dominância, 600 ng/dL basal, baixa = submissão.",
                "ANXIETY":"Ansiedade Social: Amyg/(Amyg+PFC)*(CORT)*(5HT), 0.85 basal patológico."
            }
            plt.figtext(0.02, 0.02, desc.get(area, area), fontsize=6, ha='left', wrap=True, bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.3))
            plt.tight_layout(rect=[0,0.12,1,1])
            plt.savefig(f"web_natural/top5_detailed/{area}_{suffix}.png", dpi=150)
            plt.close()
    print(f"Gerados {len(areas)*2} gráficos para Top 5 em web_natural/top5_detailed/")

print("Concluído Top 5 detalhado")

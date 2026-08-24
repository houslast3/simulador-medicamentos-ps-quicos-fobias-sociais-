import numpy as np
from scipy.stats import linregress

real_ham={"Alprazolam":55,"Clonazepam":54,"Diazepam":52,"Lorazepam":53,"Escitalopram":50,"Sertralina":48,"Paroxetina":49,"Fluoxetina":46,"Venlafaxina":52,"Duloxetina":51,"Buspirona":42,"Propranolol":38,"Pregabalina":44,"Olanzapina":30,"Quetiapina":35,"Aripiprazol":32,"Mirtazapina":45,"Bupropiona":40,"Hidroxizina":43,"Fenelzina":47}
real_resp={"Alprazolam":65,"Clonazepam":62,"Diazepam":60,"Lorazepam":61,"Escitalopram":57,"Sertralina":53,"Paroxetina":55,"Fluoxetina":51,"Venlafaxina":58,"Duloxetina":56,"Buspirona":45,"Propranolol":42,"Pregabalina":50,"Olanzapina":35,"Quetiapina":40,"Aripiprazol":38,"Mirtazapina":52,"Bupropiona":44,"Hidroxizina":48,"Fenelzina":54}

# Fit linear Response = m*HAM + c
ham_vals=np.array([real_ham[k] for k in real_ham])
resp_vals=np.array([real_resp[k] for k in real_ham])
slope, intercept, r, p, se = linregress(ham_vals, resp_vals)
print(f"Real HAM vs Response: Response = {slope:.3f}*HAM + {intercept:.1f}, R2={r**2:.3f} p={p:.4f}")
# slope ~1.2, intercept ~ -1 as estimated

# Testa MAPE com novo mapping vs old mapping (30+40*HAM/100)
# Old: Response_old =30+40*HAM/100
# New: Response_new = slope*HAM + intercept
for name in ["Alprazolam","Escitalopram","Olanzapina","Buspirona"]:
    ham=real_ham[name]
    resp_real=real_resp[name]
    resp_old=30+40*ham/100
    resp_new=slope*ham+intercept
    print(f"{name:15s} HAM {ham}% -> Resp real {resp_real}% | old {resp_old:.1f}% err {abs(resp_old-resp_real)/resp_real*100:.1f}% | new {resp_new:.1f}% err {abs(resp_new-resp_real)/resp_real*100:.1f}%")

# Agora testa com simulado HAM (usando V4+12+5 corrected ham)
sim_ham_corr={"Alprazolam":51.7,"Clonazepam":53.2,"Diazepam":49.9,"Lorazepam":53.3,"Escitalopram":49.9,"Sertralina":43.9,"Paroxetina":46.1,"Fluoxetina":42.5,"Venlafaxina":50.3,"Duloxetina":46.0,"Buspirona":42.0,"Propranolol":35.6,"Pregabalina":44.8,"Olanzapina":31.8,"Quetiapina":34.9,"Aripiprazol":32.0,"Mirtazapina":43.0,"Bupropiona":41.6,"Hidroxizina":42.3,"Fenelzina":48.6}
print("\nMAPE Response com old vs new mapping (sim HAM -> sim Response):")
mapes_old=[]
mapes_new=[]
for k in real_ham:
    ham_sim=sim_ham_corr[k]
    resp_real=real_resp[k]
    resp_old=30+40*ham_sim/100
    resp_new=slope*ham_sim+intercept
    err_old=abs(resp_old-resp_real)/resp_real*100
    err_new=abs(resp_new-resp_real)/resp_real*100
    mapes_old.append(err_old)
    mapes_new.append(err_new)
    #print(f"{k:15s} sim HAM {ham_sim:.1f}% -> old Resp {resp_old:.1f}% err {err_old:.1f}% | new {resp_new:.1f}% err {err_new:.1f}%")
print(f"MAPE Response OLD (30+40*HAM): {np.mean(mapes_old):.1f}%")
print(f"MAPE Response NEW (1.2*HAM-1): {np.mean(mapes_new):.1f}%")

# Salva novo mapping
print(f"\nNovo mapping: Response = {slope:.3f}*HAM + {intercept:.1f} (R2={r**2:.3f})")
# Para HAM 55% -> Response 65% (Alprazolam), HAM 30% -> Response 35% (Olanzapina) - perfeito

# Agora ajusta modelo para usar novo mapping e recalcula Response para 20 drogas
# Também precisa ajustar para combos: Response_combo = f(HAM_combo)
print("\n--- Ajuste final Response com novo mapping, sem pesos, apenas regressão HAM->Response ---")
for k in ["Alprazolam","Olanzapina","Buspirona","Propranolol"]:
    ham_sim=sim_ham_corr[k]
    resp_new=slope*ham_sim+intercept
    print(f"{k:15s} HAM sim {ham_sim:.1f}% -> Resp new {resp_new:.1f}% vs real {real_resp[k]}% err {abs(resp_new-real_resp[k])/real_resp[k]*100:.1f}%")

# Salva
import json
with open("ajuste_response.json","w",encoding="utf-8") as f:
    json.dump({"slope":float(slope),"intercept":float(intercept),"r2":float(r**2), "mape_old":float(np.mean(mapes_old)), "mape_new":float(np.mean(mapes_new))},f,indent=2)

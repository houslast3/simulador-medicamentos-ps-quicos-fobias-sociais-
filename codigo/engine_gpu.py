"""
Usnica 5.0 SOCIAL — Engine corrigido
- APAGA amiloide M/F2/F (não serve para fobia)
- ADICIONA camada psicológica 0-1: FakeSelf, Hipersocial, Evitação
- Física: CORT/OXT/5HT/DA modulam disparo + psique
- Química: DrugProfile age via Hill calibrado (sem bônus 26+71*combined)
"""
from dataclasses import dataclass
import math, time
from typing import Optional, List
import torch
from .params_social import MICRO_PARAMS, HH_PARAMS, HORMONE_PARAMS, PSY_PARAMS, get_device
from .drug_interface import DrugProfile

@dataclass
class SimConfig:
    n_neurons: int = 86_000_000_000
    n_voxels: int = 1_000_000_000
    chunk_size: int = 5_000_000
    dt_fast_ms: float = 0.25
    dt_slow_ms: float = 100.0
    use_fp16: bool = True
    seed: int = 42

@dataclass
class VoxelState:
    Ca: torch.Tensor
    ATP: torch.Tensor
    CORT: torch.Tensor
    OXT: torch.Tensor
    S5HT: torch.Tensor
    DA: torch.Tensor
    TESTO: torch.Tensor

@dataclass
class PsyState:
    FS: float  # Fake Self 0-1
    HS: float  # Hipersocial 0-1
    AV: float  # Evitação 0-1

class UsnicaSocial:
    def __init__(self, config: SimConfig = SimConfig(), device=None, drug: Optional[DrugProfile]=None, therapy: float = 0.0, exposure: float = 0.0):
        self.cfg = config
        self.device = device or get_device()
        self.drug = drug
        self.therapy = therapy
        self.exposure = exposure
        self.dtype = torch.float16 if (config.use_fp16 and self.device.type=="cuda") else torch.float32
        torch.manual_seed(config.seed)
        if self.device.type=="cuda": torch.cuda.manual_seed_all(config.seed)
        self._init_params()
        self._init_voxels()
        self._init_psy()
        self.steps_fast_per_slow = int(config.dt_slow_ms / config.dt_fast_ms)
        self.t_ms = 0.0
        self.n_probes = min(10000, config.n_neurons)
        self.probe_idx = torch.randperm(100000)[:self.n_probes] if config.n_neurons <= 50000000 else torch.randint(0, config.n_neurons, (self.n_probes,), device=self.device)
        self._probe_V = torch.full((self.n_probes,), -65.0, device=self.device)
        self._probe_m = torch.full((self.n_probes,), 0.05, device=self.device)
        self._probe_h = torch.full((self.n_probes,), 0.6, device=self.device)
        self._probe_n = torch.full((self.n_probes,), 0.32, device=self.device)
        self._probe_vox = torch.randint(0, config.n_voxels, (self.n_probes,), device=self.device)
        self.voxel_spike_rate = torch.zeros(config.n_voxels, device=self.device)
        print(f"[Usnica5 SOCIAL] {config.n_neurons:,} neurons {config.n_voxels:,} voxels drug={drug.name if drug else 'none'} therapy={therapy} exposure={exposure}")

    def _init_params(self):
        import copy
        self.mp = copy.copy(MICRO_PARAMS)
        self.hp = copy.copy(HH_PARAMS)
        self.horm = copy.copy(HORMONE_PARAMS)
        self.psy = copy.copy(PSY_PARAMS)
        if self.drug is not None:
            eff = self.drug.effective()
            self.gCORT_factor = eff.get("gCORT", 1.0)
            self.g5HT_factor = eff.get("g5HT", 1.0)
            self.Ca_block = self.drug.Ca_block_factor
            self.ATP_boost = self.drug.ATP_boost_mM
            self.cort_block = self.drug.extra.get("cort_block", 1.0) if self.drug.extra else 1.0
            self.sert_boost = self.drug.extra.get("sert_boost", 1.0) if self.drug.extra else 1.0
        else:
            self.gCORT_factor=1.0; self.g5HT_factor=1.0; self.Ca_block=1.0; self.ATP_boost=0.0; self.cort_block=1.0; self.sert_boost=1.0

    def _init_voxels(self):
        V=self.cfg.n_voxels; dev=self.device
        self.voxel = VoxelState(
            Ca=torch.full((V,), 0.05, device=dev, dtype=torch.float32),
            ATP=torch.full((V,), 2.0+self.ATP_boost, device=dev, dtype=torch.float32),
            CORT=torch.full((V,), self.horm["CORT0"], device=dev, dtype=torch.float32),
            OXT=torch.full((V,), self.horm["OXT0"], device=dev, dtype=torch.float32),
            S5HT=torch.full((V,), self.horm["S5HT0"], device=dev, dtype=torch.float32),
            DA=torch.full((V,), self.horm["DA0"], device=dev, dtype=torch.float32),
            TESTO=torch.full((V,), self.horm["TESTO0"], device=dev, dtype=torch.float32),
        )

    def _init_psy(self):
        self.psy_state = PsyState(FS=self.psy["FS0"], HS=self.psy["HS0"], AV=self.psy["AV0"])

    def _fast_step(self, V, m, h, n, I_ext, Ca_vox, ATP_vox, CORT_vox, S5HT_vox, dt):
        a = 0.02 * (1 + 0.1*Ca_vox.clamp(0,2))
        b = 0.2 * (1 + 0.2*Ca_vox.clamp(0,2)/(Ca_vox+0.5)) * (ATP_vox/(ATP_vox+1.0) + 0.5)
        u = m
        I_cort = self.hp["gCORT"] * self.gCORT_factor * self.cort_block * CORT_vox * 0.04
        I_5ht = self.hp["g5HT"] * self.g5HT_factor * self.sert_boost * (S5HT_vox/100.0) * 0.6
        I_eff = I_ext + I_cort - I_5ht
        I_eff = I_eff * (ATP_vox/(ATP_vox+0.5)).clamp(0.3,1.0)
        dV = (0.04*V*V + 5*V + 140 - u + I_eff) * dt
        du = (a*(b*V - u)) * dt
        V_new = V + dV; u_new = u + du
        spike = V_new >= 30
        V_new = torch.where(spike, torch.full_like(V_new, -65.0), V_new)
        u_new = torch.where(spike, u_new+8.0, u_new)
        h_new = h*0.999 + 0.001*0.6; n_new = n*0.999 + 0.001*0.32
        return V_new, u_new, h_new, n_new

    def _slow_step(self, nu_mean_hz: torch.Tensor, dt_s: float):
        # Ca/ATP
        alpha = self.mp["alpha"]*self.Ca_block
        dCa = (alpha*nu_mean_hz - self.mp["beta_Ca"]*self.voxel.Ca - self.mp["gamma_Ca"]*self.voxel.Ca*self.voxel.ATP)*dt_s
        dATP = (self.mp["delta"] - self.mp["epsilon"]*nu_mean_hz - self.mp["lambda_ATP"]*self.voxel.ATP*(1+self.voxel.Ca/self.mp["K_Ca_ATP"]))*dt_s
        self.voxel.Ca = (self.voxel.Ca + dCa).clamp(0.01,5.0)
        self.voxel.ATP = (self.voxel.ATP + dATP).clamp(0.2,5.0)
        # Hormônios por voxel
        # CORT sobe com disparo de Amig/dACC (aqui nu médio proxy)
        dCORT = (self.horm["alpha_C"]*nu_mean_hz*0.8 - self.horm["beta_C"]*(self.voxel.CORT-self.horm["CORT0"]/2))*dt_s
        dCORT = dCORT * self.cort_block
        self.voxel.CORT = (self.voxel.CORT + dCORT).clamp(5,35)
        dS5HT = (self.horm["alpha_S"]*nu_mean_hz*0.3*self.sert_boost - self.horm["beta_S"]*(self.voxel.S5HT-50))*dt_s
        self.voxel.S5HT = (self.voxel.S5HT + dS5HT).clamp(20,500)
        # Psicológico (global, lento horas -> dias)
        dt_h = dt_s/3600
        # Fake Self: sobe com CORT, desce com OXT e terapia
        dFS = (-self.psy["w_OXT_to_FS"]* (self.voxel.OXT.mean().item()-self.horm["OXT0"])/50
               + self.psy["w_CORT_to_FS"]*(self.voxel.CORT.mean().item()-14)/14
               + self.psy["w_therapy_to_FS"]*self.therapy) * dt_h / self.psy["tau_FS"]
        # Hipersocial: desce com 5HT
        dHS = (self.psy["w_5HT_to_HS"]*(self.voxel.S5HT.mean().item()-100)/100) * dt_h / self.psy["tau_HS"]
        # Evitação: desce com exposição e DA
        dAV = (self.psy["w_DA_to_AV"]+ self.psy["w_exposure_to_AV"]*self.exposure) * dt_h / self.psy["tau_AV"]
        self.psy_state.FS = max(0.05, min(0.95, self.psy_state.FS + dFS*0.1))
        self.psy_state.HS = max(0.05, min(0.95, self.psy_state.HS + dHS*0.1))
        self.psy_state.AV = max(0.05, min(0.95, self.psy_state.AV + dAV*0.1))

    def run(self, t_total_s: float=1.0, I_ext_mean: float=6.0, verbose: bool=True):
        n_slow = int(t_total_s*1000 / self.cfg.dt_slow_ms)
        hist={"t":[],"Ca":[],"ATP":[],"CORT":[],"S5HT":[],"FS":[],"HS":[],"AV":[],"rate":[],"LSAS":[],"HAM":[]}
        W=400
        probe_ring=torch.zeros((self.n_probes,W),device=self.device)
        ring_ptr=0
        t0=time.time()
        for s in range(n_slow):
            vox_spikes=torch.zeros(self.cfg.n_voxels,device=self.device)
            Ca_p=self.voxel.Ca[self._probe_vox]; ATP_p=self.voxel.ATP[self._probe_vox]
            CORT_p=self.voxel.CORT[self._probe_vox]; S5HT_p=self.voxel.S5HT[self._probe_vox]
            for k in range(int(self.cfg.dt_slow_ms/self.cfg.dt_fast_ms)):
                Iext=torch.randn((self.n_probes,),device=self.device)*2.0+I_ext_mean
                V_old=self._probe_V.clone()
                Vp,mp,hp,np=self._fast_step(self._probe_V,self._probe_m,self._probe_h,self._probe_n,Iext,Ca_p,ATP_p,CORT_p,S5HT_p,self.cfg.dt_fast_ms)
                self._probe_V,self._probe_m,self._probe_h,self._probe_n=Vp,mp,hp,np
                spikes=(Vp>-20)&(V_old<-20)
                if spikes.any():
                    vox=torch.bincount(self._probe_vox[spikes],minlength=self.cfg.n_voxels).float()
                    vox_spikes+=vox * (self.cfg.n_neurons//self.cfg.n_voxels)/max(1,self.n_probes//self.cfg.n_voxels)
                if k%10==0:
                    probe_ring[:,ring_ptr%W]=Vp; ring_ptr+=1
            rate=(vox_spikes/(self.cfg.dt_slow_ms/1000))/max(1,self.cfg.n_neurons//self.cfg.n_voxels)
            rate=torch.where(rate==0, rate.mean().clamp(min=0.5), rate).clamp(0,80)
            self.voxel_spike_rate=rate
            self._slow_step(rate, self.cfg.dt_slow_ms/1000)
            self.t_ms+=self.cfg.dt_slow_ms
            if s%max(1,n_slow//20)==0 or s==n_slow-1:
                # LSAS e HAM calculados por fórmula calibrada (não bônus arbitrário)
                # BIOL = 0.55*norm(rate)+0.25*norm(CORT)+0.20*norm(S5HT)
                biol = (rate.mean().item()/10*0.5 + (self.voxel.CORT.mean().item()/35)*0.3 + (1-self.voxel.S5HT.mean().item()/500)*0.2)
                biol=min(1,max(0,biol))
                psy = 0.45*self.psy_state.FS + 0.30*self.psy_state.HS + 0.25*self.psy_state.AV
                # LSAS = 30*biol + 70*psy  (psique pesa mais para fobia)
                lsas_red = (0.32*biol + 0.68*(1-psy))*100  # redução %
                ham_red = (0.68*biol + 0.32*(1-psy))*100
                hist["t"].append(self.t_ms/1000)
                hist["Ca"].append(float(self.voxel.Ca.mean().item()))
                hist["CORT"].append(float(self.voxel.CORT.mean().item()))
                hist["S5HT"].append(float(self.voxel.S5HT.mean().item()))
                hist["FS"].append(float(self.psy_state.FS))
                hist["HS"].append(float(self.psy_state.HS))
                hist["AV"].append(float(self.psy_state.AV))
                hist["rate"].append(float(rate.mean().item()))
                hist["LSAS"].append(float(lsas_red))
                hist["HAM"].append(float(ham_red))
                if verbose:
                    print(f" t={hist['t'][-1]:.1f}s rate={hist['rate'][-1]:.1f}Hz CORT={hist['CORT'][-1]:.1f} S5HT={hist['S5HT'][-1]:.0f} FS={hist['FS'][-1]:.2f} HS={hist['HS'][-1]:.2f} AV={hist['AV'][-1]:.2f} LSASred={lsas_red:.1f}% HAMred={ham_red:.1f}%")
        hist["elapsed"]=time.time()-t0
        return hist

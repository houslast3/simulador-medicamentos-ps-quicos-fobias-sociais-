"""
Usnica 4.1 GPU - CLI principal
Exemplos:
  python main.py --neurons 1000000 --voxels 1000 --seconds 2
  python main.py --neurons 1000000000 --voxels 50000 --seconds 5 --drug anti_abeta_anticorpo
  python main.py --neurons 86000000000 --voxels 100000 --seconds 10 --drug custom --k_n 0.3 --k2 0.25
"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from usnica_gpu.engine_gpu import UsnicaGPU, SimConfig
from usnica_gpu.drug_interface import DrugProfile, PRESETS
from usnica_gpu.report import generate_report

def parse_args():
    p = argparse.ArgumentParser(description="Usnica 4.1 GPU - Cérebro bilhares de neurônios")
    p.add_argument("--neurons", type=int, default=10_000_000, help="n neurônios (ex: 1000000000 para 1B)")
    p.add_argument("--voxels", type=int, default=5000, help="n voxels (cada voxel = neurons/voxels neurônios)")
    p.add_argument("--chunk", type=int, default=2_000_000, help="chunk streaming (ajuste para 8GB)")
    p.add_argument("--seconds", type=float, default=2.0, help="tempo biológico (s)")
    p.add_argument("--dt_fast", type=float, default=0.25, help="ms (Izhikevich 0.25, HH 0.02)")
    p.add_argument("--dt_slow", type=float, default=100.0, help="ms")
    p.add_argument("--fp16", action="store_true", default=True)
    p.add_argument("--no_fp16", dest="fp16", action="store_false")
    p.add_argument("--drug", type=str, default="placebo", choices=list(PRESETS.keys())+["custom"], help="perfil droga")
    p.add_argument("--k_n", type=float, default=1.0, help="fator k_n custom")
    p.add_argument("--k2", type=float, default=1.0)
    p.add_argument("--k_plus", type=float, default=1.0)
    p.add_argument("--kdeg", type=float, default=1.0)
    p.add_argument("--gAbeta", type=float, default=1.0)
    p.add_argument("--dose", type=float, default=None, help="dose uM para Hill")
    p.add_argument("--Iext", type=float, default=10.0)
    p.add_argument("--bench", action="store_true")
    return p.parse_args()

def main():
    args = parse_args()
    if args.bench:
        from usnica_gpu.benchmark import run_benchmark
        run_benchmark()
        return

    # droga
    if args.drug == "custom":
        drug = DrugProfile(name=f"custom_kN{args.k_n}_k2{args.k2}", k_n_factor=args.k_n, k2_factor=args.k2, k_plus_factor=args.k_plus, kdeg_factor=args.kdeg, gAbeta_factor=args.gAbeta, dose_uM=args.dose)
    else:
        drug = PRESETS[args.drug]

    cfg = SimConfig(n_neurons=args.neurons, n_voxels=args.voxels, chunk_size=args.chunk, dt_fast_ms=args.dt_fast, dt_slow_ms=args.dt_slow, use_fp16=args.fp16)
    print(f"\n=== Usnica 4.1 GPU ===\nNeurônios: {cfg.n_neurons:,}  Voxels: {cfg.n_voxels:,}  Chunk: {cfg.chunk_size:,}\nDroga: {drug.name} => {drug.effective()}\n")
    sim = UsnicaGPU(config=cfg, drug=drug)
    mem = sim.memory_estimate()
    print(f"Estimativa memória: denso FP32 {mem['dense_fp32_GB']:.1f} GB | denso FP16 {mem['dense_fp16_GB']:.1f} GB | chunk streaming {mem['chunk_GB']:.3f} GB + voxels {mem['voxel_GB']:.4f} GB  -> cabe na RTX 4060 8GB: {'SIM' if mem['chunk_GB']<7 else 'AJUSTE CHUNK'}")

    hist = sim.run(t_total_s=args.seconds, I_ext_mean=args.Iext, verbose=True)

    html, png, js = generate_report(hist, drug, cfg)
    print(f"\nRelatórios gerados:\n  HTML: {html}\n  PNG: {png}\n  JSON: {js}")
    print("\nAbra o HTML no navegador para ver o relatório completo.")

if __name__ == "__main__":
    main()

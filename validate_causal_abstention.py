"""Reproducible validation of Causal Energy-Gated Abstention (Eq. 5) on committed RAFE replay bundles.

Outputs:
  - causal_abstention_results.json
"""
from __future__ import annotations
import io
import json
import tarfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load_tar_selected(tpath: Path, want_fn):
    out = {}
    with tarfile.open(tpath, "r:gz") as tf:
        for m in tf:
            if m.isfile() and want_fn(m.name):
                out[m.name] = tf.extractfile(m).read()
    return out


def geo_gain_pct(mse_m: np.ndarray, mse_base: np.ndarray, series: np.ndarray, block: np.ndarray, floor: float = 1e-12):
    s_arr = np.asarray(series)
    b_arr = np.asarray(block)
    cells = sorted({(s_arr[i].item(), str(b_arr[i])) for i in range(len(s_arr))})
    logs = []
    for s, b in cells:
        mask = (s_arr == s) & (b_arr == b)
        em = max(float(np.mean(mse_m[mask])), floor)
        eb = max(float(np.mean(mse_base[mask])), floor)
        logs.append(np.log(em / eb))
    rho = float(np.exp(np.mean(logs)))
    return 100.0 * (1.0 - rho), rho


def query_mse(pred: np.ndarray, y_true: np.ndarray) -> np.ndarray:
    valid = np.isfinite(y_true)
    sq = np.where(valid, (pred - y_true) ** 2, 0.0)
    return sq.sum(axis=1) / np.maximum(valid.sum(axis=1), 1)


def causal_energy_gate(b_pred: np.ndarray, r_pred: np.ndarray, y_true: np.ndarray,
                       origin: np.ndarray, family: np.ndarray, H: int):
    """Strict per-origin causal abstention gate derived from Eq. (5):
    lambda_hat(t) = clip(sum_{tau+H<=t} B_tau / (sum_{tau+H<=t} A_tau + eps), 0, 1),
    defaulting to 0 (safe native fallback) prior to first matured continuation.
    """
    n = len(origin)
    d = r_pred - b_pred
    e = y_true - b_pred
    valid = np.isfinite(y_true)
    d_v = np.where(valid, d, 0.0)
    e_v = np.where(valid, e, 0.0)
    cnt = np.maximum(valid.sum(axis=1), 1)
    A_q = (d_v * d_v).sum(axis=1) / cnt
    B_q = (d_v * e_v).sum(axis=1) / cnt
    mat_t = origin + int(H)

    lambdas = np.zeros(n, dtype=np.float64)
    for fam in np.unique(family):
        idx = np.where(family == fam)[0]
        mat_f, A_f, B_f, orig_f = mat_t[idx], A_q[idx], B_q[idx], origin[idx]
        for k_i, gi in enumerate(idx):
            elig = mat_f <= orig_f[k_i]
            if np.any(elig):
                lambdas[gi] = float(np.clip(B_f[elig].sum() / (A_f[elig].sum() + 1e-8), 0.0, 1.0))
    return b_pred + lambdas[:, None] * d, lambdas


def run_validation():
    summary = {"cohorts_JK": [], "cohorts_B_to_I": []}

    # 1. Generalization bundle: Cohorts J & K (H in {16, 64, 128}, rolling)
    gen_tar = ROOT / "output/rafe_tool_v020/rafe_generalization_bundle.tar.gz"
    gen_files = load_tar_selected(
        gen_tar,
        lambda n: ("primary_snapshot/config.json" in n or "primary_snapshot/data/" in n or "primary_snapshot/predictions/" in n),
    )
    cfg = json.loads(gen_files["rafe-generalization/primary_snapshot/config.json"])
    for cohort in ["J", "K"]:
        for H in [16, 64, 128]:
            cases = [c for c in cfg["cases"] if c["cohort"] == cohort and c["H"] == H and c["policy"] == "rolling"]
            for bb, p_idx, m_list in [("bolt", 0, ["bolt_raf", "bolt_align"]), ("timesfm", 1, ["timesfm_raf", "timesfm_align"])]:
                for m in m_list:
                    raw_g, gate_g, lams = [], [], []
                    for c in cases:
                        zq = np.load(io.BytesIO(gen_files["rafe-generalization/primary_snapshot/" + c["queries"]]))
                        zt = np.load(io.BytesIO(gen_files["rafe-generalization/primary_snapshot/" + c["targets"]]))
                        zp = np.load(io.BytesIO(gen_files[f"rafe-generalization/primary_snapshot/predictions/{c['id']}__plugin{p_idx}.npz"]))
                        b_p, r_p, y = zp[f"{bb}_native"], zp[m], zt["target"]
                        g_p, lam = causal_energy_gate(b_p, r_p, y, zq["origin"], zq["family"], H)
                        rg, _ = geo_gain_pct(query_mse(r_p, y), query_mse(b_p, y), zq["series"], zq["block"])
                        gg, _ = geo_gain_pct(query_mse(g_p, y), query_mse(b_p, y), zq["series"], zq["block"])
                        raw_g.append(rg); gate_g.append(gg); lams.append(float(np.mean(lam)))
                    summary["cohorts_JK"].append({
                        "cohort": cohort, "H": H, "method": m,
                        "raw_gain_pct": round(float(np.mean(raw_g)), 2),
                        "gated_gain_pct": round(float(np.mean(gate_g)), 2),
                        "avg_lambda": round(float(np.mean(lams)), 3),
                    })

    # 2. Expansion bundle: Cohorts B, D, E, F, I (H=64, rolling)
    exp_tar = ROOT / "output/rafe_tool/rafe_expansion_bundle.tar.gz"
    cfg_raw = load_tar_selected(exp_tar, lambda n: n.endswith("config.json"))
    cfg_key = next(iter(cfg_raw))
    prefix = cfg_key.rsplit("config.json", 1)[0]
    cfg2 = json.loads(cfg_raw[cfg_key])
    roll_cases = [c for c in cfg2["cases"] if c["H"] == 64 and c["policy"] == "rolling"]
    want = set()
    for c in roll_cases:
        want.add(prefix + c["queries"])
        want.add(prefix + c["targets"])
        want.add(f"{prefix}predictions/{c['id']}__plugin0.npz")
        want.add(f"{prefix}predictions/{c['id']}__plugin1.npz")
    exp_files = load_tar_selected(exp_tar, lambda n: n in want)

    for cohort in sorted({c["cohort"] for c in roll_cases}):
        cases = [c for c in roll_cases if c["cohort"] == cohort]
        for bb, p_idx, m_list in [("bolt", 0, ["bolt_raf", "bolt_align"]), ("timesfm", 1, ["timesfm_raf", "timesfm_align"])]:
            for m in m_list:
                raw_g, gate_g, lams = [], [], []
                for c in cases:
                    pf = f"{prefix}predictions/{c['id']}__plugin{p_idx}.npz"
                    if pf not in exp_files:
                        continue
                    zp = np.load(io.BytesIO(exp_files[pf]))
                    if f"{bb}_native" not in zp.files or m not in zp.files:
                        continue
                    zq = np.load(io.BytesIO(exp_files[prefix + c["queries"]]))
                    zt = np.load(io.BytesIO(exp_files[prefix + c["targets"]]))
                    b_p, r_p, y = zp[f"{bb}_native"], zp[m], zt["target"]
                    g_p, lam = causal_energy_gate(b_p, r_p, y, zq["origin"], zq["family"], 64)
                    rg, _ = geo_gain_pct(query_mse(r_p, y), query_mse(b_p, y), zq["series"], zq["block"])
                    gg, _ = geo_gain_pct(query_mse(g_p, y), query_mse(b_p, y), zq["series"], zq["block"])
                    raw_g.append(rg); gate_g.append(gg); lams.append(float(np.mean(lam)))
                if raw_g:
                    summary["cohorts_B_to_I"].append({
                        "cohort": cohort, "H": 64, "method": m,
                        "raw_gain_pct": round(float(np.mean(raw_g)), 2),
                        "gated_gain_pct": round(float(np.mean(gate_g)), 2),
                        "avg_lambda": round(float(np.mean(lams)), 3),
                    })

    out_path = HERE / "causal_abstention_results.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {out_path} ({len(summary['cohorts_JK'])} JK rows, {len(summary['cohorts_B_to_I'])} B-I rows).")


if __name__ == "__main__":
    run_validation()

#!/usr/bin/env python3
"""
Analyze Shimano DH-C3000-1N (32-pole / 16-pole-pair) hub dynamo waveforms
captured with an Owon VDS1022I USB oscilloscope (5,000 samples = 20 divisions).

Outputs:
  - Console summary: frequency, road speed, True-RMS, peak, crest factor,
    harmonics (H1, H3, H5, THD), back-EMF constant K_e, and stator inductance L.
  - Plot: assets/dh-c3000-1n-oc-vs-22ohm.png
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# 1. HARDWARE & CAPTURE CONFIGURATION
# ==============================================================================
POLE_PAIRS = 16              # Verified 32 magnetic poles = 16 AC cycles / rev
WHEEL_CIRC_M = 2.18          # 700x38c tire circumference (m)
N_DIV_BUFFER = 20            # Owon VDS1022I 5,000-point buffer spans 20 horizontal div

# Load & DMM reference measurements (AoKoZo T28B True-RMS)
R_LOAD_OHM = 22.0            # External resistive load (Ohm)
R_DYN_DC_OHM = 2.05          # Dynamo winding DC resistance (2.0-2.1 Ohm)
R_TEST_LEAD_OHM = 1.55       # Fork cable (~0.15 Ohm) + temporary Dupont jumpers (~1.4 Ohm)
I_SC_50HZ_A = 0.400          # Short-circuit current plateau at 50 Hz (A_rms)
R_ISC_LOOP_OHM = 6.0         # Total DC resistance during I_sc test (dynamo + leads + DMM)
K_EDDY_OHM_PER_HZ = 0.05     # Effective series core/eddy-loss slope (0.05 +/- 0.05 Ohm/Hz)

DMM_OC_POINTS = [
    (49.6, 15.1),            # (f_elec [Hz], V_oc_rms [V])
    (82.0, 25.0),
]

# Capture metadata: (filename, label, timebase_ms_per_div, v_per_div)
CAPTURES = [
    ("Dynamo_output_OC.txt",         "Open Circuit (Fast)",  10.0, 5.0),
    ("Dynamo_output_22Ohm.txt",      "22 Ohm Load (Fast)",    5.0, 5.0),
    ("Dynamo_output_OC_slow.txt",    "Open Circuit (Slow)",  20.0, 2.0),
    ("Dynamo_output_22Ohm_slow.txt", "22 Ohm Load (Slow)",   10.0, 5.0),
]


# ==============================================================================
# 2. DATA LOADING & WAVEFORM ANALYSIS
# ==============================================================================
def load_owon_txt(filepath: Path) -> np.ndarray:
    """Load Owon VDS1022I .txt export (mV) and return voltage array in Volts."""
    vals = []
    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2 and parts[0].isdigit():
                vals.append(float(parts[1]) * 1e-3)
    return np.asarray(vals, dtype=float)


def analyze_waveform(v: np.ndarray, ms_per_div: float) -> dict:
    """Extract frequency, True-RMS, peak, crest factor, and odd harmonics."""
    total_time_s = (ms_per_div * 1e-3) * N_DIV_BUFFER
    fs_hz = len(v) / total_time_s
    t_ms = np.arange(len(v)) / fs_hz * 1e3

    # Mild smoothing solely for robust positive-going zero-crossing detection
    vs = np.convolve(v, np.ones(11) / 11.0, mode="same")
    raw_zc = np.where((vs[:-1] <= 0.0) & (vs[1:] > 0.0))[0]
    zc = []
    for idx in raw_zc:
        if not zc or idx - zc[-1] > 100:
            zc.append(idx)
    zc = np.asarray(zc)

    # Compute RMS and FFT over an exact integer number of electrical cycles
    v_cyc = v[zc[0]:zc[-1]]
    n_cyc = len(zc) - 1
    mean_period_s = (zc[-1] - zc[0]) / (n_cyc * fs_hz)
    f_elec = 1.0 / mean_period_s
    speed_kmh = (f_elec / POLE_PAIRS) * WHEEL_CIRC_M * 3.6

    v_rms = float(np.sqrt(np.mean(v_cyc ** 2)))
    v_pk = 0.5 * float(np.max(v_cyc) - np.min(v_cyc))
    crest = v_pk / v_rms

    fft_mag = np.abs(np.fft.rfft(v_cyc)) * 2.0 / len(v_cyc)
    h1_pk = float(fft_mag[n_cyc])
    h3_pct = float(fft_mag[3 * n_cyc] / h1_pk * 100.0)
    h5_pct = float(fft_mag[5 * n_cyc] / h1_pk * 100.0)
    h7_pct = float(fft_mag[7 * n_cyc] / h1_pk * 100.0)
    thd_pct = float(np.sqrt(h3_pct**2 + h5_pct**2 + h7_pct**2))

    return {
        "t_ms": t_ms,
        "v": v,
        "zc": zc,
        "fs_hz": fs_hz,
        "f_elec": f_elec,
        "speed_kmh": speed_kmh,
        "v_rms": v_rms,
        "v_pk": v_pk,
        "crest": crest,
        "h1_rms": h1_pk / np.sqrt(2.0),
        "h3_pct": h3_pct,
        "h5_pct": h5_pct,
        "thd_pct": thd_pct,
    }


def extract_normalized_cycle(res: dict, n_pts: int = 361) -> tuple[np.ndarray, np.ndarray]:
    """Return one clean electrical cycle resampled over 0..360 deg, normalized to V_rms."""
    i0, i1 = res["zc"][1], res["zc"][2]
    cyc = res["v"][i0:i1]
    v_rms = np.sqrt(np.mean(cyc ** 2))
    deg_old = np.linspace(0.0, 360.0, len(cyc), endpoint=False)
    deg_new = np.linspace(0.0, 360.0, n_pts)
    y_norm = np.interp(deg_new, np.append(deg_old, 360.0), np.append(cyc, cyc[0])) / v_rms
    return deg_new, y_norm


# ==============================================================================
# 3. MAIN EXECUTION & PLOTTING
# ==============================================================================
def main():
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent if script_dir.name == "scripts" else script_dir
    data_dir = repo_root / "data" if (repo_root / "data").exists() else repo_root
    assets_dir = repo_root / "assets" if (repo_root / "data").exists() else repo_root
    assets_dir.mkdir(parents=True, exist_ok=True)

    results = {}
    print(f"{'Capture':28s} | {'Fs':>6s} | {'f_elec':>7s} | {'Speed':>9s} | {'V_rms':>6s} | {'V_pk':>6s} | {'CF':>4s} | {'H3':>5s} | {'THD':>5s}")
    print("-" * 102)

    for fname, label, ms_div, v_div in CAPTURES:
        v = load_owon_txt(data_dir / fname)
        res = analyze_waveform(v, ms_div)
        res["label"] = label
        res["ms_div"] = ms_div
        res["v_div"] = v_div
        results[fname] = res
        print(
            f"{fname:28s} | {res['fs_hz']/1e3:4.1f}k | {res['f_elec']:5.2f}Hz | "
            f"{res['speed_kmh']:5.1f}km/h | {res['v_rms']:5.2f}V | {res['v_pk']:5.2f}V | "
            f"{res['crest']:4.2f} | {res['h3_pct']:4.1f}% | {res['thd_pct']:4.1f}%"
        )

    # Derived electrical parameters
    oc_fast = results["Dynamo_output_OC.txt"]
    ld_fast = results["Dynamo_output_22Ohm.txt"]
    oc_slow = results["Dynamo_output_OC_slow.txt"]
    ld_slow = results["Dynamo_output_22Ohm_slow.txt"]

    ke_scope = oc_fast["v_rms"] / oc_fast["f_elec"]
    ke_dmm = np.mean([v / f for f, v in DMM_OC_POINTS])
    ke_h1 = oc_fast["h1_rms"] / oc_fast["f_elec"]

    # Stator inductance L from 50 Hz I_sc plateau and 22 Ohm fast capture
    z_sc_50 = (ke_h1 * 50.0) / I_SC_50HZ_A
    r_sc_50 = R_ISC_LOOP_OHM + K_EDDY_OHM_PER_HZ * 50.0
    l_from_isc_mh = np.sqrt(z_sc_50**2 - r_sc_50**2) / (2.0 * np.pi * 50.0) * 1e3

    z_22_fast = R_LOAD_OHM * (ke_h1 * ld_fast["f_elec"]) / ld_fast["h1_rms"]
    r_22_fast = R_LOAD_OHM + R_DYN_DC_OHM + R_TEST_LEAD_OHM + K_EDDY_OHM_PER_HZ * ld_fast["f_elec"]
    l_from_22_mh = np.sqrt(z_22_fast**2 - r_22_fast**2) / (2.0 * np.pi * ld_fast["f_elec"]) * 1e3

    print("\n--- Derived Shimano DH-C3000-1N Parameters (32 poles / 16 pole pairs) ---")
    print(f"Back-EMF constant K_e (Owon OC fast) : {ke_scope:.4f} V_rms/Hz")
    print(f"Back-EMF constant K_e (DMM 49.6/82Hz): {ke_dmm:.4f} V_rms/Hz")
    print(f"Fundamental K_e,1                    : {ke_h1:.4f} V_rms/Hz")
    print(f"Stator inductance L (from 50 Hz I_sc): {l_from_isc_mh:.1f} mH (at k_eddy={K_EDDY_OHM_PER_HZ} Ohm/Hz)")
    print(f"Stator inductance L (from 22 Ohm)    : {l_from_22_mh:.1f} mH")

    # ==========================================================================
    # 3-PANEL FIGURE: FAST, SLOW (DUAL RAW-TIME AXES), AND NORMALIZED SHAPE
    # ==========================================================================
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 11.2))

    def plot_dual_timebase(ax_bot, res_oc, res_ld, title, ylim, n_cycles=3):
        # Bottom x-axis: Open-Circuit raw time (ms) over exactly n_cycles
        t_oc0 = res_oc["t_ms"][res_oc["zc"][0]]
        t_oc_end = res_oc["t_ms"][res_oc["zc"][n_cycles]] - t_oc0
        t_oc = res_oc["t_ms"] - t_oc0
        m_oc = (t_oc >= 0.0) & (t_oc <= t_oc_end)
        l1, = ax_bot.plot(
            t_oc[m_oc], res_oc["v"][m_oc], color="#d62728", lw=1.7,
            label=(
                f"{res_oc['label']}: {res_oc['f_elec']:.1f} Hz ({res_oc['speed_kmh']:.1f} km/h), "
                f"{res_oc['v_rms']:.2f} V_rms, {res_oc['v_pk']:.1f} V_pk (H3={res_oc['h3_pct']:.1f}%)"
            ),
        )
        ax_bot.axhline(0, color="gray", lw=0.7, alpha=0.6)
        ax_bot.set_xlim(0.0, t_oc_end)
        ax_bot.set_ylim(*ylim)
        ax_bot.set_xlabel("Open-Circuit Time (ms)  [3 cycles]", color="#d62728")
        ax_bot.tick_params(axis="x", colors="#d62728")
        ax_bot.set_ylabel("Voltage (V)")
        ax_bot.grid(True, alpha=0.3)

        # Top x-axis: 22 Ohm Load raw time (ms) over exactly n_cycles
        ax_top = ax_bot.twiny()
        t_ld0 = res_ld["t_ms"][res_ld["zc"][0]]
        t_ld_end = res_ld["t_ms"][res_ld["zc"][n_cycles]] - t_ld0
        t_ld = res_ld["t_ms"] - t_ld0
        m_ld = (t_ld >= 0.0) & (t_ld <= t_ld_end)
        l2, = ax_top.plot(
            t_ld[m_ld], res_ld["v"][m_ld], color="#1f77b4", lw=1.7,
            label=(
                f"{res_ld['label']}: {res_ld['f_elec']:.1f} Hz ({res_ld['speed_kmh']:.1f} km/h), "
                f"{res_ld['v_rms']:.2f} V_rms, {res_ld['v_pk']:.1f} V_pk (H3={res_ld['h3_pct']:.1f}%)"
            ),
        )
        ax_top.set_xlim(0.0, t_ld_end)
        ax_top.set_xlabel("22 Ohm Load Time (ms)  [3 cycles]", color="#1f77b4")
        ax_top.tick_params(axis="x", colors="#1f77b4")
        ax_top.set_title(title, pad=10)
        ax_bot.legend([l1, l2], [l1.get_label(), l2.get_label()], loc="upper right", fontsize=8.6)

    # Panel 1: Fast speed (~44 Hz / ~21.6 km/h)
    plot_dual_timebase(
        axes[0], oc_fast, ld_fast,
        "1. Shimano DH-C3000-1N (32-Pole): Open-Circuit vs. 22 Ohm Load (Fast, ~44 Hz)",
        ylim=(-27, 35), n_cycles=3,
    )

    # Panel 2: Slow speed (~16.5-19.5 Hz / ~8-10 km/h coast-down)
    plot_dual_timebase(
        axes[1], oc_slow, ld_slow,
        "2. Open-Circuit vs. 22 Ohm Load (Slow Coast-Down, ~16.5-19.5 Hz)",
        ylim=(-11, 14), n_cycles=3,
    )

    # Panel 3: Normalized single electrical cycle vs. pure sine
    deg, yn_oc = extract_normalized_cycle(oc_fast)
    _, yn_22 = extract_normalized_cycle(ld_fast)
    yn_sine = np.sqrt(2.0) * np.sin(np.radians(deg))

    axes[2].plot(deg, yn_oc, color="#d62728", lw=2.0, label=f"Open Circuit (CF={oc_fast['crest']:.2f}, H3={oc_fast['h3_pct']:.1f}%)")
    axes[2].plot(deg, yn_22, color="#1f77b4", lw=2.0, label=f"22 Ohm Load (CF={ld_fast['crest']:.2f}, H3={ld_fast['h3_pct']:.1f}%)")
    axes[2].plot(deg, yn_sine, color="#333333", ls="--", lw=1.4, label="Ideal Pure Sine (CF=1.41, H3=0%)")
    axes[2].axhline(0, color="gray", lw=0.7, alpha=0.6)
    axes[2].set_title("3. Single Electrical Cycle Normalized to V_rms (Inductive Low-Pass Filtering of 3rd Harmonic)")
    axes[2].set_xlabel("Electrical Phase Angle (degrees)")
    axes[2].set_ylabel("Normalized Voltage (V / V_rms)")
    axes[2].set_xlim(0, 360)
    axes[2].set_xticks(np.arange(0, 361, 45))
    axes[2].set_ylim(-2.05, 2.35)
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(loc="upper right", fontsize=8.8)

    plt.tight_layout()
    out_path = assets_dir / "dh-c3000-1n-oc-vs-22ohm.png"
    plt.savefig(out_path, dpi=160)
    print(f"\nSaved figure: {out_path}")


if __name__ == "__main__":
    main()
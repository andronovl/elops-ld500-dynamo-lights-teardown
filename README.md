# Decathlon Elops LD 500 Electrical System — Teardown & Characterization
**Shimano DH-C3000-1N Hub Dynamo (32-Pole) · Decathlon Elops Front Light `866896` (`m8667090` / `K2028`) · Decathlon Elops Rear Light `866901` (`m8667091` / `K2029`)**

> **Key Findings (TL;DR — Tested Retail Unit)**
> - **Shimano DH-C3000-1N (6 V / 1.5 W):** Verified **32 magnetic poles (16 pole pairs)**, back-EMF constant `K_e = 0.3047 V_rms/Hz`, estimated stator inductance `L ≈ 115 mH` (`110–118 mH`), DC winding resistance `2.0–2.1 Ω`, flat short-circuit current `I_sc = 400 mA_rms`, and a strongly non-sinusoidal open-circuit waveform (`21.5%` 3rd harmonic, `1.80` crest factor). **No internal voltage regulator and no inline SM-DH10 clamp in the tested fork harness.**
> - **Decathlon Elops Front Light (`866896` / SKU `8667090`, `K 2028` / `TP LBi 21095`, 30 lux):** Passive Schottky bridge + `8.5 Ω` (`6 × 51 Ω`) resistor ballast + `0.47 F / 5.5 V` standlight supercapacitor, with **no overvoltage clamp in the `OFF` state**. Paired with the unclamped `DH-C3000-1N` on the tested Elops LD 500, riding with `SW1` switched `OFF` exposes the `5.5 V` supercapacitor to `~24 V` at `22 km/h` and `> 40 V` at `40 km/h` (and overheats the `0603` `1 kΩ` input resistor above `~16 km/h`). **To protect the front light on an unclamped dynamo, keep `SW1` permanently `ON` or add an external `~6 V` AC shunt clamp (e.g., Shimano `SM-DH10`).**
> - **Decathlon Elops Rear Light (`866901` / SKU `8667091`, `K 2029` / `TP RBi 21094`, PCB `5107-0181 rev 3B`):** Regulated `6–12 V AC/DC` (`0.5 W`, 3 cd) lamp using a discrete 3-transistor PNP linear regulator, `0.47 F / 5.5 V` supercapacitor (powers 1 of 4 LEDs as a 4-minute standlight via dual-fed `BAT54C` OR-ing), and 4 red SMD LEDs (3 flat + 1 dome lens) behind molded optical diffusers.

---

## 1. Test Platform: Decathlon Elops LD 500

All components characterized on this page were taken from a brand-new [**Decathlon Elops LD 500** city/commuter bicycle](https://www.decathlon.fr/p/velo-ville-longue-distance-500-cadre-haut/305016/c33m8526940) (purchased new at Decathlon France; mechanical performance was not characterized—summary specs below are from Decathlon's official specification sheet):

- **Frame & Fork:** 6061 aluminum frame (`~2.1 kg` in size M), rigid steel fork; total bike weight `~14.4–14.5 kg` (size M).
- **Drivetrain & Brakes:** `1×9` Microshift (`36T` chainring, `11–36T` cassette), V-brake rim brakes.
- **Wheels & Tires:** `28"` (`700×38c` / `38-622`) double-wall aluminum rims, 32 spokes, tire circumference **`C = 2.18 m`**.
- **Factory Lighting System (actually installed components on the tested unit; differ from the website description):**
  - **Hub Dynamo:** Shimano **DH-C3000-1N** (`6 V / 1.5 W`).
  - **Front Light:** [Decathlon Elops 30 Lux Dynamo Front Light (`335385` / `m8667090`, housing `866896`)](https://www.decathlon.fr/p/lumiere-av-30lux-elops-ld/335385/m8667090), wired directly to the hub via an internal fork cable.
  - **Rear Light:** [Decathlon Elops Dynamo & E-Bike Rear Light (`335348` / `m8667091`, housing `866901`)](https://www.decathlon.fr/p/eclairage-arriere-dynamo-et-ebike/335348/m8667091), fed from the front headlight's rectified DC output.

---

## 2. Hub Dynamo: Shimano DH-C3000-1N (6 V / 1.5 W)

![Shimano DH-C3000-1N installed on the front wheel axle](assets/DH-C3000-1N-wheel.webp)

Shimano's datasheet only lists nominal `6 V / 1.5 W` output, bolt-on `100 mm` O.L.D. axle, and `32`/`36` spoke-hole options—it omits pole count, inductance, winding resistance, and waveform harmonics. All measurements below were taken at the front headlight connector (characterizing both the hub and factory fork harness) using an **Owon VDS1022I** isolated USB oscilloscope and an **AoKoZo T28B** True-RMS multimeter, with the wheel driven by hand (single-revolution & coast-down tests) and a rotary multi-tool against the tire (`~44–82 Hz` electrical).

### 2.1 Measured & Estimated Electrical Specifications

| Parameter | Value | Status / Method |
| :--- | :--- | :--- |
| **Magnetic Poles / Pole Pairs** | **32 poles (16 pole pairs)** | **Measured** — direct 1-revolution scope capture (`16` full AC cycles / `360°`) |
| **Frequency vs. Road Speed (`C = 2.18 m`)** | **`f_elec = 2.0387 × v_kmh` Hz** | Derived from 16 pole pairs (`v_kmh = 0.4905 × f_elec`; `136.25 mm` / cycle) |
| **Back-EMF Constant (`K_e`, True-RMS)** | **`0.3047 V_rms / Hz`** | **Measured** — `< 0.1%` agreement across DMM (`49.6` & `82.0 Hz`) and Owon (`44.2 Hz`) |
| **Open-Circuit Peak Scaling** | **`0.548 V_pk / Hz`** | **Measured** — crest factor **`1.80`** (vs. `1.414` for pure sine) |
| **Open-Circuit Harmonics** | **`H3 = 21.5%`, `H5 = 3.4%`, `THD = 21.9%`** | **Measured** — integer-cycle FFT; identical at slow (`16.5 Hz`) & fast (`44.2 Hz`) speed |
| **DC Winding Resistance (`R_cu`)** | **`2.0–2.1 Ω`** *(hub pins)* | **Measured** — `2.1–2.2 Ω` at headlight connector (`~0.1–0.2 Ω` fork cable loop) |
| **Stator Inductance (`L`)** | **`~115 mH`** *(range `110–118 mH`)* | **Estimated** — solved jointly from `50 Hz` `I_sc` and `22 Ω` load captures |
| **Short-Circuit Current (`I_sc`)** | **`400 mA_rms`** | **Measured** — flat inductive current-limiting plateau from low speed through `> 50 Hz` |
| **Eddy / Core Loss Term (`k_eddy`)** | **`~0.05 ± 0.05 Ω/Hz`** *(range `0.02–0.10`)* | **Estimated** — effective series loss slope; wide uncertainty from amplitude-only data (§2.3) |
| **Internal / Inline Voltage Clamp** | **None** | **Measured** — open-circuit peaks reach `±24.2 V` @ `21.7 km/h` (`44.2 Hz`) and `~45 V` @ `40.2 km/h` (`82.0 Hz`) |

### 2.2 Waveforms & Raw Captures

1. **Single Wheel Revolution (Pole Count):** Rotating the wheel from rest through exactly one `360°` revolution produces **16 positive peaks and 16 negative troughs** = **16 pole pairs (32 magnetic poles)**—not 28 poles as often assumed for Shimano hubs.
   ![Single wheel revolution waveform](assets/dh-c3000-1n-single-rev-32poles.png)

2. **Open-Circuit vs. `22 Ω` Resistive Load (Two Speeds):**
   - **Open-circuit (`44.2 Hz` / `21.7 km/h`):** `13.46 V_rms`, `±24.20 V_pk` (crest factor `1.80`, `H3 = 21.5%`). At coast-down (`16.5 Hz` / `8.1 km/h`): `5.09 V_rms`, `±9.12 V_pk` (crest factor `1.79`, `H3 = 21.4%`).
   - **Loaded with `22 Ω` (`43.9 Hz` / `21.5 km/h`):** `7.19 V_rms`, `±10.70 V_pk` (crest factor `1.49`, `H3` drops from `21.5%` to **`7.7%`**). At coast-down (`19.5 Hz` / `9.6 km/h`): `4.27 V_rms`, `±6.64 V_pk` (`CF = 1.55`, `H3 = 13.1%`). The hub's `~115 mH` stator inductance acts as a first-order low-pass filter (`X_L(3f) = 3 × X_L(f)`), restoring a near-sinusoid under load.
   - **High-speed DMM open-circuit check:** `15.1 V_rms` @ `49.6 Hz` (`24.3 km/h`, `0.3044 V/Hz`) and `25.0 V_rms` @ `82.0 Hz` (`40.2 km/h`, `0.3049 V/Hz`).
   ![Open-circuit vs 22 Ohm waveforms](assets/dh-c3000-1n-oc-vs-22ohm.png)

- **Raw Oscilloscope Captures:** [`Dynamo_output_OC.txt`](data/Dynamo_output_OC.txt) · [`Dynamo_output_OC_slow.txt`](data/Dynamo_output_OC_slow.txt) · [`Dynamo_output_22Ohm.txt`](data/Dynamo_output_22Ohm.txt) · [`Dynamo_output_22Ohm_slow.txt`](data/Dynamo_output_22Ohm_slow.txt)
- **Analysis & Modeling Script:** [`scripts/analyze_dynamo_waveforms.py`](scripts/analyze_dynamo_waveforms.py) *(extracts frequency, RMS, peak, crest factor, integer-cycle FFT harmonics `H1`/`H3`/`H5`/`THD`, `K_e`, and `L`, and generates the figure above)*.

### 2.3 Equivalent Circuit & Parameter Extraction Equations

At electrical frequency `f = (v_kmh / 3.6 / C) × 16`, the hub behaves as a speed-proportional EMF source behind its copper resistance, core-loss term, and stator inductance:

- **Open-circuit EMF:** `E_rms(f) = K_e × f = 0.3047 × f` (fundamental component `E_1,rms = 0.2975 × f`, plus `21.5%` 3rd harmonic in phase at the peaks).
- **Series impedance:** `|Z_int(f)| = sqrt((R_cu + k_eddy × f)² + (2π f L)²)`
- **Asymptotic short-circuit current:** `I_sc(∞) = K_e,1 / sqrt(k_eddy² + (2π L)²) ≈ 400 mA_rms` (corresponding to `L ≈ 115–118 mH`, matching the flat `400 mA_rms` plateau measured above low speeds).
- **Note on `k_eddy` uncertainty:** Because `R_eddy` (`~1–5 Ω` at `44–50 Hz`) sits in quadrature with `30–36 Ω` of inductive reactance, amplitude-only measurements (`I_sc` + `22 Ω`) constrain `L` tightly (`115 ± 3 mH`) while leaving `k_eddy` bounded broadly at `0.05 ± 0.05 Ω/Hz`. Measuring the voltage–current phase angle simultaneously on two scope channels is required to pin `k_eddy` below `±10%`.

---

## 3. Front Headlight: Decathlon Elops `866896` (SKU `8667090`)

### 3.1 Identification, Optics & Disassembly
- **Product Page:** [Decathlon — Lumière AV 30 Lux Elops LD (`335385` / `m8667090`)](https://www.decathlon.fr/p/lumiere-av-30lux-elops-ld/335385/m8667090)
- **Housing Markings:** `MODEL: 866896`, `K 2028` (German StVZO KBA approval), `TP LBi 21095` (French UTAC front-lamp homologation), `30 lux` (@ `10 m` = `3000 cd`), Made in Finland.
- **Optics & Construction:** Plastic housing with StVZO cutoff reflector, single high-power white SMD LED (estimated `V_f ≈ 2.8–3.0 V` at riding current from the measured `~3.8–3.9 V` DC bus across LED + `8.5 Ω` at `100–140 mA`) mounted on a split copper thermal plane, top DPDT latching pushbutton (`SW1`), and a 4-pin rear connector (`Pin 1`: Dynamo live, `Pin 2`: Dynamo GND [white stripe], `Pin 3`: Switched rectified DC+ to rear light, `Pin 4`: Rectified DC− to rear light [white stripe]). The harness uses a **4-pin JST-XH** (`2.50 mm` pitch, `7.5 mm` outer pin span) female connector.
- **Disassembly:** Opens non-destructively by prying via the notch on top of the housing and removing the front transparent lens, which retains the reflector and PCB.

| Exterior: Rear Labels<br>Front Lens & Reflector Opened | PCB: Component Side <br>LED Side |
| :---: | :---: |
| ![Decathlon Elops 866896 exterior labels](assets/Front_866896_back_labels.webp) ![Decathlon Elops 866896 opened lens](assets/Front_866896_glass_opened.webp) | ![Decathlon Elops 866896 PCB component side](assets/Front_866896_PCB_1.webp) ![Decathlon Elops 866896 PCB LED side](assets/Front_866896_PCB_2.webp) |

### 3.2 Traced BOM & Schematic
- **KiCad Schematic Source:** [`schematics/front_866896_stock.kicad_sch`](schematics/front_866896_stock.kicad_sch)
- **`D1–D4` (`4 × B5819W`, marking `SL M1`, SOD-123):** Full-wave Schottky bridge rectifier (`~0.55–0.60 V` total drop).
- **`R_f` (`1.00 kΩ`, marking `01B`, 0603) & `C_in` (SMD MLCC):** Wired in parallel across the `AC1–AC2` input (ahead of the bridge), acting as an RF/EMI filter and RLC damper without draining the standlight supercapacitor.
- **`C_sc` (`0.47 F / 5.5 V` blue coin supercapacitor) + `D5` (Nexperia `BAS21`, marking `JSt 52`, SOT-23) + `R_dis` (`100 Ω`, `01A`) + `R_chg` (`10 Ω`, `01X`):** Common-positive passive standlight network with `C_sc+` tied permanently to `V_RECT+`; `C_sc−` charges rapidly to `V_RECT−` via `R_chg` (`10 Ω`) + `D5` (`BAS21`), and discharges at stops via `SW1` → `D_LED1` → `R_dis` (`100 Ω`, wired directly to `D_LED1`'s cathode, bypassing `R1–R6` while `D5` blocks reverse current).
- **`SW1` (DPDT Latching Pushbutton):** Both poles are wired in parallel (acting as a single SPST switch; the two upper throw pins are unused), connecting `V_RECT+` to `REAR_DC+` (Pin 3) and **`D_LED1`**'s anode when `ON`.
- **`R1–R6` (`6 × 51R0`, `51.0 Ω`, 1206, all 6 in parallel):** **`8.50 Ω`** nominal (`8.3 Ω` measured in-circuit, `1.5 W` combined) low-side ballast resistor between **`D_LED1`**'s cathode and `V_RECT−`.

<p align="center">
  <img src="assets/front-866896-schematic.svg" alt="Decathlon Elops 866896 traced schematic" width="850">
</p>

### 3.3 Functioning & Observed `OFF`-State Overvoltage Risk (Tested Unit)
- **Normal `ON` operation:** When `SW1` is closed, the white LED + `8.5 Ω` ballast clamps the rectified dynamo bus to `~3.8–4.4 V` DC (`~100–250 mA`), keeping the `0.47 F` supercapacitor below `5.5 V` and feeding `~3.8 V` DC to the rear light on Pins `3–4`.
- **Observed `OFF`-state behavior on the tested unit:** Bench testing the open PCB directly across the supercapacitor pins confirmed **there is no Zener, TVS, or shunt overvoltage clamp anywhere on this PCB**. With `SW1` switched `OFF`, the bridge rectifier remains connected to `C_sc` while `R_f` (`1.00 kΩ`, `0603`) sits directly across `AC1–AC2`—pushing `V_cap` past its `5.5 V` rating at just `5.81 V` DC input (`6.3 mA` total draw: `5.8 mA` in `R_f` + `~0.5 mA` supercap soakage). Because the bridge rectifies the `1.80` crest-factor AC peaks (`0.548 V_pk/Hz`), `C_sc` exceeds `5.5 V` at just **`~5.2–5.4 km/h`** (`~10.6 Hz`, essentially walking speed). In parallel, riding `OFF` above **`~16 km/h`** (`> 10 V_rms`) exceeds a standard `0603` resistor's `0.10 W` rating on `R_f`, dissipating **`~180 mW` at `22 km/h`**, **`~240 mW` at `25 km/h`**, **`~340 mW` at `30 km/h`**, and **`~610 mW` at `40 km/h`** (`> 6×` rating) inside the sealed plastic housing—risking thermal resistance drift, solder-joint stress, or burnout.

> [!CAUTION]
> Because the tested fork harness also contained **no inline overvoltage protector** (such as a Shimano `SM-DH10`), riding this unit with `SW1` switched `OFF` exposes the `5.5 V` supercapacitor to **`~23.6 V` DC at `21.7 km/h`**, **`~27 V` DC at `25 km/h`**, and **`> 40 V` DC at `40 km/h`** (`4×–8×` overvoltage), while simultaneously overheating `R_f`. **On an unclamped hub dynamo, keeping `SW1` permanently `ON` or installing an external `~6 V` AC shunt clamp (e.g., Shimano `SM-DH10`) is strongly recommended to protect both the supercapacitor and `R_f`.**

---

## 4. Rear Taillight: Decathlon Elops `866901` (SKU `8667091`)

### 4.1 Identification, Red LEDs & Optical Diffusers
- **Product Page:** [Decathlon — Éclairage Arrière Dynamo et E-Bike (`335348` / `m8667091`)](https://www.decathlon.fr/p/eclairage-arriere-dynamo-et-ebike/335348/m8667091)
- **Housing & PCB Markings:** `MODEL: 866901`, `K 2029` (German StVZO KBA approval), `TP RBi 21094` (French UTAC rear-lamp homologation), `6 V (6 V–12 V) 0.5 W AC/DC`, `3 cd`, `220° × 20°`, arrow + `47045` (supplier/orientation code), `ABS+TPE` (housing polymer), PCB **`5107-0181 rev 3B`**.
- **LEDs & Diffuser Optics:** Four red SMD LEDs (typical `V_f ≈ 1.85–1.95 V` each)—three flat-package LEDs and one domed-lens LED (second from the top)—mounted behind molded clear/red acrylic optical light-guide diffusers that spread the beam across a `220°` horizontal wrap and `20°` vertical band (`Ω ≈ 1.33 sr`, estimated `~40–80 mW` total optical LED power to meet the `3 cd` StVZO spec). The circular bulge on the rear `ABS+TPE` housing holds the `0.47 F / 5.5 V` coin supercapacitor.
- **Disassembly & Mounting:** Opens non-destructively by prying between the black base and the front red diffuser, which retains the reflector and PCB. On the tested new unit, one of the molded plastic fender-mounting screw bosses was found already cracked upon first removal, suggesting limited mechanical margin against assembly torque and mudguard vibration.  

![Decathlon Elops 866901 teardown views](assets/Rear-866901.webp)
*Decathlon Elops 866901: back labels; front diffuser with standlight ON at stop; view of the four red LEDs with diffuser removed; angled view showing the spherical dome lens on the second LED; component side of PCB `5107-0181 rev 3B`.*

### 4.2 Traced BOM & Schematic
- **KiCad Schematic Source:** [`schematics/rear_866901_stock.kicad_sch`](schematics/rear_866901_stock.kicad_sch)
- **`J1` (3-Pin White Header):** Outer two pins (`Pin 1`, `Pin 3`) carry polarity-insensitive AC/DC input; center pin (`Pin 2`) is unconnected.
- **`D1–D4` (`4 × B5819W`, marking `SL`):** Full-wave Schottky bridge rectifier generating floating `V_RECT+` and `V_RECT−` rails, bypassed by **`C1`** (`0603` SMD MLCC, `1.5 × 0.7 mm`).
- **Discrete 3-Transistor PNP Linear Regulator (LDO):** **`Q1`** (`BCP51-16`, SOT-223 PNP pass transistor) driven directly at its base by **`Q2`** (`BC817-25`, marking `6BW`), biased via **`R_fb = 100 kΩ`** (`01D`). **`Q3`** (`BC848C`, marking `K1M`) shunts `Q2`'s base when `V_REG` exceeds Zener **`D_Z1`** (`WA`) + `V_BE` (with **`R_dz1 = 1.5 kΩ`**, marking `18B`, from `Q3` base to `V_RECT−`). **`C2`** (`1206` SMD MLCC, `3.1 × 1.6 mm`) provides loop-stability decoupling across `V_REG` to `V_RECT−`.
- **Supply-Only LED Branches (from `V_REG`):**
  - **`R1 = 390 Ω`** (`391`) $\to$ **`D_LED1`** (flat red LED)
  - **`R2 = 390 Ω`** (`391`) $\to$ **`D_LED2`** (flat red LED)
  - **`R3 = 232 Ω`** (`36A` EIA-96) $\to$ **`D_LED3`** (domed-lens red LED)
- **Dual-Fed Standlight LED & Supercapacitor Network:**
  - **`D5` (`BAT54C`, marking `L43`, single diode used) + `R4 = 180 Ω`** (`181`): Riding-mode feed from `V_REG` to **`D_LED4`** (flat red standlight LED).
  - **`D6` (`BAT54C`, marking `L43`, single diode used) $\to$ `C_sc1` (`0.47 F / 5.5 V`) $\to$ `R5 = 390 Ω`** (`391`) $\to$ **`D_LED4`**: Charges `C_sc1` from `V_REG` while riding and blocks backfeed when stopped, supplying a second parallel current to `D_LED4` while riding (`180 Ω || 390 Ω`) and sustaining `D_LED4` alone via `390 Ω` during stops (4-minute standlight).

<p align="center">
  <img src="assets/rear-866901-schematic.svg" alt="Decathlon Elops 866901 traced schematic" width="850">
</p>

### 4.3 Measured Electrical Characteristics & Functioning

Steady-state DC bench sweep on the stock `866901` rear light (`C_sc1` settled):

| DC Input Voltage (`J1`) | Measured Steady Current | Input Power | Observed Behavior |
| :---: | :---: | :---: | :--- |
| **`2.7 V`** | **`9.5 mA`** | `26 mW` | Dim, still usable at night |
| **`4.5 V`** | **`44 mA`** | `198 mW` | Normal riding brightness (all 4 LEDs lit) |
| **`5.2 V`** | **`60 mA`** | `312 mW` | Bright (all 4 LEDs lit) |
| **`6.5 V`** | **`100 mA`** | `650 mW` | Brightness stops increasing (reaches internal PNP LDO regulation ceiling) |

- **PNP LDO Dropout-Current Quirk:** Comparing the measured input current against the traced LED resistor network (`390 Ω`, `390 Ω`, `232 Ω`, `180 Ω || 390 Ω`) shows that below the `~6.5 V` regulation knee (`Q3` OFF), **`~4–20 mA` of extra "ground-pin" current** flows straight from `V_RECT+` through `Q1`'s emitter–base junction and `Q2` (`BC817-25`, $h_{FE} \approx 250\text{–}350$) to `V_RECT−`, because `R_fb` (`100 kΩ`) drives `Q2` wide open with no collector-limiting resistor. Once `V_in` exceeds `~6.5 V`, `Q3` throttles `Q2` back so `V_REG` stays regulated across the `6–12 V` rated range.
- **Functioning & Efficiency Conclusion:** Unlike the front light, the `866901` rear taillight is properly protected across `6–12 V` AC/DC by its discrete PNP LDO, protecting `C_sc1`. However, driving four `~1.9 V` red LEDs in parallel behind a Schottky bridge, linear pass transistor, and unbuffered `Q2` base-drive current limits electrical efficiency to **`~28–32%` at `5–6 V`** (and **`~16%` at `12 V`**). For custom `5 V` DC bicycle charger builds, stripping the bridge/LDO/supercap and rewiring the four LEDs into **2S2P** (`2 × 100 Ω` series resistors) raises electrical efficiency to **`~75–83%`** at `~24 mA` (`~120 mW` steady).

---

## Disclaimer
This repository documents independent, non-commercial bench measurements and PCB inspections performed on a single retail-purchased unit. It is not affiliated with, endorsed by, or sponsored by Decathlon or Shimano. Specifications may vary across production batches. Modifying bicycle lighting might void manufacturer warranty and road-use homologations (StVZO / UTAC).

## License & Citation
All measurements, raw oscilloscope captures, and traced schematics are released under **CC BY 4.0** (scripts under **MIT**). If you reuse these parameters for a dynamo charger or lighting design, a link back to this repository is appreciated.
"""Deterministic integrated photonics calculator for pic-insight (zero third-party dependencies).

Eliminates LLM arithmetic, unit-conversion, and stopband/monotonicity errors during
device design and Mode C quantitative audits.

Subcommands:
  - bragg  : First-order Bragg period, full vs. half stopband width, effective penetration
             depth, reflectivity, and local-perturbation dilution factor (eta_local <= 1).
  - eo     : Pockels electric field, bulk/effective index shift, diluted static wavelength
             shift, and reference V_pi*L estimate.
  - gain   : Exact dB/cm <-> cm^-1 loss conversion (1 cm^-1 = 4.342945 dB/cm), transparency
             film gain requirement, and modal net-gain PASS/FAIL margin.
  - cavity : Ring / Fabry-Perot FSR (nm & GHz), intrinsic/loaded Q, linewidth, photon
             lifetime, finesse, and loss <-> Q consistency check.
"""

from __future__ import annotations

import argparse
import json
import math
import sys

C_M_S = 299_792_458.0
DB_PER_NEPER = 10.0 / math.log(10.0)  # 4.342944819032518 dB/cm per 1 cm^-1


def calc_bragg(
    lambda_nm: float,
    neff: float,
    ng: float,
    kappa_cm: float,
    lg_um: float | None = None,
    le_um: float | None = None,
) -> dict:
    if lambda_nm <= 0 or neff <= 0 or ng <= 0 or kappa_cm <= 0:
        raise ValueError("lambda_nm, neff, ng, and kappa_cm must all be positive.")
    if lg_um is not None and lg_um <= 0:
        raise ValueError("lg_um must be positive when provided.")
    if le_um is not None and le_um < 0:
        raise ValueError("le_um must be non-negative when provided.")

    period_nm = lambda_nm / (2.0 * neff)
    kappa_nm = kappa_cm * 1e-7  # 1 cm^-1 = 1e-7 nm^-1
    stopband_full_nm = (kappa_nm * (lambda_nm ** 2)) / (math.pi * ng)
    stopband_half_nm = stopband_full_nm / 2.0

    # Frequency equivalents via df = c * dlambda / lambda^2
    stopband_full_ghz = (C_M_S * (stopband_full_nm * 1e-9) / ((lambda_nm * 1e-9) ** 2)) * 1e-9
    stopband_half_ghz = stopband_full_ghz / 2.0

    res: dict = {
        "command": "bragg",
        "inputs": {
            "lambda_nm": lambda_nm,
            "neff": neff,
            "ng": ng,
            "kappa_cm": kappa_cm,
            "lg_um": lg_um,
            "le_um": le_um,
        },
        "bragg_period_nm": round(period_nm, 4),
        "stopband_full_nm": round(stopband_full_nm, 6),
        "stopband_half_nm": round(stopband_half_nm, 6),
        "stopband_full_GHz": round(stopband_full_ghz, 4),
        "stopband_half_GHz": round(stopband_half_ghz, 4),
    }

    if lg_um is not None:
        kappa_lg = kappa_cm * (lg_um * 1e-4)
        tanh_klg = math.tanh(kappa_lg)
        l_eff_um = (tanh_klg / (2.0 * kappa_cm)) * 1e4
        r_peak = tanh_klg ** 2
        res["kappa_Lg"] = round(kappa_lg, 6)
        res["single_grating_L_eff_um"] = round(l_eff_um, 4)
        res["single_grating_R_peak"] = round(r_peak, 6)
        res["single_grating_R_peak_pct"] = round(r_peak * 100.0, 4)
    else:
        tanh_klg = 1.0
        l_eff_um = (1.0 / (2.0 * kappa_cm)) * 1e4
        res["single_grating_L_eff_infinite_um"] = round(l_eff_um, 4)

    if le_um is not None:
        kappa_le = kappa_cm * (le_um * 1e-4)
        eta_local = kappa_le / (tanh_klg + kappa_le)
        res["kappa_Le"] = round(kappa_le, 6)
        res["eta_local"] = round(eta_local, 6)
        res["eta_local_assumption"] = (
            "finite_Lg" if lg_um is not None else "semi_infinite_grating (tanh(kappa*Lg)=1)"
        )
        res["monotonicity_note"] = (
            "eta_local <= 1 strictly: local central-cavity perturbation cannot exceed "
            "uniform whole-cavity tuning under identical delta_neff."
        )

    return res


def calc_eo(
    lambda_nm: float,
    n: float,
    ng: float,
    r_pm_v: float,
    gamma_eo: float,
    field_kv_cm: float | None = None,
    voltage_v: float | None = None,
    gap_um: float | None = None,
    dilution: float = 1.0,
) -> dict:
    if lambda_nm <= 0 or n <= 0 or ng <= 0 or r_pm_v <= 0:
        raise ValueError("lambda_nm, n, ng, and r_pm_v must be positive.")
    if not (0.0 < gamma_eo <= 1.0):
        raise ValueError("gamma_eo must be in (0, 1].")
    if not (0.0 < dilution <= 1.0):
        raise ValueError("dilution must be in (0, 1].")

    if field_kv_cm is not None and (voltage_v is not None):
        raise ValueError("Provide either --field-kv-cm OR (--voltage-v with --gap-um), not both.")
    if field_kv_cm is not None:
        if field_kv_cm <= 0:
            raise ValueError("field_kv_cm must be positive.")
        e_kv_cm = field_kv_cm
        e_v_um = field_kv_cm / 10.0
    elif voltage_v is not None and gap_um is not None:
        if voltage_v <= 0 or gap_um <= 0:
            raise ValueError("voltage_v and gap_um must be positive.")
        e_v_um = voltage_v / gap_um
        e_kv_cm = e_v_um * 10.0
    else:
        raise ValueError("Provide --field-kv-cm OR both --voltage-v and --gap-um.")

    # |delta_n_bulk| = 0.5 * n^3 * r * E; r[pm/V]*1e-12 * E[V/um]*1e6 = r_pm_v * e_v_um * 1e-6
    delta_n_bulk = 0.5 * (n ** 3) * r_pm_v * e_v_um * 1e-6
    delta_n_eff = gamma_eo * delta_n_bulk
    delta_lambda_nm = lambda_nm * (delta_n_eff / ng) * dilution
    delta_lambda_pm = delta_lambda_nm * 1e3

    # Reference V_pi*L (single-arm): lambda_0 * G / (n^3 * r * gamma_eo)
    # Unit check: lambda[cm] = lambda_nm*1e-7; G[cm] = gap_um*1e-4; r[cm/V] = r_pm_v*1e-10
    # => V_pi*L [V*cm] = (lambda_nm * 1e-7) * (gap_um * 1e-4) / (n^3 * (r_pm_v * 1e-10) * gamma_eo)
    #                  = (lambda_nm * gap_um * 1e-1) / (n^3 * r_pm_v * gamma_eo)
    ref_gap_um = gap_um if gap_um is not None else 5.0
    vpi_l_per_um = (lambda_nm * 1e-1) / ((n ** 3) * r_pm_v * gamma_eo)
    vpi_l_single_v_cm = vpi_l_per_um * ref_gap_um
    vpi_l_pushpull_v_cm = vpi_l_single_v_cm / 2.0

    res = {
        "command": "eo",
        "inputs": {
            "lambda_nm": lambda_nm,
            "n": n,
            "ng": ng,
            "r_pm_v": r_pm_v,
            "gamma_eo": gamma_eo,
            "field_kv_cm": field_kv_cm,
            "voltage_v": voltage_v,
            "gap_um": gap_um,
            "dilution": dilution,
        },
        "electric_field_kV_per_cm": round(e_kv_cm, 6),
        "electric_field_V_per_um": round(e_v_um, 6),
        "delta_n_bulk": float(f"{delta_n_bulk:.6e}"),
        "delta_n_eff": float(f"{delta_n_eff:.6e}"),
        "delta_lambda_nm": round(delta_lambda_nm, 6),
        "delta_lambda_pm": round(delta_lambda_pm, 4),
        "vpi_l_single_arm_V_cm": round(vpi_l_single_v_cm, 4),
        "vpi_l_push_pull_V_cm": round(vpi_l_pushpull_v_cm, 4),
        "vpi_l_gap_um_used": ref_gap_um,
        "vpi_l_note": (
            f"Computed for gap={ref_gap_um} um assuming uniform lateral field E=V/G "
            "(idealized lower bound; real coplanar electrodes incur overlap factor < 1)."
        ),
    }
    if voltage_v is not None:
        res["tuning_sensitivity_pm_per_V"] = round(delta_lambda_pm / voltage_v, 4)
    return res


def calc_gain(
    gamma_gain: float,
    alpha_db_cm: float | None = None,
    alpha_cm: float | None = None,
    g_film_cm: float | None = None,
) -> dict:
    if not (0.0 < gamma_gain <= 1.0):
        raise ValueError("gamma_gain must be in (0, 1].")
    if (alpha_db_cm is None) == (alpha_cm is None):
        raise ValueError("Provide exactly one of --alpha-db-cm or --alpha-cm.")

    if alpha_db_cm is not None:
        if alpha_db_cm < 0:
            raise ValueError("alpha_db_cm must be non-negative.")
        a_db_cm = alpha_db_cm
        a_cm = alpha_db_cm / DB_PER_NEPER
    else:
        assert alpha_cm is not None
        if alpha_cm < 0:
            raise ValueError("alpha_cm must be non-negative.")
        a_cm = alpha_cm
        a_db_cm = alpha_cm * DB_PER_NEPER

    g_film_req_cm = a_cm / gamma_gain
    g_film_req_db_cm = a_db_cm / gamma_gain

    res: dict = {
        "command": "gain",
        "inputs": {
            "gamma_gain": gamma_gain,
            "alpha_db_cm": alpha_db_cm,
            "alpha_cm": alpha_cm,
            "g_film_cm": g_film_cm,
        },
        "conversion_constant_dB_per_cm_per_inv_cm": round(DB_PER_NEPER, 6),
        "alpha_total_dB_per_cm": round(a_db_cm, 6),
        "alpha_total_inv_cm": round(a_cm, 6),
        "g_film_req_inv_cm": round(g_film_req_cm, 6),
        "g_film_req_dB_per_cm": round(g_film_req_db_cm, 6),
    }

    if g_film_cm is not None:
        g_mod_cm = gamma_gain * g_film_cm - a_cm
        g_mod_db_cm = g_mod_cm * DB_PER_NEPER
        res["g_film_supplied_inv_cm"] = g_film_cm
        res["g_mod_net_inv_cm"] = round(g_mod_cm, 6)
        res["g_mod_net_dB_per_cm"] = round(g_mod_db_cm, 6)
        res["positive_gain_margin"] = "PASS" if g_mod_cm > 0.0 else "FAIL"

    return res


def calc_cavity(
    lambda_nm: float,
    ng: float,
    length_um: float,
    cavity_type: str = "ring",
    alpha_db_cm: float | None = None,
    q_loaded: float | None = None,
) -> dict:
    if lambda_nm <= 0 or ng <= 0 or length_um <= 0:
        raise ValueError("lambda_nm, ng, and length_um must be positive.")
    if alpha_db_cm is not None and alpha_db_cm <= 0:
        raise ValueError("alpha_db_cm must be positive when provided.")
    if q_loaded is not None and q_loaded <= 0:
        raise ValueError("q_loaded must be positive when provided.")

    roundtrip_um = length_um if cavity_type == "ring" else 2.0 * length_um
    lambda_m = lambda_nm * 1e-9
    lambda_cm = lambda_nm * 1e-7
    l_rt_m = roundtrip_um * 1e-6
    f0_hz = C_M_S / lambda_m

    fsr_nm = (lambda_nm ** 2) / (ng * roundtrip_um * 1e3)
    fsr_ghz = (C_M_S / (ng * l_rt_m)) * 1e-9

    res: dict = {
        "command": "cavity",
        "inputs": {
            "lambda_nm": lambda_nm,
            "ng": ng,
            "length_um": length_um,
            "cavity_type": cavity_type,
            "alpha_db_cm": alpha_db_cm,
            "q_loaded": q_loaded,
        },
        "roundtrip_length_um": round(roundtrip_um, 4),
        "fsr_nm": round(fsr_nm, 6),
        "fsr_GHz": round(fsr_ghz, 4),
    }

    q_int: float | None = None
    if alpha_db_cm is not None:
        alpha_cm = alpha_db_cm / DB_PER_NEPER
        q_int = (2.0 * math.pi * ng) / (lambda_cm * alpha_cm)
        fwhm_int_nm = lambda_nm / q_int
        res["alpha_inv_cm"] = round(alpha_cm, 6)
        res["Q_intrinsic"] = round(q_int, 2)
        res["intrinsic_linewidth_nm"] = float(f"{fwhm_int_nm:.6e}")
        res["intrinsic_finesse"] = round(fsr_nm / fwhm_int_nm, 2)

    if q_loaded is not None:
        alpha_tot_cm = (2.0 * math.pi * ng) / (lambda_cm * q_loaded)
        alpha_tot_db_cm = alpha_tot_cm * DB_PER_NEPER
        fwhm_nm = lambda_nm / q_loaded
        fwhm_ghz = (f0_hz / q_loaded) * 1e-9
        tau_p_ps = (q_loaded / (2.0 * math.pi * f0_hz)) * 1e12
        res["Q_loaded"] = round(q_loaded, 2)
        res["loaded_equiv_alpha_dB_per_cm"] = round(alpha_tot_db_cm, 6)
        res["loaded_equiv_alpha_inv_cm"] = round(alpha_tot_cm, 6)
        res["loaded_linewidth_nm"] = float(f"{fwhm_nm:.6e}")
        res["loaded_linewidth_GHz"] = round(fwhm_ghz, 6)
        res["photon_lifetime_ps"] = round(tau_p_ps, 4)
        res["loaded_finesse"] = round(fsr_nm / fwhm_nm, 2)

        if q_int is not None:
            if q_loaded > q_int:
                res["consistency_warning"] = (
                    f"PHYSICAL CONFLICT: Q_loaded ({q_loaded:.1f}) > Q_intrinsic ({q_int:.1f}) "
                    "implied by alpha_db_cm."
                )
            elif q_loaded < q_int:
                q_ext = 1.0 / (1.0 / q_loaded - 1.0 / q_int)
                res["Q_extrinsic"] = round(q_ext, 2)

    return res


def _print_human(res: dict) -> None:
    cmd = res["command"].upper()
    print(f"=== pic-insight Deterministic Calculator [{cmd}] ===")
    for k, v in res.items():
        if k in ("command", "inputs"):
            continue
        print(f"  {k:<36s}: {v}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic integrated photonics calculator (bragg, eo, gain, cavity)."
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    # 1. bragg
    p_bragg = sub.add_parser("bragg", help="Bragg grating period, full/half stopband, L_eff, and eta_local.")
    p_bragg.add_argument("--lambda-nm", type=float, required=True, help="Bragg wavelength in nm (e.g. 1550)")
    p_bragg.add_argument("--neff", type=float, required=True, help="Effective index n_eff")
    p_bragg.add_argument("--ng", type=float, required=True, help="Group index n_g")
    p_bragg.add_argument("--kappa-cm", type=float, required=True, help="Coupling coefficient kappa in cm^-1")
    p_bragg.add_argument("--lg-um", type=float, default=None, help="Single-side grating length L_g in um")
    p_bragg.add_argument("--le-um", type=float, default=None, help="Central cavity / phase-shift length L_E in um")
    p_bragg.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    # 2. eo
    p_eo = sub.add_parser("eo", help="Pockels EO index shift, wavelength tuning, and reference V_pi*L.")
    p_eo.add_argument("--lambda-nm", type=float, required=True, help="Wavelength in nm")
    p_eo.add_argument("--n", type=float, required=True, help="Material refractive index (e.g. n_e = 2.138)")
    p_eo.add_argument("--ng", type=float, required=True, help="Waveguide group index n_g")
    p_eo.add_argument("--r-pm-v", type=float, required=True, help="Pockels coefficient in pm/V (e.g. 30.8)")
    p_eo.add_argument("--field-kv-cm", type=float, default=None, help="Electric field in kV/cm")
    p_eo.add_argument("--voltage-v", type=float, default=None, help="Applied voltage in V (requires --gap-um)")
    p_eo.add_argument("--gap-um", type=float, default=None, help="Electrode gap in um")
    p_eo.add_argument("--gamma-eo", type=float, required=True, help="EO optical-RF confinement/overlap factor (0, 1]")
    p_eo.add_argument("--dilution", type=float, default=1.0, help="Cavity dilution factor eta_local in (0, 1] (default: 1.0)")
    p_eo.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    # 3. gain
    p_gain = sub.add_parser("gain", help="Loss unit conversion (dB/cm <-> cm^-1) and modal net-gain threshold.")
    p_gain.add_argument("--gamma-gain", type=float, required=True, help="Gain medium optical confinement factor (0, 1]")
    p_gain.add_argument("--alpha-db-cm", type=float, default=None, help="Total modal loss in dB/cm")
    p_gain.add_argument("--alpha-cm", type=float, default=None, help="Total modal loss in cm^-1")
    p_gain.add_argument("--g-film-cm", type=float, default=None, help="Available film net material gain in cm^-1")
    p_gain.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    # 4. cavity
    p_cav = sub.add_parser("cavity", help="Cavity FSR (nm & GHz), intrinsic/loaded Q, linewidth, and loss conversion.")
    p_cav.add_argument("--lambda-nm", type=float, required=True, help="Center wavelength in nm")
    p_cav.add_argument("--ng", type=float, required=True, help="Group index n_g")
    p_cav.add_argument("--length-um", type=float, required=True, help="Ring circumference or Fabry-Perot cavity length in um")
    p_cav.add_argument(
        "--cavity-type", choices=["ring", "fp"], default="ring",
        help="ring (roundtrip=L) or fp (roundtrip=2*L); default: ring",
    )
    p_cav.add_argument("--alpha-db-cm", type=float, default=None, help="Waveguide propagation loss in dB/cm")
    p_cav.add_argument("--q-loaded", type=float, default=None, help="Loaded quality factor Q_loaded")
    p_cav.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.subcommand == "bragg":
            res = calc_bragg(
                lambda_nm=args.lambda_nm,
                neff=args.neff,
                ng=args.ng,
                kappa_cm=args.kappa_cm,
                lg_um=args.lg_um,
                le_um=args.le_um,
            )
        elif args.subcommand == "eo":
            res = calc_eo(
                lambda_nm=args.lambda_nm,
                n=args.n,
                ng=args.ng,
                r_pm_v=args.r_pm_v,
                gamma_eo=args.gamma_eo,
                field_kv_cm=args.field_kv_cm,
                voltage_v=args.voltage_v,
                gap_um=args.gap_um,
                dilution=args.dilution,
            )
        elif args.subcommand == "gain":
            res = calc_gain(
                gamma_gain=args.gamma_gain,
                alpha_db_cm=args.alpha_db_cm,
                alpha_cm=args.alpha_cm,
                g_film_cm=args.g_film_cm,
            )
        elif args.subcommand == "cavity":
            res = calc_cavity(
                lambda_nm=args.lambda_nm,
                ng=args.ng,
                length_um=args.length_um,
                cavity_type=args.cavity_type,
                alpha_db_cm=args.alpha_db_cm,
                q_loaded=args.q_loaded,
            )
        else:
            parser.error(f"Unknown subcommand: {args.subcommand}")
            return
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    if args.as_json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        _print_human(res)


if __name__ == "__main__":
    main()

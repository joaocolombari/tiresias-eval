#!/usr/bin/env python3
"""Process the clean-lab REW campaign and compare Sigma, model, and openMHA."""

from __future__ import annotations

import csv
import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[3]
CAMPAIGN = (
    WORKSPACE
    / "tiresias-eval-sigma"
    / "rew"
    / "prescription-campaign-2026-08-14"
)
CONFIG_PATH = (
    WORKSPACE
    / "tiresias-eval-sigma"
    / "config"
    / "prescription_campaign_2026-08-14.json"
)
CAMFIT_CURVES_PATH = (
    WORKSPACE
    / "experiments"
    / "prescriptions"
    / "generated"
    / "sigma_compressor_curve_full.csv"
)

DATASETS = {
    "no-softclip": {
        "label": "Sigma sem SoftClip",
        "primary_reference": "CEC1 one-mic sem soft clip",
        "primary_metric": "sigma_openmha_no_softclip_median_abs_difference_db",
    },
    "cec1-softclip": {
        "label": "Sigma com SoftClip CEC1",
        "primary_reference": "CEC1 one-mic + soft clip",
        "primary_metric": "sigma_openmha_median_abs_difference_db",
    },
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"No rows for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_rew(path: Path) -> tuple[np.ndarray, np.ndarray, dict[str, str]]:
    header = []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.startswith("*"):
                break
            header.append(line.rstrip())
    data = np.loadtxt(path, comments="*")
    if data.ndim != 2 or data.shape[1] < 2:
        raise ValueError(f"Unexpected REW export: {path}")
    metadata = {"header": "\n".join(header)}
    for key in ("Format", "Measurement", "Smoothing", "Dated"):
        match = re.search(rf"^\* {key}:\s*(.+)$", metadata["header"], re.MULTILINE)
        metadata[key.lower()] = match.group(1).strip() if match else ""
    return data[:, 0], data[:, 1], metadata


def local_median(
    frequencies: np.ndarray,
    values: np.ndarray,
    query: float,
    total_width_octaves: float,
) -> float:
    mask = np.abs(np.log2(frequencies / query)) <= total_width_octaves / 2.0
    selected = values[mask]
    if selected.size:
        return float(np.median(selected))
    return float(np.interp(query, frequencies, values))


def profile_svg(
    profile: str,
    dataset_label: str,
    levels: list[int],
    rows: list[dict[str, object]],
    camfit_points: dict[int, list[tuple[float, float]]],
    path: Path,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1200, 960
    left, right, top, bottom, gap = 90, 30, 82, 65, 55
    panel_height = (height - top - bottom - gap * (len(levels) - 1)) / len(levels)
    plot_width = width - left - right
    gains = [float(row["sigma_measured_gain_db"]) for row in rows]
    gains += [float(row["sigma_expected_gain_db"]) for row in rows]
    mha_values = [
        float(row["openmha_gain_db"])
        for row in rows
        if str(row["openmha_gain_db"]) != ""
    ]
    gains += mha_values
    gains += [
        float(row["openmha_no_softclip_gain_db"])
        for row in rows
        if str(row["openmha_no_softclip_gain_db"]) != ""
    ]
    gains += [gain for points in camfit_points.values() for _, gain in points]
    y_min = math.floor((min(gains) - 2.0) / 5.0) * 5.0
    y_max = math.ceil((max(gains) + 2.0) / 5.0) * 5.0
    if y_max <= y_min:
        y_max = y_min + 5.0

    def xcoord(frequency: float) -> float:
        return left + plot_width * math.log10(frequency / 100.0) / 2.0

    def ycoord(value: float, panel: int) -> float:
        panel_top = top + panel * (panel_height + gap)
        return panel_top + panel_height * (y_max - value) / (y_max - y_min)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#202124}.title{font-size:20px;font-weight:700}.label{font-size:14px}.small{font-size:12px}</style>',
        f'<text x="600" y="25" text-anchor="middle" class="title">{profile} — {dataset_label}, CEC1 e alvos CAMFIT</text>',
    ]
    for panel, level in enumerate(levels):
        selected = [row for row in rows if int(row["level_db_spl"]) == level]
        panel_top = top + panel * (panel_height + gap)
        for ytick in np.linspace(y_min, y_max, 6):
            y = ycoord(float(ytick), panel)
            lines += [
                f'<line x1="{left}" y1="{y:.2f}" x2="{width-right}" y2="{y:.2f}" stroke="#e2e2e2"/>',
                f'<text x="{left-10}" y="{y+4:.2f}" text-anchor="end" class="small">{ytick:.0f}</text>',
            ]
        for xtick in (100, 200, 500, 1000, 2000, 5000, 10000):
            x = xcoord(float(xtick))
            lines.append(f'<line x1="{x:.2f}" y1="{panel_top}" x2="{x:.2f}" y2="{panel_top+panel_height:.2f}" stroke="#eeeeee"/>')
            if panel == len(levels) - 1:
                label = f"{xtick//1000}k" if xtick >= 1000 else str(xtick)
                lines.append(f'<text x="{x:.2f}" y="{panel_top+panel_height+20:.2f}" text-anchor="middle" class="small">{label}</text>')
        for key, color, dash in (
            ("sigma_measured_gain_db", "#1665a7", ""),
            ("sigma_expected_gain_db", "#d1495b", ' stroke-dasharray="8 5"'),
            ("openmha_gain_db", "#2a9d5b", ' stroke-dasharray="3 4"'),
            (
                "openmha_no_softclip_gain_db",
                "#7b2cbf",
                ' stroke-dasharray="10 4 2 4"',
            ),
        ):
            valid = [row for row in selected if str(row[key]) != ""]
            if not valid:
                continue
            points = " ".join(
                f'{xcoord(float(row["frequency_hz"])):.2f},{ycoord(float(row[key]), panel):.2f}'
                for row in valid
            )
            lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.2"{dash}/>')
        for frequency, gain in camfit_points.get(level, []):
            lines.append(
                f'<circle cx="{xcoord(frequency):.2f}" cy="{ycoord(gain, panel):.2f}" '
                'r="4.2" fill="#f4a261" stroke="#6d3b00" stroke-width="1.3"/>'
            )
        lines += [
            f'<text x="{left+8}" y="{panel_top+20:.2f}" class="label" font-weight="700">{level} dB SPL equivalente</text>',
            f'<text x="24" y="{panel_top+panel_height/2:.2f}" class="label" transform="rotate(-90 24 {panel_top+panel_height/2:.2f})" text-anchor="middle">Ganho (dB)</text>',
        ]
    lines += [
        f'<text x="{width/2}" y="{height-15}" text-anchor="middle" class="label">Frequência (Hz)</text>',
        '<line x1="245" y1="45" x2="285" y2="45" stroke="#1665a7" stroke-width="3"/><text x="293" y="50" class="small">Sigma medido</text>',
        '<line x1="435" y1="45" x2="475" y2="45" stroke="#d1495b" stroke-width="3" stroke-dasharray="8 5"/><text x="483" y="50" class="small">Sigma teórico</text>',
        '<circle cx="660" cy="45" r="4.2" fill="#f4a261" stroke="#6d3b00" stroke-width="1.3"/><text x="672" y="50" class="small">Alvo CAMFIT por banda</text>',
        '<line x1="330" y1="65" x2="370" y2="65" stroke="#2a9d5b" stroke-width="3" stroke-dasharray="3 4"/><text x="378" y="70" class="small">CEC1 one-mic + soft clip</text>',
        '<line x1="650" y1="65" x2="690" y2="65" stroke="#7b2cbf" stroke-width="3" stroke-dasharray="10 4 2 4"/><text x="698" y="70" class="small">CEC1 one-mic sem soft clip</text>',
        '</svg>',
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Process one REW prescription-campaign dataset."
    )
    parser.add_argument(
        "--dataset",
        choices=sorted(DATASETS),
        default="no-softclip",
        help="Raw dataset and output namespace to process.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dataset = str(args.dataset)
    dataset_info = DATASETS[dataset]
    raw_root = CAMPAIGN / "raw" / dataset
    processed_root = CAMPAIGN / "processed" / dataset
    figures_root = CAMPAIGN / "figures" / dataset
    reports_root = CAMPAIGN / "reports" / dataset

    config = load_json(CONFIG_PATH)
    profiles = [str(value) for value in config["profiles"]]
    levels = [int(value) for value in config["levels_db_spl"]]
    manifest = load_csv(CAMPAIGN / "CAMPAIGN_MEASUREMENT_MANIFEST.csv")
    missing = [
        row["text_path"]
        for row in manifest
        if not (raw_root / Path(row["text_path"]).relative_to("raw")).is_file()
    ]
    if missing:
        print(f"Campaign is not complete: {len(missing)} REW text exports missing.")
        for value in missing:
            print(f"MISSING {value}")
        raise SystemExit(2)

    expected = load_csv(
        CAMPAIGN / "expected" / "sigma" / "sigma_expected_all_profiles.csv"
    )
    openmha_path = (
        CAMPAIGN / "expected" / "openmha" / "openmha_reference_all_profiles.csv"
    )
    openmha_rows = load_csv(openmha_path) if openmha_path.is_file() else []
    openmha_no_softclip_path = (
        CAMPAIGN
        / "expected"
        / "openmha_no_softclip"
        / "openmha_reference_all_profiles.csv"
    )
    openmha_no_softclip_rows = (
        load_csv(openmha_no_softclip_path)
        if openmha_no_softclip_path.is_file()
        else []
    )
    openmha_lookup: dict[tuple[str, int], tuple[np.ndarray, np.ndarray]] = {}
    openmha_no_softclip_lookup: dict[
        tuple[str, int], tuple[np.ndarray, np.ndarray]
    ] = {}
    for profile in profiles:
        for level in levels:
            selected = [
                row for row in openmha_rows
                if row["profile"] == profile and int(row["level_db_spl"]) == level
            ]
            if selected:
                openmha_lookup[(profile, level)] = (
                    np.asarray([float(row["frequency_hz"]) for row in selected]),
                    np.asarray([float(row["calibrated_gain_db"]) for row in selected]),
                )
            selected_no_softclip = [
                row
                for row in openmha_no_softclip_rows
                if row["profile"] == profile
                and int(row["level_db_spl"]) == level
            ]
            if selected_no_softclip:
                openmha_no_softclip_lookup[(profile, level)] = (
                    np.asarray(
                        [float(row["frequency_hz"]) for row in selected_no_softclip]
                    ),
                    np.asarray(
                        [
                            float(row["calibrated_gain_db"])
                            for row in selected_no_softclip
                        ]
                    ),
                )

    camfit_rows = load_csv(CAMFIT_CURVES_PATH)
    camfit_lookup: dict[tuple[str, int], list[tuple[float, float]]] = {}
    for profile in profiles:
        for level in levels:
            selected_camfit = [
                row
                for row in camfit_rows
                if row["profile"] == profile
                and row["ear"] == "left"
                and row["active_prescription"] == "True"
                and int(float(row["input_level_db_spl"])) == level
            ]
            if len(selected_camfit) != 8:
                raise RuntimeError(
                    f"Expected 8 active CAMFIT bands for {profile} at {level} dB SPL, "
                    f"found {len(selected_camfit)}"
                )
            camfit_lookup[(profile, level)] = [
                (float(row["centre_hz"]), float(row["camfit_gain_db"]))
                for row in selected_camfit
            ]

    unity = {}
    integrity = []
    for level in levels:
        row = next(
            item for item in manifest
            if item["state"] == "unity" and int(item["level_db_spl"]) == level
        )
        measurement_path = raw_root / Path(row["text_path"]).relative_to("raw")
        frequency, magnitude, metadata = read_rew(measurement_path)
        unity[level] = (frequency, magnitude)
        integrity.append({
            "file": str(measurement_path.relative_to(CAMPAIGN)),
            "format": metadata["format"],
            "measurement": metadata["measurement"],
            "smoothing": metadata["smoothing"],
            "status": "PASS" if "1M Log Swept Sine" in metadata["format"] and metadata["smoothing"] == "None" else "REVIEW",
        })

    processed = []
    metrics = []
    camfit_target_comparisons = []
    total_width = float(
        config["comparison"]["local_median_total_octave_width"]
    )
    for profile in profiles:
        profile_rows = []
        for level in levels:
            row = next(
                item for item in manifest
                if item["profile"] == profile and int(item["level_db_spl"]) == level
            )
            measurement_path = raw_root / Path(row["text_path"]).relative_to("raw")
            frequency, magnitude, metadata = read_rew(measurement_path)
            integrity.append({
                "file": str(measurement_path.relative_to(CAMPAIGN)),
                "format": metadata["format"],
                "measurement": metadata["measurement"],
                "smoothing": metadata["smoothing"],
                "status": "PASS" if "1M Log Swept Sine" in metadata["format"] and metadata["smoothing"] == "None" else "REVIEW",
            })
            unity_frequency, unity_magnitude = unity[level]
            measured_raw = magnitude - np.interp(frequency, unity_frequency, unity_magnitude)
            expected_selected = [
                value for value in expected
                if value["profile"] == profile and int(value["level_db_spl"]) == level
            ]
            grid = np.asarray([float(value["frequency_hz"]) for value in expected_selected])
            predicted = np.asarray([
                float(value["sigma_expected_recombined_gain_db"])
                for value in expected_selected
            ])
            measured = np.asarray([
                local_median(frequency, measured_raw, value, total_width)
                for value in grid
            ])
            if (profile, level) in openmha_lookup:
                mha_frequency, mha_gain = openmha_lookup[(profile, level)]
                mha = np.interp(grid, mha_frequency, mha_gain)
            else:
                mha = np.full_like(grid, np.nan)
            if (profile, level) in openmha_no_softclip_lookup:
                no_soft_frequency, no_soft_gain = openmha_no_softclip_lookup[
                    (profile, level)
                ]
                mha_no_softclip = np.interp(grid, no_soft_frequency, no_soft_gain)
            else:
                mha_no_softclip = np.full_like(grid, np.nan)
            for freq, actual, model, mha_value, no_soft_value in zip(
                grid,
                measured,
                predicted,
                mha,
                mha_no_softclip,
            ):
                output = {
                    "profile": profile,
                    "level_db_spl": level,
                    "frequency_hz": f"{freq:.9f}",
                    "sigma_measured_gain_db": f"{actual:.9f}",
                    "sigma_expected_gain_db": f"{model:.9f}",
                    "sigma_measured_minus_expected_db": f"{actual-model:.9f}",
                    "openmha_gain_db": "" if np.isnan(mha_value) else f"{mha_value:.9f}",
                    "sigma_measured_minus_openmha_db": "" if np.isnan(mha_value) else f"{actual-mha_value:.9f}",
                    "openmha_no_softclip_gain_db": (
                        "" if np.isnan(no_soft_value) else f"{no_soft_value:.9f}"
                    ),
                    "sigma_measured_minus_openmha_no_softclip_db": (
                        "" if np.isnan(no_soft_value) else f"{actual-no_soft_value:.9f}"
                    ),
                }
                profile_rows.append(output)
                processed.append(output)
            useful = (grid >= 150.0) & (grid <= 9000.0)
            error = np.abs(measured[useful] - predicted[useful])
            softclip_effect = np.abs(mha_no_softclip[useful] - mha[useful])
            metrics.append({
                "profile": profile,
                "level_db_spl": level,
                "sigma_model_median_abs_error_db": f"{np.median(error):.6f}",
                "sigma_model_p95_abs_error_db": f"{np.quantile(error, 0.95):.6f}",
                "sigma_model_max_abs_error_db": f"{np.max(error):.6f}",
                "sigma_openmha_median_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.median(np.abs(measured[useful]-mha[useful])):.6f}",
                "sigma_openmha_p95_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.quantile(np.abs(measured[useful]-mha[useful]),0.95):.6f}",
                "sigma_openmha_max_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.max(np.abs(measured[useful]-mha[useful])):.6f}",
                "sigma_expected_openmha_median_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.median(np.abs(predicted[useful]-mha[useful])):.6f}",
                "sigma_expected_openmha_p95_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.quantile(np.abs(predicted[useful]-mha[useful]),0.95):.6f}",
                "sigma_expected_openmha_max_abs_difference_db": "" if np.all(np.isnan(mha)) else f"{np.max(np.abs(predicted[useful]-mha[useful])):.6f}",
                "sigma_openmha_no_softclip_median_abs_difference_db": "" if np.all(np.isnan(mha_no_softclip)) else f"{np.median(np.abs(measured[useful]-mha_no_softclip[useful])):.6f}",
                "sigma_openmha_no_softclip_p95_abs_difference_db": "" if np.all(np.isnan(mha_no_softclip)) else f"{np.quantile(np.abs(measured[useful]-mha_no_softclip[useful]),0.95):.6f}",
                "sigma_openmha_no_softclip_max_abs_difference_db": "" if np.all(np.isnan(mha_no_softclip)) else f"{np.max(np.abs(measured[useful]-mha_no_softclip[useful])):.6f}",
                "openmha_softclip_effect_median_db": "" if np.all(np.isnan(softclip_effect)) else f"{np.median(softclip_effect):.6f}",
                "openmha_softclip_effect_p95_db": "" if np.all(np.isnan(softclip_effect)) else f"{np.quantile(softclip_effect,0.95):.6f}",
                "openmha_softclip_effect_max_db": "" if np.all(np.isnan(softclip_effect)) else f"{np.max(softclip_effect):.6f}",
            })
            for centre_hz, target_gain_db in camfit_lookup[(profile, level)]:
                measured_at_centre = float(np.interp(centre_hz, grid, measured))
                expected_at_centre = float(np.interp(centre_hz, grid, predicted))
                mha_at_centre = float(np.interp(centre_hz, grid, mha))
                no_soft_at_centre = float(
                    np.interp(centre_hz, grid, mha_no_softclip)
                )
                camfit_target_comparisons.append({
                    "profile": profile,
                    "level_db_spl": level,
                    "centre_hz": f"{centre_hz:.4f}",
                    "camfit_target_gain_db": f"{target_gain_db:.6f}",
                    "sigma_measured_gain_db": f"{measured_at_centre:.6f}",
                    "sigma_measured_minus_camfit_db": f"{measured_at_centre-target_gain_db:.6f}",
                    "sigma_expected_gain_db": f"{expected_at_centre:.6f}",
                    "sigma_expected_minus_camfit_db": f"{expected_at_centre-target_gain_db:.6f}",
                    "openmha_cec1_gain_db": f"{mha_at_centre:.6f}",
                    "openmha_cec1_minus_camfit_db": f"{mha_at_centre-target_gain_db:.6f}",
                    "openmha_no_softclip_gain_db": f"{no_soft_at_centre:.6f}",
                    "openmha_no_softclip_minus_camfit_db": f"{no_soft_at_centre-target_gain_db:.6f}",
                })
        profile_svg(
            profile,
            str(dataset_info["label"]),
            levels,
            profile_rows,
            {
                level: camfit_lookup[(profile, level)]
                for level in levels
            },
            figures_root / f"{profile}_comparison.svg",
        )

    write_csv(processed_root / "sigma_measured_curves.csv", processed)
    write_csv(processed_root / "comparison_metrics.csv", metrics)
    write_csv(
        processed_root / "camfit_target_point_comparison.csv",
        camfit_target_comparisons,
    )
    write_csv(processed_root / "rew_export_integrity.csv", integrity)
    integrity_review = sum(row["status"] != "PASS" for row in integrity)
    model_median_all = float(np.median([
        float(row["sigma_model_median_abs_error_db"]) for row in metrics
    ]))
    level_summaries = {}
    for level in levels:
        selected = [row for row in metrics if int(row["level_db_spl"]) == level]
        level_summaries[level] = {
            "model_median": float(np.median([
                float(row["sigma_model_median_abs_error_db"]) for row in selected
            ])),
            "model_p95": float(np.median([
                float(row["sigma_model_p95_abs_error_db"]) for row in selected
            ])),
            "openmha_median": float(np.median([
                float(row["sigma_openmha_median_abs_difference_db"])
                for row in selected
            ])),
            "openmha_no_softclip_median": float(np.median([
                float(row["sigma_openmha_no_softclip_median_abs_difference_db"])
                for row in selected
            ])),
            "softclip_effect_median": float(np.median([
                float(row["openmha_softclip_effect_median_db"])
                for row in selected
            ])),
        }
    target_level_summaries = {}
    target_error_fields = {
        "sigma_measured": "sigma_measured_minus_camfit_db",
        "sigma_expected": "sigma_expected_minus_camfit_db",
        "openmha_cec1": "openmha_cec1_minus_camfit_db",
        "openmha_no_softclip": "openmha_no_softclip_minus_camfit_db",
    }
    for level in levels:
        selected_targets = [
            row
            for row in camfit_target_comparisons
            if int(row["level_db_spl"]) == level
        ]
        target_level_summaries[level] = {
            name: float(np.median([
                abs(float(row[field])) for row in selected_targets
            ]))
            for name, field in target_error_fields.items()
        }
    primary_metric = str(dataset_info["primary_metric"])
    primary_level_summaries = {
        level: float(np.median([
            float(row[primary_metric])
            for row in metrics
            if int(row["level_db_spl"]) == level
        ]))
        for level in levels
    }
    report = [
        f"# Resultado da campanha de prescrições — {dataset_info['label']}",
        "",
        "Este relatório foi gerado automaticamente. As curvas usam ganho relativo `prescrição - unity`, de modo que a atenuação interna de saída de "
        f"{float(config['output_headroom']['attenuation_db']):.3f} dB aplicada igualmente às duas condições cancela na análise.",
        "",
        f"- Perfis processados: {len(profiles)}",
        f"- Dataset: `{dataset}` (`raw/{dataset}`)",
        f"- Níveis por perfil: {', '.join(str(value) for value in levels)} dB SPL equivalentes",
        f"- Baseline openMHA CEC1 one-mic com soft clip: {'presente' if openmha_rows else 'ainda não gerado'}",
        f"- Controle CEC1 one-mic sem soft clip: {'presente' if openmha_no_softclip_rows else 'ainda não gerado'}",
        "- Métricas: 150 Hz a 9 kHz, magnitude, mediana local total de 1/48 de oitava",
        f"- Integridade dos exports REW: {len(integrity)-integrity_review} PASS, {integrity_review} REVIEW",
        "- As duas referências elétricas usam a cadeia GHA da CEC1 com ADM bypassado. A baseline preserva o soft clip; o controle mantém o restante da cadeia e muda somente `mha.calib_out.do_clipping` de `yes` para `no`.",
        "- Os marcadores CAMFIT são ganhos prescritos internamente para as oito bandas ativas. Eles não constituem uma curva contínua e não incluem detector, banco de filtros, recombinação ou soft clip.",
        "",
        "## Síntese",
        "",
        f"- Mediana global do erro absoluto medido–modelo Sigma sem SoftClip: {model_median_all:.3f} dB. Para o dataset com SoftClip, este número quantifica também o efeito deliberado do limitador e não deve ser interpretado como erro de implementação.",
        f"- Em 45 dB SPL, a mediana do erro foi {level_summaries[45]['model_median']:.3f} dB e a mediana do P95 foi {level_summaries[45]['model_p95']:.3f} dB. O aumento de dispersão é compatível com a amplificação do piso de ruído nas prescrições profundas.",
        f"- Em 65 e 85 dB SPL, as medianas do erro foram {level_summaries[65]['model_median']:.3f} e {level_summaries[85]['model_median']:.3f} dB, respectivamente.",
        f"- Referência primária deste dataset: {dataset_info['primary_reference']}. A diferença absoluta mediana agregada por perfil foi {primary_level_summaries[45]:.3f}, {primary_level_summaries[65]:.3f} e {primary_level_summaries[85]:.3f} dB em 45, 65 e 85 dB SPL, respectivamente.",
        f"- Sem soft clip, a diferença mediana medida–openMHA em 85 dB SPL passa de {level_summaries[85]['openmha_median']:.3f} para {level_summaries[85]['openmha_no_softclip_median']:.3f} dB. A direção e a magnitude variam com perfil e frequência; o controle deve ser analisado separadamente da baseline CEC1.",
        "",
        "## Métricas por perfil e nível",
        "",
        "| Perfil | Nível | Mediana medido–modelo | P95 medido–modelo | Mediana medido–CEC1 + clip | P95 medido–CEC1 + clip | Mediana medido–CEC1 sem clip | Mediana efeito soft clip | Mediana modelo–CEC1 + clip |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in metrics:
        report.append(
            "| {profile} | {level_db_spl} dB | {sigma_model_median_abs_error_db} | "
            "{sigma_model_p95_abs_error_db} | {sigma_openmha_median_abs_difference_db} | "
            "{sigma_openmha_p95_abs_difference_db} | "
            "{sigma_openmha_no_softclip_median_abs_difference_db} | "
            "{openmha_softclip_effect_median_db} | "
            "{sigma_expected_openmha_median_abs_difference_db} |".format(**row)
        )
    report += [
        "",
        "## Fidelidade aos pontos prescritos pela CAMFIT",
        "",
        "Os valores abaixo são medianas do erro absoluto nos oito centros de banda ativos, agregadas sobre os dez audiogramas. Essa métrica avalia os ganhos nos pontos prescritos; não avalia a forma entre bandas.",
        "",
        "| Nível | Sigma medido | Sigma teórico | CEC1 one-mic + soft clip | CEC1 one-mic sem soft clip |",
        "|---:|---:|---:|---:|---:|",
    ]
    for level in levels:
        summary = target_level_summaries[level]
        report.append(
            f"| {level} dB SPL | {summary['sigma_measured']:.3f} dB | "
            f"{summary['sigma_expected']:.3f} dB | "
            f"{summary['openmha_cec1']:.3f} dB | "
            f"{summary['openmha_no_softclip']:.3f} dB |"
        )
    report += [
        "",
        "Todos os valores da tabela são diferenças absolutas em dB. Consulte `processed/comparison_metrics.csv` para máximos e métricas completas, `processed/rew_export_integrity.csv` para a auditoria dos exports e `figures/` para as figuras por perfil.",
        "",
    ]
    report_path = reports_root / "CAMPAIGN_RESULT.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        "\n".join(report), encoding="utf-8"
    )
    print(
        f"Processed dataset {dataset}: {len(processed)} curve points and "
        f"wrote {len(metrics)} metric rows"
    )


if __name__ == "__main__":
    main()

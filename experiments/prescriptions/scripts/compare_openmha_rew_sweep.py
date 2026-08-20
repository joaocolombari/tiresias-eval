#!/usr/bin/env python3
"""Compare the Sigma REW campaign with continuous-sweep openMHA references."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[3]
CAMPAIGN = (
    WORKSPACE
    / "tiresias-eval-sigma"
    / "rew"
    / "prescription-campaign-2026-08-14"
)
PROFILES = ("N1", "N2", "N3", "N4", "N5", "N6", "N7", "S1", "S2", "S3")
LEVELS = (45, 65, 85)
DATASETS = {
    "cec1-softclip": {
        "reference": "openmha_rew_sweep",
        "stationary_reference": "openmha",
        "label": "CEC1 com SoftClip",
    },
    "no-softclip": {
        "reference": "openmha_rew_sweep_no_softclip",
        "stationary_reference": "openmha_no_softclip",
        "label": "CEC1 sem SoftClip",
    },
}


def read_csv(path: Path) -> list[dict[str, str]]:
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


def reference_lookup(directory: str) -> dict[tuple[str, int], tuple[np.ndarray, np.ndarray]]:
    filename = (
        "openmha_rew_sweep_reference_all_profiles.csv"
        if "rew_sweep" in directory
        else "openmha_reference_all_profiles.csv"
    )
    rows = read_csv(CAMPAIGN / "expected" / directory / filename)
    lookup: dict[tuple[str, int], tuple[np.ndarray, np.ndarray]] = {}
    for profile in PROFILES:
        for level in LEVELS:
            selected = [
                row
                for row in rows
                if row["profile"] == profile and int(row["level_db_spl"]) == level
            ]
            selected.sort(key=lambda row: float(row["frequency_hz"]))
            lookup[(profile, level)] = (
                np.asarray([float(row["frequency_hz"]) for row in selected]),
                np.asarray([float(row["calibrated_gain_db"]) for row in selected]),
            )
    return lookup


def aggregate_by_level(metrics: list[dict[str, object]], key: str) -> dict[int, float]:
    return {
        level: float(
            np.median(
                [float(row[key]) for row in metrics if int(row["level_db_spl"]) == level]
            )
        )
        for level in LEVELS
    }


def profile_svg(
    profile: str,
    dataset: str,
    rows: list[dict[str, object]],
    output: Path,
) -> None:
    width, height = 1200, 930
    left, right, top, bottom, gap = 88, 28, 75, 60, 48
    panel_height = (height - top - bottom - 2 * gap) / 3.0
    plot_width = width - left - right
    fields = (
        "sigma_measured_gain_db",
        "openmha_rew_sweep_gain_db",
        "openmha_stationary_gain_db",
    )
    values = [float(row[field]) for row in rows for field in fields]
    y_min = math.floor((min(values) - 2.0) / 5.0) * 5.0
    y_max = math.ceil((max(values) + 2.0) / 5.0) * 5.0

    def xcoord(frequency: float) -> float:
        return left + plot_width * math.log10(frequency / 100.0) / 2.0

    def ycoord(value: float, panel: int) -> float:
        panel_top = top + panel * (panel_height + gap)
        return panel_top + panel_height * (y_max - value) / (y_max - y_min)

    label = str(DATASETS[dataset]["label"])
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#202124}.title{font-size:20px;font-weight:700}.label{font-size:14px}.small{font-size:12px}</style>',
        f'<text x="600" y="26" text-anchor="middle" class="title">{profile} — {label}: sweep contínuo × tons estacionários</text>',
        '<line x1="185" y1="49" x2="225" y2="49" stroke="#1665a7" stroke-width="3"/><text x="233" y="54" class="small">Sigma/REW medido</text>',
        '<line x1="410" y1="49" x2="450" y2="49" stroke="#2a9d5b" stroke-width="3"/><text x="458" y="54" class="small">openMHA, sweep contínuo</text>',
        '<line x1="700" y1="49" x2="740" y2="49" stroke="#7b2cbf" stroke-width="3" stroke-dasharray="7 5"/><text x="748" y="54" class="small">openMHA, tons estacionários</text>',
    ]
    for panel, level in enumerate(LEVELS):
        selected = [row for row in rows if int(row["level_db_spl"]) == level]
        panel_top = top + panel * (panel_height + gap)
        for ytick in np.linspace(y_min, y_max, 6):
            y = ycoord(float(ytick), panel)
            lines.append(
                f'<line x1="{left}" y1="{y:.2f}" x2="{width-right}" y2="{y:.2f}" stroke="#e2e2e2"/>'
            )
            lines.append(
                f'<text x="{left-9}" y="{y+4:.2f}" text-anchor="end" class="small">{ytick:.0f}</text>'
            )
        for xtick in (100, 200, 500, 1000, 2000, 5000, 10000):
            x = xcoord(float(xtick))
            lines.append(
                f'<line x1="{x:.2f}" y1="{panel_top}" x2="{x:.2f}" y2="{panel_top+panel_height:.2f}" stroke="#eeeeee"/>'
            )
            if panel == 2:
                text = f"{xtick//1000}k" if xtick >= 1000 else str(xtick)
                lines.append(
                    f'<text x="{x:.2f}" y="{panel_top+panel_height+19:.2f}" text-anchor="middle" class="small">{text}</text>'
                )
        for field, color, dash in (
            ("sigma_measured_gain_db", "#1665a7", ""),
            ("openmha_rew_sweep_gain_db", "#2a9d5b", ""),
            ("openmha_stationary_gain_db", "#7b2cbf", ' stroke-dasharray="7 5"'),
        ):
            points = " ".join(
                f'{xcoord(float(row["frequency_hz"])):.2f},{ycoord(float(row[field]), panel):.2f}'
                for row in selected
            )
            lines.append(
                f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.2"{dash}/>'
            )
        lines.append(
            f'<text x="{left+8}" y="{panel_top+19:.2f}" class="label" font-weight="700">{level} dB SPL equivalente</text>'
        )
        lines.append(
            f'<text x="22" y="{panel_top+panel_height/2:.2f}" class="label" transform="rotate(-90 22 {panel_top+panel_height/2:.2f})" text-anchor="middle">Ganho (dB)</text>'
        )
    lines.append(
        f'<text x="{width/2}" y="{height-14}" text-anchor="middle" class="label">Frequência (Hz)</text>'
    )
    lines.append("</svg>")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    output_root = CAMPAIGN / "processed" / "rew-sweep-like-for-like"
    figure_root = CAMPAIGN / "figures" / "rew-sweep-like-for-like"
    report_root = CAMPAIGN / "reports" / "rew-sweep-like-for-like"
    all_curve_rows: list[dict[str, object]] = []
    all_metrics: list[dict[str, object]] = []

    for dataset, info in DATASETS.items():
        measured = read_csv(
            CAMPAIGN / "processed" / dataset / "sigma_measured_curves.csv"
        )
        sweep_lookup = reference_lookup(str(info["reference"]))
        stationary_lookup = reference_lookup(str(info["stationary_reference"]))
        dataset_rows: list[dict[str, object]] = []
        for profile in PROFILES:
            for level in LEVELS:
                selected = [
                    row
                    for row in measured
                    if row["profile"] == profile
                    and int(row["level_db_spl"]) == level
                ]
                frequencies = np.asarray(
                    [float(row["frequency_hz"]) for row in selected]
                )
                sigma = np.asarray(
                    [float(row["sigma_measured_gain_db"]) for row in selected]
                )
                sweep_f, sweep_g = sweep_lookup[(profile, level)]
                stationary_f, stationary_g = stationary_lookup[(profile, level)]
                sweep = np.interp(frequencies, sweep_f, sweep_g)
                stationary = np.interp(frequencies, stationary_f, stationary_g)
                useful = (frequencies >= 150.0) & (frequencies <= 9000.0)
                sweep_error = np.abs(sigma[useful] - sweep[useful])
                stationary_error = np.abs(sigma[useful] - stationary[useful])
                reference_shift = np.abs(sweep[useful] - stationary[useful])
                all_metrics.append(
                    {
                        "dataset": dataset,
                        "profile": profile,
                        "level_db_spl": level,
                        "sigma_openmha_rew_sweep_median_abs_difference_db": f"{np.median(sweep_error):.6f}",
                        "sigma_openmha_rew_sweep_p95_abs_difference_db": f"{np.quantile(sweep_error, 0.95):.6f}",
                        "sigma_openmha_rew_sweep_max_abs_difference_db": f"{np.max(sweep_error):.6f}",
                        "sigma_openmha_stationary_median_abs_difference_db": f"{np.median(stationary_error):.6f}",
                        "sigma_openmha_stationary_p95_abs_difference_db": f"{np.quantile(stationary_error, 0.95):.6f}",
                        "openmha_sweep_stationary_median_abs_difference_db": f"{np.median(reference_shift):.6f}",
                        "openmha_sweep_stationary_p95_abs_difference_db": f"{np.quantile(reference_shift, 0.95):.6f}",
                    }
                )
                for index, frequency in enumerate(frequencies):
                    row = {
                        "dataset": dataset,
                        "profile": profile,
                        "level_db_spl": level,
                        "frequency_hz": f"{frequency:.9f}",
                        "sigma_measured_gain_db": f"{sigma[index]:.9f}",
                        "openmha_rew_sweep_gain_db": f"{sweep[index]:.9f}",
                        "openmha_stationary_gain_db": f"{stationary[index]:.9f}",
                        "sigma_minus_openmha_rew_sweep_db": f"{sigma[index]-sweep[index]:.9f}",
                        "sigma_minus_openmha_stationary_db": f"{sigma[index]-stationary[index]:.9f}",
                    }
                    dataset_rows.append(row)
                    all_curve_rows.append(row)
        for profile in PROFILES:
            profile_svg(
                profile,
                dataset,
                [row for row in dataset_rows if row["profile"] == profile],
                figure_root / dataset / f"{profile}_rew_sweep_comparison.svg",
            )

    write_csv(output_root / "comparison_curves.csv", all_curve_rows)
    write_csv(output_root / "comparison_metrics.csv", all_metrics)

    summaries: dict[str, dict[str, dict[int, float]]] = {}
    for dataset in DATASETS:
        selected = [row for row in all_metrics if row["dataset"] == dataset]
        summaries[dataset] = {
            "sweep": aggregate_by_level(
                selected, "sigma_openmha_rew_sweep_median_abs_difference_db"
            ),
            "stationary": aggregate_by_level(
                selected, "sigma_openmha_stationary_median_abs_difference_db"
            ),
            "reference_shift": aggregate_by_level(
                selected, "openmha_sweep_stationary_median_abs_difference_db"
            ),
        }

    report = [
        "# Comparação like-for-like — sweep contínuo REW × openMHA",
        "",
        "O openMHA foi reprocessado com um sweep exponencial contínuo que preserva os parâmetros temporais da campanha REW: 1M amostras a 48 kHz (21,845333 s), faixa solicitada de 100 Hz a 10 kHz, trajetória efetiva de 50 Hz a 20 kHz e 2 s de pré-roll. A cadeia CEC1 permanece em 44,1 kHz; portanto, a duração física e a trajetória frequencial foram preservadas após reamostragem temporal.",
        "",
        "## Resultado agregado",
        "",
        "| Condição | Referência | 45 dB SPL | 65 dB SPL | 85 dB SPL |",
        "|---|---|---:|---:|---:|",
    ]
    for dataset in ("no-softclip", "cec1-softclip"):
        label = str(DATASETS[dataset]["label"])
        report.append(
            f"| {label} | openMHA, mesmo sweep contínuo | "
            f"{summaries[dataset]['sweep'][45]:.3f} dB | "
            f"{summaries[dataset]['sweep'][65]:.3f} dB | "
            f"{summaries[dataset]['sweep'][85]:.3f} dB |"
        )
        report.append(
            f"| {label} | openMHA, tons estacionários | "
            f"{summaries[dataset]['stationary'][45]:.3f} dB | "
            f"{summaries[dataset]['stationary'][65]:.3f} dB | "
            f"{summaries[dataset]['stationary'][85]:.3f} dB |"
        )
    report += [
        "",
        "Os valores são medianas, entre os dez audiogramas, da diferença absoluta mediana entre 150 Hz e 9 kHz.",
        "",
        "## Efeito do protocolo somente no openMHA",
        "",
        "| Condição | 45 dB SPL | 65 dB SPL | 85 dB SPL |",
        "|---|---:|---:|---:|",
    ]
    for dataset in ("no-softclip", "cec1-softclip"):
        label = str(DATASETS[dataset]["label"])
        report.append(
            f"| {label} | {summaries[dataset]['reference_shift'][45]:.3f} dB | "
            f"{summaries[dataset]['reference_shift'][65]:.3f} dB | "
            f"{summaries[dataset]['reference_shift'][85]:.3f} dB |"
        )
    report += [
        "",
        "Essa tabela isola quanto a referência openMHA muda ao trocar tons estacionários pelo sweep contínuo, sem envolver o SigmaDSP.",
        "",
        "## Limite de rastreabilidade",
        "",
        "O estímulo reproduz os parâmetros e a história temporal registrados nos exports, mas não é bit a bit o arquivo interno do REW 5.31.3. A documentação do REW informa que o measurement sweep pode mudar entre versões. Para encerrar essa incerteza residual, deve-se exportar o measurement sweep como WAV no próprio REW 5.31.3 e repetir o processamento usando esse WAV como entrada.",
        "",
        "Dados completos: `processed/rew-sweep-like-for-like/comparison_metrics.csv` e `comparison_curves.csv`. Figuras: `figures/rew-sweep-like-for-like/`.",
    ]
    report_root.mkdir(parents=True, exist_ok=True)
    (report_root / "LIKE_FOR_LIKE_RESULT.md").write_text(
        "\n".join(report) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()

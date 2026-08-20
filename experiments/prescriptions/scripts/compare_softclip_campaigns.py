#!/usr/bin/env python3
"""Compare the measured Sigma SoftClip effect with the openMHA CEC1 effect."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[3]
CAMPAIGN = WORKSPACE / "tiresias-eval-sigma" / "rew" / "prescription-campaign-2026-08-14"
PROCESSED = CAMPAIGN / "processed"
FIGURES = CAMPAIGN / "figures" / "softclip-effect"
REPORTS = CAMPAIGN / "reports" / "softclip-effect"


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def effect_svg(profile: str, rows: list[dict[str, object]], path: Path) -> None:
    levels = [45, 65, 85]
    width, height = 1200, 900
    left, right, top, bottom, gap = 90, 30, 70, 65, 45
    panel_height = (height - top - bottom - gap * 2) / 3
    plot_width = width - left - right
    values = [float(row["measured_softclip_effect_db"]) for row in rows]
    values += [float(row["openmha_softclip_effect_db"]) for row in rows]
    y_min = math.floor((min(values) - 1.0) / 5.0) * 5.0
    y_max = math.ceil((max(values) + 1.0) / 5.0) * 5.0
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
        f'<text x="600" y="27" text-anchor="middle" class="title">{profile} — efeito do SoftClip: Sigma medido × openMHA CEC1</text>',
        '<line x1="335" y1="50" x2="380" y2="50" stroke="#1665a7" stroke-width="3"/><text x="389" y="55" class="small">Sigma medido</text>',
        '<line x1="590" y1="50" x2="635" y2="50" stroke="#2a9d5b" stroke-width="3" stroke-dasharray="6 4"/><text x="644" y="55" class="small">openMHA CEC1</text>',
    ]
    for panel, level in enumerate(levels):
        selected = [row for row in rows if int(row["level_db_spl"]) == level]
        panel_top = top + panel * (panel_height + gap)
        for ytick in np.linspace(y_min, y_max, 6):
            y = ycoord(float(ytick), panel)
            lines.append(f'<line x1="{left}" y1="{y:.2f}" x2="{width-right}" y2="{y:.2f}" stroke="#e2e2e2"/>')
            lines.append(f'<text x="{left-10}" y="{y+4:.2f}" text-anchor="end" class="small">{ytick:.0f}</text>')
        for xtick in (100, 200, 500, 1000, 2000, 5000, 10000):
            x = xcoord(float(xtick))
            lines.append(f'<line x1="{x:.2f}" y1="{panel_top}" x2="{x:.2f}" y2="{panel_top+panel_height:.2f}" stroke="#eeeeee"/>')
            if panel == 2:
                label = f"{xtick//1000}k" if xtick >= 1000 else str(xtick)
                lines.append(f'<text x="{x:.2f}" y="{panel_top+panel_height+20:.2f}" text-anchor="middle" class="small">{label}</text>')
        for key, color, dash in (
            ("measured_softclip_effect_db", "#1665a7", ""),
            ("openmha_softclip_effect_db", "#2a9d5b", ' stroke-dasharray="6 4"'),
        ):
            points = " ".join(
                f'{xcoord(float(row["frequency_hz"])):.2f},{ycoord(float(row[key]), panel):.2f}'
                for row in selected
            )
            lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.2"{dash}/>')
        lines.append(f'<text x="{left+8}" y="{panel_top+20:.2f}" class="label" font-weight="700">{level} dB SPL equivalente</text>')
        lines.append(f'<text x="24" y="{panel_top+panel_height/2:.2f}" class="label" transform="rotate(-90 24 {panel_top+panel_height/2:.2f})" text-anchor="middle">Δ ganho com clip (dB)</text>')
    lines.append(f'<text x="{width/2}" y="{height-15}" text-anchor="middle" class="label">Frequência (Hz)</text>')
    lines.append('</svg>')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    no_clip = load_csv(PROCESSED / "no-softclip" / "sigma_measured_curves.csv")
    with_clip = load_csv(PROCESSED / "cec1-softclip" / "sigma_measured_curves.csv")
    no_lookup = {
        (row["profile"], int(row["level_db_spl"]), row["frequency_hz"]): row
        for row in no_clip
    }
    effect_rows: list[dict[str, object]] = []
    for row in with_clip:
        key = (row["profile"], int(row["level_db_spl"]), row["frequency_hz"])
        before = no_lookup[key]
        measured_effect = float(row["sigma_measured_gain_db"]) - float(before["sigma_measured_gain_db"])
        mha_effect = float(row["openmha_gain_db"]) - float(row["openmha_no_softclip_gain_db"])
        effect_rows.append({
            "profile": row["profile"],
            "level_db_spl": row["level_db_spl"],
            "frequency_hz": row["frequency_hz"],
            "measured_softclip_effect_db": f"{measured_effect:.9f}",
            "openmha_softclip_effect_db": f"{mha_effect:.9f}",
            "measured_minus_openmha_effect_db": f"{measured_effect-mha_effect:.9f}",
        })
    write_csv(PROCESSED / "softclip_effect_comparison.csv", effect_rows)

    metrics: list[dict[str, object]] = []
    for profile in sorted({str(row["profile"]) for row in effect_rows}):
        profile_rows = [row for row in effect_rows if row["profile"] == profile]
        effect_svg(profile, profile_rows, FIGURES / f"{profile}_softclip_effect.svg")
        for level in (45, 65, 85):
            selected = [
                row for row in profile_rows
                if int(row["level_db_spl"]) == level
                and 150.0 <= float(row["frequency_hz"]) <= 9000.0
            ]
            error = np.asarray([abs(float(row["measured_minus_openmha_effect_db"])) for row in selected])
            measured = np.asarray([float(row["measured_softclip_effect_db"]) for row in selected])
            reference = np.asarray([float(row["openmha_softclip_effect_db"]) for row in selected])
            metrics.append({
                "profile": profile,
                "level_db_spl": level,
                "effect_median_abs_error_db": f"{np.median(error):.6f}",
                "effect_p95_abs_error_db": f"{np.quantile(error, 0.95):.6f}",
                "effect_max_abs_error_db": f"{np.max(error):.6f}",
                "measured_effect_median_db": f"{np.median(measured):.6f}",
                "openmha_effect_median_db": f"{np.median(reference):.6f}",
            })
    write_csv(PROCESSED / "softclip_effect_metrics.csv", metrics)

    no_metrics = load_csv(PROCESSED / "no-softclip" / "comparison_metrics.csv")
    clip_metrics = load_csv(PROCESSED / "cec1-softclip" / "comparison_metrics.csv")
    summaries = []
    for level in (45, 65, 85):
        old = [row for row in no_metrics if int(row["level_db_spl"]) == level]
        new = [row for row in clip_metrics if int(row["level_db_spl"]) == level]
        effect = [row for row in metrics if int(row["level_db_spl"]) == level]
        summaries.append({
            "level": level,
            "no_clip_direct": float(np.median([float(row["sigma_openmha_no_softclip_median_abs_difference_db"]) for row in old])),
            "clip_direct": float(np.median([float(row["sigma_openmha_median_abs_difference_db"]) for row in new])),
            "effect_error": float(np.median([float(row["effect_median_abs_error_db"]) for row in effect])),
            "effect_p95": float(np.median([float(row["effect_p95_abs_error_db"]) for row in effect])),
        })
    report = [
        "# Efeito do SoftClip — Sigma medido × openMHA CEC1",
        "",
        "A comparação subtrai, ponto a ponto, a campanha `no-softclip` da campanha `cec1-softclip`. A mesma subtração é aplicada às referências openMHA. Assim, o resultado isola o efeito incremental do limitador das prescrições, do banco de filtros e da atenuação fixa de saída.",
        "",
        "| Nível | Sigma sem clip × openMHA sem clip | Sigma com clip × CEC1 com clip | Erro mediano do efeito do clip | P95 mediano do efeito |",
        "|---:|---:|---:|---:|---:|",
    ]
    for summary in summaries:
        report.append(
            f"| {summary['level']} dB SPL | {summary['no_clip_direct']:.3f} dB | "
            f"{summary['clip_direct']:.3f} dB | {summary['effect_error']:.3f} dB | "
            f"{summary['effect_p95']:.3f} dB |"
        )
    report += [
        "",
        "A coluna de comparação direta usa, em cada caso, a referência metodologicamente correspondente. O erro do efeito avalia `[(Sigma com clip − Sigma sem clip) − (openMHA com clip − openMHA sem clip)]` entre 150 Hz e 9 kHz.",
        "",
        "## Perfis prioritários para inspeção",
        "",
    ]
    for level in (45, 65, 85):
        direct_worst = sorted(
            [row for row in clip_metrics if int(row["level_db_spl"]) == level],
            key=lambda row: float(row["sigma_openmha_median_abs_difference_db"]),
            reverse=True,
        )[:3]
        effect_worst = sorted(
            [row for row in metrics if int(row["level_db_spl"]) == level],
            key=lambda row: float(row["effect_median_abs_error_db"]),
            reverse=True,
        )[:3]
        direct_text = ", ".join(
            f"{row['profile']} ({float(row['sigma_openmha_median_abs_difference_db']):.3f} dB)"
            for row in direct_worst
        )
        effect_text = ", ".join(
            f"{row['profile']} ({float(row['effect_median_abs_error_db']):.3f} dB)"
            for row in effect_worst
        )
        report.append(
            f"- {level} dB SPL — maior diferença direta para CEC1: {direct_text}; "
            f"maior erro incremental do clip: {effect_text}."
        )
    report += [
        "",
        "Resultados completos: `processed/softclip_effect_comparison.csv`, `processed/softclip_effect_metrics.csv` e `figures/softclip-effect/`.",
        "",
    ]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "SOFTCLIP_EFFECT_RESULT.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Compared {len(effect_rows)} curve points and wrote {len(metrics)} metric rows")


if __name__ == "__main__":
    main()

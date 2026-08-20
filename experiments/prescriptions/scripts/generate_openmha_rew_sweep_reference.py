#!/usr/bin/env python3
"""Generate openMHA references with the temporal sweep used by the REW campaign.

The electrical campaign used a 1M-sample REW measurement sweep at 48 kHz,
100 Hz to 10 kHz, with a 2 s start delay.  REW's measurement stimulus spans
half the requested lower frequency to twice the requested upper frequency.
The canonical CEC1 openMHA chain runs at 44.1 kHz, so this script preserves the
physical sweep duration and exponential frequency trajectory while rendering
the input at 44.1 kHz.

The output curve is estimated from short log-frequency windows along the
sweep.  This intentionally preserves compressor and limiter history; unlike
the stationary-tone reference, the detector is not reset at each frequency.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly


WORKSPACE = Path(__file__).resolve().parents[3]
GENERATED = WORKSPACE / "experiments" / "prescriptions" / "generated"
CAMPAIGN = (
    WORKSPACE
    / "tiresias-eval-sigma"
    / "rew"
    / "prescription-campaign-2026-08-14"
)
PROFILES = ("N1", "N2", "N3", "N4", "N5", "N6", "N7", "S1", "S2", "S3")
LEVELS = (45, 65, 85)
VARIANTS = {
    "cec1": {
        "config_dir": "one_mic_reference",
        "output_dir": "openmha_rew_sweep",
        "softclip_enabled": True,
    },
    "cec1_no_softclip": {
        "config_dir": "one_mic_reference_no_softclip",
        "output_dir": "openmha_rew_sweep_no_softclip",
        "softclip_enabled": False,
    },
}

REW_SAMPLE_RATE = 48_000
OPENMHA_SAMPLE_RATE = 44_100
REW_SWEEP_SAMPLES = 1_048_576
REQUESTED_START_HZ = 100.0
REQUESTED_END_HZ = 10_000.0
ACTUAL_START_HZ = REQUESTED_START_HZ / 2.0
ACTUAL_END_HZ = min(REQUESTED_END_HZ * 2.0, OPENMHA_SAMPLE_RATE / 2.0)
START_DELAY_SECONDS = 2.0
POSTROLL_SECONDS = 0.5
POINTS_PER_OCTAVE = 24
ANALYSIS_WIDTH_OCTAVES = 1.0 / POINTS_PER_OCTAVE


def frequency_grid(points_per_octave: int = POINTS_PER_OCTAVE) -> np.ndarray:
    count = int(math.floor(points_per_octave * math.log2(10000.0 / 100.0))) + 1
    values = 100.0 * 2.0 ** (np.arange(count, dtype=float) / points_per_octave)
    if values[-1] < 9999.0:
        values = np.append(values, 10000.0)
    return values


def load_rew_sweep(path: Path) -> np.ndarray:
    audio, sample_rate = sf.read(path, always_2d=True)
    mono = np.asarray(audio[:, 0], dtype=np.float64)
    peak = float(np.max(np.abs(mono)))
    if peak <= 0.0:
        raise ValueError(f"REW sweep WAV is silent: {path}")
    active = np.flatnonzero(np.abs(mono) >= peak * 0.05)
    if not active.size:
        raise ValueError(f"Cannot identify active sweep in {path}")
    mono = mono[active[0] : active[-1] + 1]
    if sample_rate != OPENMHA_SAMPLE_RATE:
        divisor = math.gcd(sample_rate, OPENMHA_SAMPLE_RATE)
        mono = resample_poly(
            mono,
            OPENMHA_SAMPLE_RATE // divisor,
            sample_rate // divisor,
        )
    return mono


def make_sweep(
    level_db_spl: int, rew_sweep_wav: Path | None = None
) -> tuple[np.ndarray, np.ndarray, int, int]:
    duration = REW_SWEEP_SAMPLES / REW_SAMPLE_RATE
    preroll_samples = round(START_DELAY_SECONDS * OPENMHA_SAMPLE_RATE)
    postroll_samples = round(POSTROLL_SECONDS * OPENMHA_SAMPLE_RATE)
    if rew_sweep_wav is None:
        sweep_samples = round(duration * OPENMHA_SAMPLE_RATE)
        time = np.arange(sweep_samples, dtype=np.float64) / OPENMHA_SAMPLE_RATE
        ratio = ACTUAL_END_HZ / ACTUAL_START_HZ
        angular_scale = 2.0 * math.pi * ACTUAL_START_HZ * duration / math.log(ratio)
        phase = angular_scale * (np.exp(time * math.log(ratio) / duration) - 1.0)
        sweep = np.sin(phase)

        # A short raised-cosine edge avoids discontinuities without affecting the
        # 100 Hz--10 kHz analysis region, well inside the 50 Hz--20 kHz sweep.
        fade_samples = round(0.01 * OPENMHA_SAMPLE_RATE)
        fade = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade_samples) / fade_samples)
        sweep[:fade_samples] *= fade
        sweep[-fade_samples:] *= fade[::-1]
    else:
        sweep = load_rew_sweep(rew_sweep_wav)
        sweep_samples = sweep.size
        duration = sweep_samples / OPENMHA_SAMPLE_RATE

    target_rms_dbfs = float(level_db_spl) - 100.0
    target_rms = 10.0 ** (target_rms_dbfs / 20.0)
    measured_rms = float(np.sqrt(np.mean(np.square(sweep, dtype=np.float64))))
    sweep *= target_rms / measured_rms

    mono = np.concatenate(
        [
            np.zeros(preroll_samples, dtype=np.float64),
            sweep,
            np.zeros(postroll_samples, dtype=np.float64),
        ]
    )
    return np.column_stack([mono, mono, mono, mono]), sweep, preroll_samples, sweep_samples


def rms_dbfs(signal: np.ndarray) -> float:
    rms = float(np.sqrt(np.mean(np.square(signal, dtype=np.float64))))
    return 20.0 * math.log10(max(rms, 1e-30))


def frequency_time(frequency_hz: float, duration: float) -> float:
    return duration * math.log(frequency_hz / ACTUAL_START_HZ) / math.log(
        ACTUAL_END_HZ / ACTUAL_START_HZ
    )


def estimate_delay_samples(input_mono: np.ndarray, output_mono: np.ndarray) -> int:
    """Estimate gross openMHA latency from the first reliably nonzero samples."""
    input_peak = float(np.max(np.abs(input_mono)))
    output_peak = float(np.max(np.abs(output_mono)))
    input_candidates = np.flatnonzero(np.abs(input_mono) > input_peak * 1e-7)
    output_candidates = np.flatnonzero(np.abs(output_mono) > output_peak * 1e-7)
    if not input_candidates.size or not output_candidates.size:
        return 0
    delay = int(output_candidates[0] - input_candidates[0])
    return max(0, min(delay, round(0.2 * OPENMHA_SAMPLE_RATE)))


def extract_curve(
    input_mono: np.ndarray,
    output_mono: np.ndarray,
    preroll_samples: int,
    sweep_samples: int,
) -> tuple[list[dict[str, float]], int]:
    duration = sweep_samples / OPENMHA_SAMPLE_RATE
    delay_samples = estimate_delay_samples(input_mono, output_mono)
    half_window_seconds = duration * ANALYSIS_WIDTH_OCTAVES / 2.0 / math.log2(
        ACTUAL_END_HZ / ACTUAL_START_HZ
    )
    half_window_samples = max(256, round(half_window_seconds * OPENMHA_SAMPLE_RATE))
    rows: list[dict[str, float]] = []
    for frequency in frequency_grid():
        centre = preroll_samples + round(
            frequency_time(float(frequency), duration) * OPENMHA_SAMPLE_RATE
        )
        input_start = max(preroll_samples, centre - half_window_samples)
        input_end = min(preroll_samples + sweep_samples, centre + half_window_samples)
        output_start = input_start + delay_samples
        output_end = input_end + delay_samples
        if output_end > output_mono.size:
            raise RuntimeError(f"Output is too short near {frequency:.1f} Hz")
        input_level = rms_dbfs(input_mono[input_start:input_end])
        output_level = rms_dbfs(output_mono[output_start:output_end])
        rows.append(
            {
                "frequency_hz": float(frequency),
                "input_rms_dbfs": input_level,
                "output_rms_dbfs": output_level,
                "digital_level_change_db": output_level - input_level,
                "calibrated_gain_db": output_level - input_level + 20.0,
            }
        )
    return rows, delay_samples


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def merge_csv_rows(
    path: Path,
    new_rows: list[dict[str, object]],
    key_fields: tuple[str, ...],
    sort_key,
) -> list[dict[str, object]]:
    merged: dict[tuple[str, ...], dict[str, object]] = {}
    if path.is_file():
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                merged[tuple(str(row[field]) for field in key_fields)] = dict(row)
    for row in new_rows:
        merged[tuple(str(row[field]) for field in key_fields)] = row
    return sorted(merged.values(), key=sort_key)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=PROFILES, action="append")
    parser.add_argument("--level", choices=LEVELS, type=int, action="append")
    parser.add_argument("--variant", choices=tuple(VARIANTS), default="cec1")
    parser.add_argument("--mha", default="/usr/local/bin/mha")
    parser.add_argument(
        "--rew-sweep-wav",
        type=Path,
        help=(
            "Measurement-sweep WAV exported by REW 5.31.3, without timing "
            "reference. When omitted, reconstruct the registered sweep parameters."
        ),
    )
    args = parser.parse_args()
    variant = VARIANTS[args.variant]
    profiles = tuple(args.profile) if args.profile else PROFILES
    levels = tuple(args.level) if args.level else LEVELS
    output_dir = CAMPAIGN / "expected" / str(variant["output_dir"])
    input_dir = GENERATED / "inputs"
    audio_output_dir = GENERATED / "outputs"
    input_dir.mkdir(parents=True, exist_ok=True)
    audio_output_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict[str, object]] = []
    delay_records: list[dict[str, object]] = []

    for profile in profiles:
        cfg_relative = (
            Path("openmha_cfg") / str(variant["config_dir"]) / f"{profile}.cfg"
        )
        cfg = GENERATED / cfg_relative
        if not cfg.is_file():
            raise FileNotFoundError(cfg)
        profile_rows: list[dict[str, object]] = []
        for level in levels:
            stimulus, _sweep, preroll_samples, sweep_samples = make_sweep(
                level, args.rew_sweep_wav
            )
            input_file = input_dir / f"{profile}_4ch.wav"
            output_file = audio_output_dir / f"{profile}_openmha.wav"
            log_file = output_dir / f"{profile}_{level}dBSPL_openmha_rew_sweep.log"
            sf.write(input_file, stimulus, OPENMHA_SAMPLE_RATE, subtype="FLOAT")
            output_file.unlink(missing_ok=True)
            subprocess.run(
                [
                    args.mha,
                    "-q",
                    f"--log={log_file}",
                    f"?read:{cfg_relative}",
                    "cmd=start",
                    "cmd=stop",
                    "cmd=quit",
                ],
                cwd=GENERATED,
                check=True,
            )
            output, output_sample_rate = sf.read(output_file, always_2d=True)
            if output_sample_rate != OPENMHA_SAMPLE_RATE or output.shape[1] != 2:
                raise RuntimeError(
                    f"Unexpected openMHA output for {profile}: "
                    f"rate={output_sample_rate}, shape={output.shape}"
                )
            usable = min(stimulus.shape[0], output.shape[0])
            extracted, delay_samples = extract_curve(
                stimulus[:usable, 0], output[:usable, 0], preroll_samples, sweep_samples
            )
            for row in extracted:
                complete = {
                    "profile": profile,
                    "level_db_spl": level,
                    "frequency_hz": f"{row['frequency_hz']:.9f}",
                    "input_rms_dbfs": f"{row['input_rms_dbfs']:.9f}",
                    "output_rms_dbfs_left": f"{row['output_rms_dbfs']:.9f}",
                    "output_rms_dbfs_right": f"{row['output_rms_dbfs']:.9f}",
                    "digital_level_change_db_left": f"{row['digital_level_change_db']:.9f}",
                    "digital_level_change_db_right": f"{row['digital_level_change_db']:.9f}",
                    "calibrated_gain_db": f"{row['calibrated_gain_db']:.9f}",
                    "left_right_difference_db": "0.000000000",
                    "sweep_duration_seconds": f"{sweep_samples / OPENMHA_SAMPLE_RATE:.9f}",
                    "rew_equivalent_length_samples": REW_SWEEP_SAMPLES,
                    "rew_equivalent_sample_rate_hz": REW_SAMPLE_RATE,
                    "openmha_sample_rate_hz": OPENMHA_SAMPLE_RATE,
                    "analysis_width_octaves": f"{ANALYSIS_WIDTH_OCTAVES:.9f}",
                    "delay_samples": delay_samples,
                    "baseline": "CEC1 one_mic_reference; REW-matched continuous sweep",
                }
                profile_rows.append(complete)
                all_rows.append(complete)
            delay_records.append(
                {
                    "profile": profile,
                    "level_db_spl": level,
                    "delay_samples": delay_samples,
                    "delay_ms": 1000.0 * delay_samples / OPENMHA_SAMPLE_RATE,
                }
            )
            input_file.unlink(missing_ok=True)
            output_file.unlink(missing_ok=True)
            print(
                f"{args.variant} {profile} {level} dB SPL: "
                f"{len(extracted)} points, delay={delay_samples} samples"
            )
        profile_path = output_dir / f"{profile}_openmha_rew_sweep_reference.csv"
        if len(levels) != len(LEVELS):
            profile_rows = merge_csv_rows(
                profile_path,
                profile_rows,
                ("profile", "level_db_spl", "frequency_hz"),
                lambda row: (int(row["level_db_spl"]), float(row["frequency_hz"])),
            )
        write_csv(profile_path, profile_rows)

    all_path = output_dir / "openmha_rew_sweep_reference_all_profiles.csv"
    delay_path = output_dir / "openmha_rew_sweep_delay_diagnostics.csv"
    if len(profiles) != len(PROFILES) or len(levels) != len(LEVELS):
        all_rows = merge_csv_rows(
            all_path,
            all_rows,
            ("profile", "level_db_spl", "frequency_hz"),
            lambda row: (
                PROFILES.index(str(row["profile"])),
                int(row["level_db_spl"]),
                float(row["frequency_hz"]),
            ),
        )
        delay_records = merge_csv_rows(
            delay_path,
            delay_records,
            ("profile", "level_db_spl"),
            lambda row: (
                PROFILES.index(str(row["profile"])),
                int(row["level_db_spl"]),
            ),
        )
    write_csv(all_path, all_rows)
    write_csv(delay_path, delay_records)
    metadata = {
        "profiles": list(profiles),
        "levels_db_spl": list(levels),
        "variant": args.variant,
        "softclip_enabled": bool(variant["softclip_enabled"]),
        "requested_frequency_range_hz": [REQUESTED_START_HZ, REQUESTED_END_HZ],
        "actual_sweep_frequency_range_hz": [ACTUAL_START_HZ, ACTUAL_END_HZ],
        "rew_length_samples": REW_SWEEP_SAMPLES,
        "rew_sample_rate_hz": REW_SAMPLE_RATE,
        "sweep_duration_seconds": REW_SWEEP_SAMPLES / REW_SAMPLE_RATE,
        "start_delay_seconds": START_DELAY_SECONDS,
        "openmha_sample_rate_hz": OPENMHA_SAMPLE_RATE,
        "analysis_width_octaves": ANALYSIS_WIDTH_OCTAVES,
        "input_calibration": "0 dBFS = 100 dB SPL",
        "output_calibration": "0 dBFS = 120 dB SPL",
        "calibrated_gain_equation": "output_dBFS - input_dBFS + 20 dB",
        "stimulus_fidelity": (
            "REW 5.31.3 exported measurement sweep WAV"
            if args.rew_sweep_wav
            else "REW-parameter-matched synthetic measurement sweep"
        ),
        "rew_sweep_wav": str(args.rew_sweep_wav) if args.rew_sweep_wav else None,
        "clarity_commit": "9df6486fb0bddc7619b3b99f1b3a5c72c109a3ec",
        "openmha": "4.17.0 (444d2cba8866)",
        "config_sha256": {
            profile: hashlib.sha256(
                (
                    GENERATED
                    / "openmha_cfg"
                    / str(variant["config_dir"])
                    / f"{profile}.cfg"
                ).read_bytes()
            ).hexdigest()
            for profile in profiles
        },
    }
    (output_dir / "OPENMHA_REW_SWEEP_METADATA.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()

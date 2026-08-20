# Efeito do SoftClip — Sigma medido × openMHA CEC1

A comparação subtrai, ponto a ponto, a campanha `no-softclip` da campanha `cec1-softclip`. A mesma subtração é aplicada às referências openMHA. Assim, o resultado isola o efeito incremental do limitador das prescrições, do banco de filtros e da atenuação fixa de saída.

| Nível | Sigma sem clip × openMHA sem clip | Sigma com clip × CEC1 com clip | Erro mediano do efeito do clip | P95 mediano do efeito |
|---:|---:|---:|---:|---:|
| 45 dB SPL | 1.971 dB | 2.626 dB | 1.233 dB | 5.212 dB |
| 65 dB SPL | 1.749 dB | 1.164 dB | 1.306 dB | 5.156 dB |
| 85 dB SPL | 2.074 dB | 1.781 dB | 1.539 dB | 5.553 dB |

A coluna de comparação direta usa, em cada caso, a referência metodologicamente correspondente. O erro do efeito avalia `[(Sigma com clip − Sigma sem clip) − (openMHA com clip − openMHA sem clip)]` entre 150 Hz e 9 kHz.

## Perfis prioritários para inspeção

- 45 dB SPL — maior diferença direta para CEC1: N6 (5.737 dB), N5 (5.079 dB), S2 (4.143 dB); maior erro incremental do clip: N6 (6.452 dB), N5 (5.257 dB), N7 (4.860 dB).
- 65 dB SPL — maior diferença direta para CEC1: S2 (4.779 dB), S3 (3.319 dB), N4 (1.544 dB); maior erro incremental do clip: N7 (5.041 dB), N6 (4.935 dB), S2 (3.331 dB).
- 85 dB SPL — maior diferença direta para CEC1: S2 (4.434 dB), S3 (3.651 dB), N5 (2.495 dB); maior erro incremental do clip: N7 (5.408 dB), N6 (5.001 dB), S2 (3.112 dB).

Resultados completos: `processed/softclip_effect_comparison.csv`, `processed/softclip_effect_metrics.csv` e `figures/softclip-effect/`.

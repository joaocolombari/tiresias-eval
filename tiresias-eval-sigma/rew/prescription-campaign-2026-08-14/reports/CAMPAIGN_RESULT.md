# Resultado da campanha de prescrições

Este relatório foi gerado automaticamente. As curvas usam ganho relativo `prescrição - unity`, de modo que a atenuação interna de saída de -22.000 dB aplicada igualmente às duas condições cancela na análise.

- Perfis processados: 10
- Níveis por perfil: 45, 65, 85 dB SPL equivalentes
- Baseline openMHA CEC1: presente
- Métricas: 150 Hz a 9 kHz, magnitude, mediana local total de 1/48 de oitava
- Integridade dos exports REW: 33 PASS, 0 REVIEW
- O baseline openMHA preserva a calibração de saída e o soft clip da configuração CEC1; diferenças nas prescrições severas podem incluir o efeito desse estágio, ausente no Sigma atual.

## Síntese

- Mediana global do erro absoluto medido–modelo Sigma: 0.067 dB.
- Em 45 dB SPL, a mediana do erro foi 0.231 dB e a mediana do P95 foi 0.892 dB. O aumento de dispersão é compatível com a amplificação do piso de ruído nas prescrições profundas.
- Em 65 e 85 dB SPL, as medianas do erro foram 0.059 e 0.028 dB, respectivamente.
- A diferença mediana medida–openMHA cresceu de 2.655 dB em 45 dB SPL para 5.901 dB em 85 dB SPL. Como o Sigma medido continua próximo do próprio modelo, essa divergência aponta para diferenças entre as cadeias de processamento, não para falha no carregamento das LUTs.

## Métricas por perfil e nível

| Perfil | Nível | Mediana medido–modelo | P95 medido–modelo | Mediana medido–openMHA | P95 medido–openMHA | Mediana modelo–openMHA |
|---|---:|---:|---:|---:|---:|---:|
| N1 | 45 dB | 0.252071 | 1.212044 | 0.989696 | 3.358333 | 0.741083 |
| N1 | 65 dB | 0.036949 | 0.359451 | 0.364912 | 2.160389 | 0.561841 |
| N1 | 85 dB | 0.010000 | 0.042029 | 0.061766 | 3.854103 | 0.087383 |
| N2 | 45 dB | 0.248544 | 0.939368 | 1.413120 | 3.227696 | 1.450393 |
| N2 | 65 dB | 0.035438 | 1.134741 | 0.444200 | 1.325880 | 0.485086 |
| N2 | 85 dB | 0.015718 | 0.134513 | 1.072957 | 4.599632 | 1.080938 |
| N3 | 45 dB | 0.234380 | 0.851925 | 1.932409 | 7.745817 | 2.042916 |
| N3 | 65 dB | 0.045738 | 2.685328 | 1.058055 | 6.360470 | 1.305074 |
| N3 | 85 dB | 0.023984 | 0.341619 | 2.497074 | 6.488681 | 2.502179 |
| N4 | 45 dB | 0.218888 | 0.850439 | 2.530509 | 11.708705 | 2.536699 |
| N4 | 65 dB | 0.065401 | 3.779590 | 2.353848 | 10.101950 | 2.996030 |
| N4 | 85 dB | 0.065316 | 1.385566 | 5.102178 | 10.124637 | 5.354986 |
| N5 | 45 dB | 0.231423 | 0.890022 | 2.780476 | 9.358101 | 2.895640 |
| N5 | 65 dB | 0.047890 | 3.694240 | 6.073213 | 10.440691 | 6.537059 |
| N5 | 85 dB | 0.108921 | 1.580412 | 10.880327 | 13.627116 | 11.037161 |
| N6 | 45 dB | 0.229360 | 0.883959 | 7.722724 | 11.669701 | 7.936840 |
| N6 | 65 dB | 0.068953 | 5.051116 | 12.494695 | 13.858206 | 12.664505 |
| N6 | 85 dB | 0.133503 | 3.632879 | 14.757397 | 17.089963 | 14.933546 |
| N7 | 45 dB | 0.225985 | 0.893578 | 10.203256 | 12.049331 | 10.276848 |
| N7 | 65 dB | 0.084520 | 4.511856 | 13.737365 | 14.920130 | 13.953675 |
| N7 | 85 dB | 0.152763 | 3.697819 | 15.639641 | 18.179550 | 15.823581 |
| S1 | 45 dB | 0.258508 | 1.225219 | 1.865636 | 13.882992 | 1.492815 |
| S1 | 65 dB | 0.066003 | 0.358273 | 0.850097 | 10.782494 | 0.859806 |
| S1 | 85 dB | 0.011520 | 0.091541 | 1.772928 | 7.387501 | 1.777088 |
| S2 | 45 dB | 0.230276 | 1.069722 | 6.686584 | 17.382372 | 6.874479 |
| S2 | 65 dB | 0.062324 | 1.142459 | 7.471406 | 18.079814 | 7.617564 |
| S2 | 85 dB | 0.024429 | 0.192241 | 7.808298 | 12.317773 | 7.877504 |
| S3 | 45 dB | 0.228658 | 0.869119 | 3.196434 | 10.024221 | 3.273089 |
| S3 | 65 dB | 0.055996 | 2.157033 | 3.855913 | 8.850596 | 3.762568 |
| S3 | 85 dB | 0.031393 | 0.183429 | 6.700097 | 11.551420 | 6.692228 |

Todos os valores da tabela são diferenças absolutas em dB. Consulte `processed/comparison_metrics.csv` para máximos e métricas completas, `processed/rew_export_integrity.csv` para a auditoria dos exports e `figures/` para as figuras por perfil.

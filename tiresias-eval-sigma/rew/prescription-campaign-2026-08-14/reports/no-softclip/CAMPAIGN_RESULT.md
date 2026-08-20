# Resultado da campanha de prescrições — Sigma sem SoftClip

Este relatório foi gerado automaticamente. As curvas usam ganho relativo `prescrição - unity`, de modo que a atenuação interna de saída de -22.000 dB aplicada igualmente às duas condições cancela na análise.

- Perfis processados: 10
- Dataset: `no-softclip` (`raw/no-softclip`)
- Níveis por perfil: 45, 65, 85 dB SPL equivalentes
- Baseline openMHA CEC1 one-mic com soft clip: presente
- Controle CEC1 one-mic sem soft clip: presente
- Métricas: 150 Hz a 9 kHz, magnitude, mediana local total de 1/48 de oitava
- Integridade dos exports REW: 33 PASS, 0 REVIEW
- As duas referências elétricas usam a cadeia GHA da CEC1 com ADM bypassado. A baseline preserva o soft clip; o controle mantém o restante da cadeia e muda somente `mha.calib_out.do_clipping` de `yes` para `no`.
- Os marcadores CAMFIT são ganhos prescritos internamente para as oito bandas ativas. Eles não constituem uma curva contínua e não incluem detector, banco de filtros, recombinação ou soft clip.

## Síntese

- Mediana global do erro absoluto medido–modelo Sigma sem SoftClip: 0.067 dB. Para o dataset com SoftClip, este número quantifica também o efeito deliberado do limitador e não deve ser interpretado como erro de implementação.
- Em 45 dB SPL, a mediana do erro foi 0.231 dB e a mediana do P95 foi 0.892 dB. O aumento de dispersão é compatível com a amplificação do piso de ruído nas prescrições profundas.
- Em 65 e 85 dB SPL, as medianas do erro foram 0.059 e 0.028 dB, respectivamente.
- Referência primária deste dataset: CEC1 one-mic sem soft clip. A diferença absoluta mediana agregada por perfil foi 1.971, 1.749 e 2.074 dB em 45, 65 e 85 dB SPL, respectivamente.
- Sem soft clip, a diferença mediana medida–openMHA em 85 dB SPL passa de 5.901 para 2.074 dB. A direção e a magnitude variam com perfil e frequência; o controle deve ser analisado separadamente da baseline CEC1.

## Métricas por perfil e nível

| Perfil | Nível | Mediana medido–modelo | P95 medido–modelo | Mediana medido–CEC1 + clip | P95 medido–CEC1 + clip | Mediana medido–CEC1 sem clip | Mediana efeito soft clip | Mediana modelo–CEC1 + clip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| N1 | 45 dB | 0.252071 | 1.212044 | 0.989696 | 3.358333 | 0.989696 | 0.000000 | 0.741083 |
| N1 | 65 dB | 0.036949 | 0.359451 | 0.364912 | 2.160389 | 0.364912 | 0.000000 | 0.561841 |
| N1 | 85 dB | 0.010000 | 0.042029 | 0.061766 | 3.854103 | 0.215584 | 0.000000 | 0.087383 |
| N2 | 45 dB | 0.248544 | 0.939368 | 1.413120 | 3.227696 | 1.413120 | 0.000000 | 1.450393 |
| N2 | 65 dB | 0.035438 | 1.134741 | 0.444200 | 1.325880 | 0.444200 | 0.000000 | 0.485086 |
| N2 | 85 dB | 0.015718 | 0.134513 | 1.072957 | 4.599632 | 0.580250 | 0.000000 | 1.080938 |
| N3 | 45 dB | 0.234380 | 0.851925 | 1.932409 | 7.745817 | 1.932409 | 0.000000 | 2.042916 |
| N3 | 65 dB | 0.045738 | 2.685328 | 1.058055 | 6.360470 | 1.058055 | 0.000000 | 1.305074 |
| N3 | 85 dB | 0.023984 | 0.341619 | 2.497074 | 6.488681 | 1.217061 | 1.435863 | 2.502179 |
| N4 | 45 dB | 0.218888 | 0.850439 | 2.530509 | 11.708705 | 2.941185 | 0.000000 | 2.536699 |
| N4 | 65 dB | 0.065401 | 3.779590 | 2.353848 | 10.101950 | 2.025188 | 0.000000 | 2.996030 |
| N4 | 85 dB | 0.065316 | 1.385566 | 5.102178 | 10.124637 | 1.652177 | 2.882896 | 5.354986 |
| N5 | 45 dB | 0.231423 | 0.890022 | 2.780476 | 9.358101 | 2.447699 | 0.000000 | 2.895640 |
| N5 | 65 dB | 0.047890 | 3.694240 | 6.073213 | 10.440691 | 1.177790 | 4.358086 | 6.537059 |
| N5 | 85 dB | 0.108921 | 1.580412 | 10.880327 | 13.627116 | 2.954252 | 8.223460 | 11.037161 |
| N6 | 45 dB | 0.229360 | 0.883959 | 7.722724 | 11.669701 | 2.010205 | 6.519174 | 7.936840 |
| N6 | 65 dB | 0.068953 | 5.051116 | 12.494695 | 13.858206 | 3.678827 | 9.446010 | 12.664505 |
| N6 | 85 dB | 0.133503 | 3.632879 | 14.757397 | 17.089963 | 5.331631 | 8.965209 | 14.933546 |
| N7 | 45 dB | 0.225985 | 0.893578 | 10.203256 | 12.049331 | 2.780106 | 9.152192 | 10.276848 |
| N7 | 65 dB | 0.084520 | 4.511856 | 13.737365 | 14.920130 | 4.293511 | 9.892910 | 13.953675 |
| N7 | 85 dB | 0.152763 | 3.697819 | 15.639641 | 18.179550 | 6.142192 | 8.870381 | 15.823581 |
| S1 | 45 dB | 0.258508 | 1.225219 | 1.865636 | 13.882992 | 1.865636 | 0.000000 | 1.492815 |
| S1 | 65 dB | 0.066003 | 0.358273 | 0.850097 | 10.782494 | 1.472313 | 0.000000 | 0.859806 |
| S1 | 85 dB | 0.011520 | 0.091541 | 1.772928 | 7.387501 | 1.081141 | 0.000000 | 1.777088 |
| S2 | 45 dB | 0.230276 | 1.069722 | 6.686584 | 17.382372 | 1.741216 | 0.000000 | 6.874479 |
| S2 | 65 dB | 0.062324 | 1.142459 | 7.471406 | 18.079814 | 3.235066 | 0.000000 | 7.617564 |
| S2 | 85 dB | 0.024429 | 0.192241 | 7.808298 | 12.317773 | 3.364000 | 0.816410 | 7.877504 |
| S3 | 45 dB | 0.228658 | 0.869119 | 3.196434 | 10.024221 | 2.944378 | 0.000000 | 3.273089 |
| S3 | 65 dB | 0.055996 | 2.157033 | 3.855913 | 8.850596 | 2.468887 | 0.000000 | 3.762568 |
| S3 | 85 dB | 0.031393 | 0.183429 | 6.700097 | 11.551420 | 2.495358 | 3.777608 | 6.692228 |

## Fidelidade aos pontos prescritos pela CAMFIT

Os valores abaixo são medianas do erro absoluto nos oito centros de banda ativos, agregadas sobre os dez audiogramas. Essa métrica avalia os ganhos nos pontos prescritos; não avalia a forma entre bandas.

| Nível | Sigma medido | Sigma teórico | CEC1 one-mic + soft clip | CEC1 one-mic sem soft clip |
|---:|---:|---:|---:|---:|
| 45 dB SPL | 2.783 dB | 2.715 dB | 1.413 dB | 0.635 dB |
| 65 dB SPL | 3.568 dB | 3.557 dB | 2.267 dB | 0.949 dB |
| 85 dB SPL | 2.601 dB | 2.600 dB | 2.513 dB | 1.233 dB |

Todos os valores da tabela são diferenças absolutas em dB. Consulte `processed/comparison_metrics.csv` para máximos e métricas completas, `processed/rew_export_integrity.csv` para a auditoria dos exports e `figures/` para as figuras por perfil.

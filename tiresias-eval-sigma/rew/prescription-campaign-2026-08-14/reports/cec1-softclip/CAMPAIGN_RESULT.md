# Resultado da campanha de prescrições — Sigma com SoftClip CEC1

Este relatório foi gerado automaticamente. As curvas usam ganho relativo `prescrição - unity`, de modo que a atenuação interna de saída de -22.000 dB aplicada igualmente às duas condições cancela na análise.

- Perfis processados: 10
- Dataset: `cec1-softclip` (`raw/cec1-softclip`)
- Níveis por perfil: 45, 65, 85 dB SPL equivalentes
- Baseline openMHA CEC1 one-mic com soft clip: presente
- Controle CEC1 one-mic sem soft clip: presente
- Métricas: 150 Hz a 9 kHz, magnitude, mediana local total de 1/48 de oitava
- Integridade dos exports REW: 33 PASS, 0 REVIEW
- As duas referências elétricas usam a cadeia GHA da CEC1 com ADM bypassado. A baseline preserva o soft clip; o controle mantém o restante da cadeia e muda somente `mha.calib_out.do_clipping` de `yes` para `no`.
- Os marcadores CAMFIT são ganhos prescritos internamente para as oito bandas ativas. Eles não constituem uma curva contínua e não incluem detector, banco de filtros, recombinação ou soft clip.

## Síntese

- Mediana global do erro absoluto medido–modelo Sigma sem SoftClip: 1.986 dB. Para o dataset com SoftClip, este número quantifica também o efeito deliberado do limitador e não deve ser interpretado como erro de implementação.
- Em 45 dB SPL, a mediana do erro foi 0.997 dB e a mediana do P95 foi 2.632 dB. O aumento de dispersão é compatível com a amplificação do piso de ruído nas prescrições profundas.
- Em 65 e 85 dB SPL, as medianas do erro foram 1.986 e 3.804 dB, respectivamente.
- Referência primária deste dataset: CEC1 one-mic + soft clip. A diferença absoluta mediana agregada por perfil foi 2.626, 1.164 e 1.781 dB em 45, 65 e 85 dB SPL, respectivamente.
- Sem soft clip, a diferença mediana medida–openMHA em 85 dB SPL passa de 1.781 para 1.843 dB. A direção e a magnitude variam com perfil e frequência; o controle deve ser analisado separadamente da baseline CEC1.

## Métricas por perfil e nível

| Perfil | Nível | Mediana medido–modelo | P95 medido–modelo | Mediana medido–CEC1 + clip | P95 medido–CEC1 + clip | Mediana medido–CEC1 sem clip | Mediana efeito soft clip | Mediana modelo–CEC1 + clip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| N1 | 45 dB | 0.258234 | 1.147161 | 1.007296 | 3.375327 | 1.007296 | 0.000000 | 0.741083 |
| N1 | 65 dB | 0.035998 | 0.323126 | 0.378235 | 2.173862 | 0.378235 | 0.000000 | 0.561841 |
| N1 | 85 dB | 0.006210 | 0.046483 | 0.067242 | 3.862953 | 0.222584 | 0.000000 | 0.087383 |
| N2 | 45 dB | 0.233202 | 1.088613 | 1.463873 | 3.329690 | 1.463873 | 0.000000 | 1.450393 |
| N2 | 65 dB | 0.032867 | 1.169591 | 0.443845 | 1.326898 | 0.443845 | 0.000000 | 0.485086 |
| N2 | 85 dB | 0.016497 | 0.141044 | 1.059956 | 4.608182 | 0.574738 | 0.000000 | 1.080938 |
| N3 | 45 dB | 0.222522 | 0.836716 | 2.082581 | 7.766104 | 2.082581 | 0.000000 | 2.042916 |
| N3 | 65 dB | 0.053140 | 2.748627 | 1.062186 | 6.380920 | 1.062186 | 0.000000 | 1.305074 |
| N3 | 85 dB | 0.092908 | 1.144363 | 2.491574 | 5.437611 | 1.217702 | 1.435863 | 2.502179 |
| N4 | 45 dB | 0.915641 | 2.230374 | 2.097520 | 10.165851 | 3.270509 | 0.000000 | 2.536699 |
| N4 | 65 dB | 1.850767 | 4.081803 | 1.544413 | 7.238568 | 1.747843 | 0.000000 | 2.996030 |
| N4 | 85 dB | 3.693835 | 5.585340 | 1.788178 | 4.632064 | 1.666851 | 2.882896 | 5.354986 |
| N5 | 45 dB | 5.691111 | 6.510632 | 5.078631 | 9.297245 | 6.263572 | 0.000000 | 2.895640 |
| N5 | 65 dB | 7.596056 | 8.628882 | 1.265108 | 3.169179 | 6.043595 | 4.358086 | 6.537059 |
| N5 | 85 dB | 9.597154 | 10.485876 | 2.494508 | 3.876106 | 5.571302 | 8.223460 | 11.037161 |
| N6 | 45 dB | 13.110194 | 14.139997 | 5.737280 | 10.726064 | 12.617817 | 6.519174 | 7.936840 |
| N6 | 65 dB | 14.318169 | 16.418530 | 1.523733 | 3.006384 | 9.900285 | 9.446010 | 12.664505 |
| N6 | 85 dB | 14.636026 | 16.851684 | 0.833719 | 4.080511 | 7.751513 | 8.965209 | 14.933546 |
| N7 | 45 dB | 13.929308 | 14.689475 | 3.794906 | 7.024050 | 12.630446 | 9.152192 | 10.276848 |
| N7 | 65 dB | 14.850070 | 16.610822 | 0.906181 | 2.202762 | 10.149885 | 9.892910 | 13.953675 |
| N7 | 85 dB | 15.138245 | 17.538315 | 0.882761 | 4.073718 | 7.944130 | 8.870381 | 15.823581 |
| S1 | 45 dB | 0.246073 | 1.084503 | 1.749194 | 14.028836 | 1.749194 | 0.000000 | 1.492815 |
| S1 | 65 dB | 0.066342 | 0.325453 | 0.850782 | 10.722942 | 1.504313 | 0.000000 | 0.859806 |
| S1 | 85 dB | 0.019647 | 1.508903 | 1.773928 | 5.800907 | 1.325959 | 0.000000 | 1.777088 |
| S2 | 45 dB | 3.212209 | 5.773504 | 4.143318 | 14.037912 | 3.431702 | 0.000000 | 6.874479 |
| S2 | 65 dB | 3.240481 | 5.670857 | 4.779298 | 13.790211 | 3.590973 | 0.000000 | 7.617564 |
| S2 | 85 dB | 3.915832 | 6.314794 | 4.434300 | 7.224130 | 2.464387 | 0.816410 | 7.877504 |
| S3 | 45 dB | 1.078587 | 3.033628 | 3.153527 | 8.769407 | 3.088590 | 0.000000 | 3.273089 |
| S3 | 65 dB | 2.121309 | 4.168330 | 3.319061 | 7.131402 | 2.190266 | 0.000000 | 3.762568 |
| S3 | 85 dB | 3.914244 | 6.256405 | 3.651136 | 5.903130 | 2.019217 | 3.777608 | 6.692228 |

## Fidelidade aos pontos prescritos pela CAMFIT

Os valores abaixo são medianas do erro absoluto nos oito centros de banda ativos, agregadas sobre os dez audiogramas. Essa métrica avalia os ganhos nos pontos prescritos; não avalia a forma entre bandas.

| Nível | Sigma medido | Sigma teórico | CEC1 one-mic + soft clip | CEC1 one-mic sem soft clip |
|---:|---:|---:|---:|---:|
| 45 dB SPL | 2.845 dB | 2.715 dB | 1.413 dB | 0.635 dB |
| 65 dB SPL | 2.579 dB | 3.557 dB | 2.267 dB | 0.949 dB |
| 85 dB SPL | 2.349 dB | 2.600 dB | 2.513 dB | 1.233 dB |

Todos os valores da tabela são diferenças absolutas em dB. Consulte `processed/comparison_metrics.csv` para máximos e métricas completas, `processed/rew_export_integrity.csv` para a auditoria dos exports e `figures/` para as figuras por perfil.

# Comparação like-for-like — sweep contínuo REW × openMHA

O openMHA foi reprocessado com um sweep exponencial contínuo que preserva os parâmetros temporais da campanha REW: 1M amostras a 48 kHz (21,845333 s), faixa solicitada de 100 Hz a 10 kHz, trajetória efetiva de 50 Hz a 20 kHz e 2 s de pré-roll. A cadeia CEC1 permanece em 44,1 kHz; portanto, a duração física e a trajetória frequencial foram preservadas após reamostragem temporal.

## Resultado agregado

| Condição | Referência | 45 dB SPL | 65 dB SPL | 85 dB SPL |
|---|---|---:|---:|---:|
| CEC1 sem SoftClip | openMHA, mesmo sweep contínuo | 2.027 dB | 1.764 dB | 2.158 dB |
| CEC1 sem SoftClip | openMHA, tons estacionários | 1.971 dB | 1.749 dB | 2.074 dB |
| CEC1 com SoftClip | openMHA, mesmo sweep contínuo | 2.642 dB | 1.194 dB | 1.797 dB |
| CEC1 com SoftClip | openMHA, tons estacionários | 2.626 dB | 1.164 dB | 1.781 dB |

Os valores são medianas, entre os dez audiogramas, da diferença absoluta mediana entre 150 Hz e 9 kHz.

## Efeito do protocolo somente no openMHA

| Condição | 45 dB SPL | 65 dB SPL | 85 dB SPL |
|---|---:|---:|---:|
| CEC1 sem SoftClip | 0.023 dB | 0.035 dB | 0.033 dB |
| CEC1 com SoftClip | 0.018 dB | 0.028 dB | 0.017 dB |

Essa tabela isola quanto a referência openMHA muda ao trocar tons estacionários pelo sweep contínuo, sem envolver o SigmaDSP.

## Limite de rastreabilidade

O estímulo reproduz os parâmetros e a história temporal registrados nos exports, mas não é bit a bit o arquivo interno do REW 5.31.3. A documentação do REW informa que o measurement sweep pode mudar entre versões. Para encerrar essa incerteza residual, deve-se exportar o measurement sweep como WAV no próprio REW 5.31.3 e repetir o processamento usando esse WAV como entrada.

Dados completos: `processed/rew-sweep-like-for-like/comparison_metrics.csv` e `comparison_curves.csv`. Figuras: `figures/rew-sweep-like-for-like/`.

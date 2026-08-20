# Índice dos resultados da campanha

## Variantes preservadas

- `no-softclip/CAMPAIGN_RESULT.md`: campanha original sem limitador;
- `cec1-softclip/CAMPAIGN_RESULT.md`: campanha final com SoftClip CEC1;
- `softclip-effect/SOFTCLIP_EFFECT_RESULT.md`: diferença incremental entre as
  duas campanhas confrontada com a mesma diferença no openMHA.
- `rew-sweep-like-for-like/LIKE_FOR_LIKE_RESULT.md`: comparação refeita com o
  openMHA excitado por um sweep contínuo com a mesma duração e trajetória
  temporal da campanha REW.
- `repeatability/N7_REPEATABILITY_RESULT.md`: repetição pontual da N7 com
  SoftClip em 1 kHz nos três níveis da campanha.

Os dados brutos correspondentes ficam em `../raw/no-softclip/` e
`../raw/cec1-softclip/`. Contagem, volume e hash agregado por conteúdo estão
em `../RAW_DATASET_INVENTORY.csv`.

## Síntese da campanha final

| Nível | Sem clip × openMHA sem clip | Com clip × CEC1 com clip | Mudança |
|---:|---:|---:|---:|
| 45 dB SPL | 1,971 dB | 2,626 dB | piora de 0,654 dB |
| 65 dB SPL | 1,749 dB | 1,164 dB | melhora de 0,585 dB |
| 85 dB SPL | 2,074 dB | 1,781 dB | melhora de 0,293 dB |

Os valores são medianas, entre os dez perfis, da diferença absoluta mediana
em frequência de 150 Hz a 9 kHz. Cada implementação é comparada à referência
metodologicamente correspondente.

O erro mediano do efeito incremental do SoftClip em relação ao efeito no
openMHA foi 1,233 dB, 1,306 dB e 1,539 dB em 45, 65 e 85 dB SPL,
respectivamente. Portanto, o limitador melhora a correspondência direta nos
dois níveis quantitativos mais altos, mas não reproduz integralmente a forma
frequencial do soft clip da CEC1 em todos os perfis.

## Controle com o mesmo sweep

Reprocessar o openMHA com o sweep contínuo alterou a referência em somente
0,017 a 0,035 dB na mediana agregada. A diferença Sigma–openMHA permaneceu em
2,642, 1,194 e 1,797 dB com SoftClip, contra 2,626, 1,164 e 1,781 dB usando
tons estacionários. Portanto, a discrepância observada não é explicada pelo
uso de sweep no Sigma e tons estacionários no openMHA.

O sweep reproduz os parâmetros registrados da campanha, mas ainda não é bit a
bit o gerado internamente pelo REW 5.31.3. O fechamento dessa incerteza residual
requer exportar o measurement sweep como WAV na mesma versão do REW.

## Encerramento da aquisição

O controle N7 em 1 kHz apresentou desvio máximo de ganho de `0,28 dB`, mediana
do desvio absoluto de `0,10 dB` e deriva máxima da referência unity de
`0,06 dB`. Os três níveis passaram nos limites definidos antes da repetição.
A rodada de aquisição foi, portanto, encerrada com **GO**.

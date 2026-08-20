# Controle de repetibilidade N7 em 1 kHz — 20/08/2026

A condição N7 com SoftClip foi repetida nos três níveis da campanha. O ganho é
calculado na própria sessão como `N7 + SoftClip − unity`, eliminando deslocamentos
comuns do caminho de medição.

| Nível | Unity anterior | Unity repetido | N7 anterior | N7 repetido | Ganho anterior | Ganho repetido | Diferença |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 45 dB SPL | −82,26 dBV | −82,20 dBV | −36,34 dBV | −36,56 dBV | +45,92 dB | +45,64 dB | −0,28 dB |
| 65 dB SPL | −62,27 dBV | −62,22 dBV | −33,90 dBV | −33,86 dBV | +28,37 dB | +28,36 dB | −0,01 dB |
| 85 dB SPL | −42,23 dBV | −42,22 dBV | −32,68 dBV | −32,57 dBV | +9,55 dB | +9,65 dB | +0,10 dB |

## Decisão

**GO.** O maior desvio absoluto do ganho foi `0,28 dB`, a mediana dos três
desvios absolutos foi `0,10 dB` e a maior deriva da referência unity foi
`0,06 dB`. Os três pontos ficaram dentro dos limites definidos antes da
repetição: `±1,0 dB` em 45 dB SPL e `±0,5 dB` em 65 e 85 dB SPL.

Esse controle demonstra repetibilidade pontual em 1 kHz para a prescrição N7
nos três níveis. Ele não deve ser descrito como repetição integral das curvas
em frequência.

Dados tabulares: `processed/repeatability/N7_1kHz_repeatability.csv`.

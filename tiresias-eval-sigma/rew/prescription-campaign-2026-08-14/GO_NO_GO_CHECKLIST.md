# Go/no-go — campanha de prescrições

## Antes de energizar e medir

- [ ] Laboratório, computador, versões, seriais e cabeamento registrados no JSON da campanha.
- [x] Scarlett sem ganho adicional, calibrada para **9,74727 Vrms = 0 dBFS**.
- [ ] Saída de monitoração baixa e fones desconectados durante escritas de parâmetros.
- [ ] REW em 48 kHz, 100 Hz–10 kHz, 1M, um sweep, start delay 2 s, sem timing reference.
- [ ] Projeto `tiresias-eval.dspproj` aberto no SigmaStudio 4.7.
- [ ] **Link Compile Download** concluído sem erro.
- [x] `output_headroom = −22 dB` antes de `SDSP OUT`; `DAC_VOL0/1 = 0 dB`.
- [ ] `CAMPAIGN_HEADROOM_AUDIT.csv`: 30 linhas em `PASS`.
- [x] Resposta unity plana e sem clipping.

## Referências unity

- [x] `unity_45dBSPL_-59p85dBV`
- [x] `unity_65dBSPL_-39p85dBV`
- [x] `unity_85dBSPL_-19p85dBV`
- [x] Os três `.mdat` e `.txt` foram salvos nos caminhos do manifesto.

## Perfis

Para cada linha, confirme `PASS` na aplicação, as três aquisições, `PASS` na
restauração e ausência de clipping.

| Perfil | Apply | 45 dB | 65 dB | 85 dB | Restore | Sem clip |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| N1 | [X] | [X] | [X] | [X] | [X] | [X] |
| N2 | [X] | [X] | [X] | [X] | [X] | [X] |
| N3 | [X] | [X] | [X] | [X] | [X] | [X] |
| N4 | [X] | [X] | [X] | [X] | [X] | [X] |
| N5 | [X] | [X] | [X] | [X] | [X] | [X] |
| N6 | [X] | [X] | [X] | [X] | [X] | [X] |
| N7 | [X] | [X] | [X] | [X] | [X] | [X] |
| S1 | [X] | [X] | [X] | [X] | [X] | [X] |
| S2 | [X] | [X] | [X] | [X] | [X] | [X] |
| S3 | [X] | [X] | [X] | [X] | [X] | [X] |

## Fechamento

- [x] Os 33 `.txt` e os 33 `.mdat` existem nos caminhos do manifesto.
- [ ] Todos os campos de execução do manifesto foram preenchidos.
- [ ] `campaign_restore_output_headroom.sss` retornou `PASS`.
- [ ] Projeto, REW e dados brutos foram fechados sem sobrescrever arquivos.
- [x] O analisador terminou sem arquivos ausentes ou avisos de integridade.

Qualquer `ABORT`, `ERROR`, clipping, mudança de ganho/calibração ou resposta
unity que não retorne em ±0,10 dB é **NO-GO** para continuar sem registrar e
corrigir a condição.

# Mapa de resultados publicáveis

## Resultado A — Prescrições WDRC embarcadas no ADAU1787

**Maturidade:** núcleo publicável já disponível, sujeito ao congelamento final dos artefatos.

Contribuição defensável:

- tradução de dez audiogramas padronizados de Bisgaard para prescrições CAMFIT/CEC1;
- implementação multibanda no SigmaDSP com banco LR4, compensação de fase, WDRC e limiter/SoftClip;
- comparação sistemática com a referência CEC1/openMHA em 45, 65 e 85 dB SPL equivalentes;
- validação elétrica medida, modelo SigmaStudio e controles de repetibilidade e de protocolo;
- discussão explícita das diferenças entre uma cadeia de referência em software e uma implementação embarcada limitada por ciclos, memória, quantização e blocos disponíveis.

Evidência já disponível:

- 10 perfis × 3 níveis;
- campanhas com e sem SoftClip, totalizando 66 exports REW auditados;
- erro absoluto mediano global de 0,067 dB entre medida sem SoftClip e modelo SigmaStudio;
- repetibilidade N7 com erro máximo de 0,28 dB e deriva de unity de até 0,06 dB;
- controles like-for-like mostrando alteração de apenas 0,017–0,035 dB na referência openMHA devido ao sweep;
- uso atual reportado de 618/1024 instruções e até 940/1024 ciclos, a confirmar no export congelado;
- benefício do SoftClip nas regiões de nível médio e alto, com pouca vantagem no nível baixo limitado pelo piso de ruído.

Mensagem correta:

> A implementação no ADAU1787 reproduz de forma consistente o modelo implementado no SigmaStudio e aproxima o comportamento da cadeia CEC1/openMHA dentro das limitações da arquitetura embarcada.

Mensagem que ainda não pode ser usada:

> O Tiresias completo foi validado para implementar as prescrições.

As medidas foram feitas no ADAU1787 EVAL. Para atribuir o resultado à plataforma Tiresias, é necessário repetir uma seleção representativa na placa integrada.

Experimentos mínimos restantes para submissão:

- congelar o conjunto final de scripts, LUTs, projeto/export SigmaStudio e dados;
- definir formalmente as métricas agregadas e a regra para escolha do melhor e pior caso;
- incluir intervalos/repetições onde a incerteza de medição for relevante;
- repetir ao menos um subconjunto representativo no Tiresias ou posicionar o artigo claramente como validação do engine DSP candidato;
- fechar a explicação do perfil S2 e das diferenças residuais para a referência.

## Resultado B — Plataforma Tiresias integrada

**Maturidade:** ainda não pronto como artigo de caracterização completa.

O artigo de plataforma poderá combinar:

- arquitetura aberta nRF5340 + ADAU1787;
- firmware modular em Zephyr;
- fluxo de configuração do DSP;
- resultados WDRC transferidos para a placa;
- latência, consumo, ruído, THD+N, faixa dinâmica e conectividade;
- IMU BMI270 complementada por magnetômetro BMM150;
- dados eletroacústicos e de uso contínuo.

Lacunas atuais:

- os resultados WDRC foram obtidos no EVAL;
- soak ainda não está encerrado;
- latência, THD+N, crosstalk e consumo integrado não foram consolidados;
- VPU continua sem evidência final;
- RF possui decisão de arquitetura, mas não caracterização quantitativa de matching, eficiência ou alcance;
- o BMM150 ainda não foi integrado nem calibrado na placa;
- a revisão atual possui riscos de alimentação/debug que devem ser tratados antes de uma narrativa de robustez.

## Resultado C — Sequenciamento, debug e prevenção de back-powering

**Maturidade:** forte como seção de design lessons ou nota técnica; insuficiente para afirmar uma causa raiz única.

Evidência disponível:

- quatro de cinco placas falharam;
- em uma placa, o curto permaneceu após remover o nPM1100 e desapareceu ao isolar a alimentação do ADAU1787;
- o curto foi localizado no domínio IOVDD do ADAU1787;
- VBUS inicializa AVDD aproximadamente 500 µs antes de IOVDD;
- em VBAT, IOVDD e AVDD sobem próximos, com IOVDD chegando ao regime ligeiramente antes;
- com o nRF5340 DK/SB19 e alvo sem alimentação intencional, houve tensão residual e atividade digital de aproximadamente 0,64–0,66 V;
- o datasheet impõe restrições de sequência e de tensão dos pinos digitais.

Conclusão defensável:

> A revisão atual permite condições de alimentação e debug incompatíveis com uma política robusta de domínio desligado, justificando VTref somente como referência, alimentação de bancada separada, isolamento com Ioff, estados Hi-Z e monitoramento explícito das rails.

Conclusão não defensável:

> O SB19 ou uma violação específica de sequência causou as quatro falhas.

Para uma publicação causal seriam necessários ensaios controlados, corrente de injeção medida, amostras suficientes e, idealmente, análise de falha dos componentes. A inclusão de buffers com `Ioff` e isolamento de I2C na próxima revisão deve ser apresentada como mitigação de risco baseada em evidência, não como prova retrospectiva da causa.

## Resultado D — Alimentação e piso de ruído

**Maturidade:** resultado de engenharia útil; ainda fraco como contribuição isolada.

Resultado atual:

- nove aquisições comparando reguladores do EVAL, VDD do Tiresias e AVDD derivado de VSYS;
- VDD do Tiresias apresentou desempenho próximo ao regulador do EVAL;
- AVDD derivado de VSYS apresentou piso aproximadamente 2 dB superior na métrica agregada utilizada;
- a evidência não justifica adicionar regulador dedicado a IOVDD apenas por ruído.

Antes de publicar:

- repetir aquisições;
- registrar largura de banda, ponderação, resolução e incerteza;
- medir ripple e espectro diretamente nas rails;
- repetir na revisão integrada e sob estados de carga definidos.

## Resultado E — VPU, RF, IMU e interfaces

**Maturidade:** decisões de engenharia disponíveis; desempenho experimental ainda aberto.

Decisões que podem ser descritas como evolução da plataforma:

- manter o matching/filtro obrigatório da saída ANT do nRF5340;
- remover a rede T não caracterizada depois do conector e manter o MM8130 para acesso eventual à porta RF;
- manter o BMI270 e adicionar BMM150 externo em vez de migrar para o BMX160;
- redimensionar os LEDs usando os sinks de 5 mA CHG/ERR do nPM1100 como parte do orçamento;
- separar alimentação de debug, VTref e proteção de partial power-down.

Limites da narrativa:

- os testes RF com probe improvisada foram inconclusivos e não demonstram S11, matching, eficiência ou alcance;
- remover a rede T é uma decisão de simplificação, não evidência de que a antena esteja casada;
- BMI270+BMM150 é uma decisão de arquitetura e lifecycle, ainda sem resultado de heading/drift na placa;
- o balanço dos LEDs precisa de tabela elétrica e verificação visual;
- VPU continua dependente de protocolo e dados próprios.

Esses tópicos podem aparecer em `design decisions`, `limitations` ou `future work`, mas não como resultados de desempenho até existirem protocolos, dados brutos, análise e critérios de aceitação.

## Artigo de separação de fontes

O trabalho de separação de fontes com aprendizagem de máquina deve permanecer como linha editorial separada. Ele pode citar Tiresias como plataforma-alvo futura, mas não deve ser misturado ao artigo de caracterização elétrica sem uma demonstração embarcada e uma pergunta de pesquisa comum.

## Ordem recomendada de produção científica

1. fechar e escrever o artigo de implementação WDRC no ADAU1787;
2. transferir um subconjunto de validação para o Tiresias revisado;
3. produzir o artigo de plataforma com métricas integradas elétricas e eletroacústicas;
4. incorporar VPU, RF e IMU como resultados somente após validar cada frente, mantendo as decisões de arquitetura separadas das evidências de desempenho.

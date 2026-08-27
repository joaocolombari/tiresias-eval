# Milestones após a campanha de agosto de 2026

## M0 — Encerrar a campanha e congelar a evidência

**Objetivo:** transformar o estado atual em um baseline auditável antes de alterar hardware ou firmware.

Critérios de saída:

- concluir o soak test e registrar duração real, número de resets e ciclos de alimentação executados;
- anexar logs e metadados do soak, incluindo placa, alimentação, versões de HW/FW, commits e operador;
- classificar qualquer reset inesperado, underrun, perda de lock ou falha de comunicação;
- reconciliar os dois commits locais com os commits remotos sem perder medidas, exports ou alterações feitas no Windows;
- executar novamente as auditorias da campanha de prescrições após a reconciliação;
- registrar hashes da configuração SigmaStudio, do export, dos scripts, dos dados processados e do firmware;
- registrar a revisão exata do projeto Altium usada na campanha;
- arquivar os ensaios RF inconclusivos, identificando a probe improvisada e proibindo seu uso como evidência de matching;
- atualizar o Linear: concluir TIR-14 sob TIR-11, atualizar TIR-26 e TIR-16 e registrar as decisões fechadas de RF, IMU e LEDs.

**Gate:** nenhum ECO de produção deve partir de um baseline ainda divergente.

## M1 — Revisão formal do ECO

**Objetivo:** aprovar escopo, prioridade e critérios de verificação da próxima revisão.

Entregáveis:

- revisão por João, Felipe e Matheus dos itens P0, P1 e P2 de `ECO.md`;
- diagrama de estados de alimentação e debug;
- tabela de estados seguros dos pinos do nRF5340 durante power-up, reset, debug e power-down;
- arquitetura da interface SWD: VTref somente como referência do alvo, alimentação externa separada e proteção contra back-powering;
- matriz de direção dos sinais ADAU-nRF e escolha de isolamento com `Ioff` para I2S/GPIO e solução open-drain para I2C;
- sequência de inicialização do ADAU1787 revisada e validada contra o datasheet;
- esquema aprovado do BMI270 com BMM150 externo; BMX160 explicitamente rejeitado;
- caminho RF aprovado: matching/filtro do nRF preservado, rede T pós-J1 removida, J1 mantido e trecho até A1 controlado em 50 ohm;
- tabela de corrente dos LEDs incluindo CHG/ERR de 5 mA, Vf, resistores, brilho e pior consumo simultâneo;
- plano de verificação associado a cada alteração do ECO.

**Gate:** cada item aprovado deve ter causa ou risco explícito, alteração proposta e evidência de aceitação.

## M2 — Implementar a revisão no Altium e no firmware

**Objetivo:** produzir uma revisão fabricável que incorpore os controles de risco prioritários.

Hardware:

- implementar os ECOs P0 aprovados;
- separar alimentação de debug e VTref e implementar proteção de partial power-down nas interfaces aprovadas;
- adicionar pontos de teste e meios de isolamento dos domínios críticos;
- corrigir riscos de montagem e acessibilidade mecânica;
- adicionar BMM150 no I2C primário, alimentação/desacoplamento e DRDY/INT somente se necessário;
- simplificar o caminho RF depois de J1 sem alterar o filtro obrigatório do nRF;
- redimensionar os LEDs e atualizar o orçamento de corrente;
- executar ERC, DRC, revisão de stack-up/impedância, revisão de BOM e revisão cruzada do esquemático/layout.

Firmware:

- deixar pinos digitais em estado seguro até a validade das alimentações;
- controlar o enable do isolamento sem criar estados ativos durante domínio desligado;
- implementar inicialização em estágios e polling de estado do ADAU1787;
- corrigir atrasos gerados pelo SigmaStudio e tratamento de erros de I2C;
- integrar o driver Zephyr do BMM150 e registrar calibração separadamente da configuração do BMI270;
- adicionar logging estruturado para bring-up e soak.

**Gate:** pacote de fabricação e firmware de bring-up identificados por tag/hash e aprovados em revisão.

## M3 — Preparar fabricação e bring-up da próxima revisão

**Objetivo:** evitar que o primeiro power-up dependa de decisões improvisadas em bancada.

Entregáveis:

- checklist de inspeção sem alimentação;
- limites de corrente por estágio, incluindo pior caso dos LEDs;
- ordem de energização por fonte externa, bateria e USB;
- adaptador/procedimento SWD que não permita alimentação acidental pelo DK;
- pontos e canais de osciloscópio definidos para AVDD, HPVDD, IOVDD, DVDD, PD e sinais digitais;
- testes com o nRF isolado, ADAU isolado e sistema integrado;
- teste alvo desligado + debugger ligado para comprovar ausência de VTref invertido, back-powering e atividade digital;
- adaptador Murata correto identificado para testar a comutação de J1, sem usar probe improvisada;
- plano de recuperação e critérios de interrupção para corrente anormal, aquecimento ou sequência inválida.

## M4 — Bring-up da revisão seguinte

**Objetivo:** demonstrar funcionamento elétrico seguro antes de habilitar todo o sistema.

Sequência sugerida:

1. inspeção, resistências e isolamento entre rails;
2. energização limitada dos reguladores sem o caminho de debug conectado;
3. captura de power-up e power-down em VBAT, VBUS e transições relevantes;
4. teste com debugger energizado e alvo desligado, seguido de SWD a 1,8 V com alvo ligado;
5. validação do nRF5340 sem interfaces ativas para o ADAU1787;
6. validação do ADAU1787 com estados seguros dos pinos;
7. I2C e leitura de status, incluindo identificação do BMI270 e BMM150;
8. clocks e SPORT, começando por sinais isolados;
9. áudio transparente;
10. prescrição WDRC;
11. BLE, flash, LEDs e carga concorrente, com corrente dos LEDs conferida;
12. continuidade RF, comutação de J1 e teste funcional BLE/RSSI;
13. soak ampliado.

**Gate:** zero violação observada de sequência ou de limites dos pinos, nenhuma rail energizada pelo debugger com o alvo desligado e ausência de degradação após ciclos repetidos.

## M5 — Caracterização elétrica integrada

**Objetivo:** transferir para o Tiresias as conclusões obtidas no ADAU1787 EVAL.

Mínimo necessário:

- recalibrar a cadeia de entrada/saída da placa;
- repetir subconjunto representativo das prescrições, incluindo melhor caso, pior caso e S2;
- medir latência, resposta em frequência, ruído, THD+N, faixa dinâmica e crosstalk;
- repetir medições de alimentação com amostras e repetições suficientes para incerteza;
- medir consumo nos estados idle, transparência, WDRC, BLE e carga concorrente;
- medir heading/drift do conjunto BMI270+BMM150 e documentar calibração hard/soft iron;
- verificar conectividade BLE/RSSI do caminho RF fixo sem apresentar o resultado como matching de antena;
- confirmar uso de memória e ciclos com o firmware realmente embarcado.

**Gate:** equivalência da implementação no EVAL e na placa demonstrada dentro de tolerâncias previamente definidas.

## M6 — Caracterização eletroacústica

**Objetivo:** avaliar a plataforma com microfones, receptor/carga e campo acústico real.

Inclui:

- validação do Voice Pick-Up da Knowles;
- calibração do microfone e da saída acústica;
- curvas de inserção e prescrição;
- ruído próprio, saturação, distorção e estabilidade;
- latência ponta a ponta;
- comparação com openMHA em cenas controladas;
- documentação das funções de transferência de calibração separadamente da prescrição.

## Backlog paralelo, sem bloquear M0–M4

- caracterização quantitativa RF por VNA somente quando houver fixture e probe adequados;
- calibração e estudo de interferência magnética do BMM150;
- leitura de bateria por SAADC;
- expansão de controles capacitivos;
- revisão do conector de 1,27 mm;
- novos casos de uso de VPU e sensores.

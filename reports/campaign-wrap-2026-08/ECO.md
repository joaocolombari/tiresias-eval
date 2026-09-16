# Engineering Change Order - candidatos para a próxima revisão

Este é um backlog de ECOs, não uma autorização para alterar o Altium ou o
firmware. Cada item deve receber designador, folhas/redes afetadas, responsável
e aprovação antes da implementação.

## P0 - segurança e sobrevivência da placa

| ID | Mudança proposta | Evidência e motivo | Verificação de aceite |
|---|---|---|---|
| ECO-HW-001 | Separar completamente a alimentação de debug da alimentação do alvo. No conector SWD, `VTref` deve ser apenas a tensão fornecida pelo Tiresias para o debugger detectar o nível lógico; nenhuma saída de alimentação do debugger deve alcançar VDD, VBAT ou VSYS. Se for necessário alimentar a placa externamente durante o bring-up, usar conector separado e caminho deliberado, DNP por padrão, com limitação de corrente e bloqueio de corrente reversa. Para tolerar hot-plug e debugger mal configurado, avaliar isolamento com `Ioff` nos sinais SWDIO, SWCLK e nRESET, habilitado somente quando o alvo estiver energizado. | DK com SB19 fechado energizou parcialmente o alvo e produziu atividade digital sem fonte intencional. Um debugger correto usa VTref como entrada de referência, mas a placa deve tornar fisicamente difícil confundir referência com alimentação. | Alvo desligado e debugger ligado: VDD, IOVDD, AVDD e DVDD abaixo do limite acordado e nenhuma atividade digital. Alvo ligado: VTref correto e SWD funcional a 1,8 V. Validar hot-plug, conexão invertida e a entrada separada de alimentação com limite de corrente. |
| ECO-HW-002 | Garantir por hardware que AVDD/HPVDD esteja válida antes ou simultaneamente a IOVDD e definir também o desligamento. Avaliar enable encadeado, PGOOD ou load switch em vez de depender apenas do tempo nominal dos reguladores. | Em VBAT, IOVDD chegou ao regime ligeiramente antes de AVDD; quatro codecs falharam e um curto foi localizado em IOVDD. O mecanismo causal permanece aberto, mas o requisito de sequência deve ser robusto. | Capturar VBAT, VBUS e brownout em múltiplas unidades e temperaturas; margem documentada; PD mantido baixo até rails válidos. |
| ECO-HW-003 | Impedir injeção pelos pinos ADAU-nRF quando qualquer domínio estiver desligado. Tratar separadamente sinais push-pull e bidirecionais: usar buffer/transceiver com `Ioff` e `OE` desabilitado por padrão nos sinais I2S e GPIO; para I2C, usar switch/buffer específico para barramento open-drain com isolamento quando um lado estiver sem alimentação. Habilitar a interface apenas depois de IOVDD e VDD válidas. Manter resistores série para integridade de sinal, mas não tratá-los como isolamento de alimentação. | Foram medidos 0,64-0,66 V em sinais digitais com alimentação parcial. O limite dos pinos do ADAU depende de IOVDD; resistores de 33 ohm não impedem back-powering pelos diodos de proteção. | Alvo/codec desligado, power-up, power-down e brownout: todos os pinos permanecem em alta impedância quando o respectivo domínio está ausente; tensão e corrente de injeção dentro da especificação. Depois do enable, I2S e I2C funcionais na frequência de projeto. |
| ECO-HW-004 | Criar pontos de tensão e caminhos de medição de corrente **em série, por ramo**, sem cortes de trilha: distinguir VDD do nRF de IOVDD do ADAU, entradas VBAT/VBUS/VSYS, e saídas/cargas AVDD/HPVDD e DVDD externo quando usado. Para REG_EN, `!PD` e CEs, prever pontos de tensão; a corrente do DVDD interno não é acessível diretamente só com um test point. Preferir link removível ou shunt com pads Kelvin; reservar load switch apenas onde for necessário para isolamento funcional ou sequência (ECO-HW-002). | O soak da placa funcional mostrou aproximadamente 30→10 mA em VBUS ao afirmar `!PD` na mesma imagem, com I2C suspenso, mas não localizou o ramo. Os testes em placa danificada/alterada não são comparáveis. Faltou observabilidade e já foram necessários cortes/remoção de componentes. | Esquemático e layout identificam fonte/carga de cada ponto, conexão padrão, posição do instrumento e procedimento de restauração; corrente de cada ramo mensurável sem dessoldar IC ou cortar trilha. Validar burden/drop, fuga, back-powering e sequência com links fechados e em configuração de ensaio. Não permitir IOVDD sem AVDD/HPVDD. |
| ECO-HW-005 | Revisar arbitragem entre VBAT, VBUS e qualquer fonte externa/debug. Evitar duas fontes simultâneas e tornar estados proibidos fisicamente difíceis. | Histórico de 4 V em VBAT, hot-plug provável e debug com SB19 fechado. | Matriz de conexão mostrando ausência de corrente reversa e de alimentação cruzada em todas as combinações permitidas/proibidas. |
| ECO-HW-006 | Revisar DFM/footprints e montagem do caminho SPORT, especialmente R21: geometria e balanço térmico dos pads, máscara, stencil, orientação, inspeção AOI e teste elétrico de continuidade. Incluir inspeção do ADAU e dos microfones. | O SPORT0 falhou por tombstone em R21; houve microfone desprendido e um ADAU trincado. | Cupom ou lote piloto; continuidade de todos os dutos em 100% das placas; relatório AOI e inspeção microscópica. |
| ECO-HW-015 | Garantir estado definido nos enables dos reguladores U2 (`XCL232D091`, DVDD externo) e U3 (`XCL210C181`, AVDD). Adicionar pull-down individual de 100 kOhm entre cada CE e GND, mantendo SB13/SB14 como links para VSYS ou substituindo-os por seleção inequívoca ON/OFF. Coordenar o enable de AVDD com ECO-HW-002. O resistor de 10 kOhm usado no diagnóstico é adequado para bancada, mas não deve ser copiado para produção por consumir cerca de 0,5 mA por regulador quando CE estiver ligado a VSYS = 5 V. | Os dois datasheets proíbem deixar CE aberto e informam que não há pull-up ou pull-down interno; no XCL232, tensão intermediária em CE também pode elevar o consumo. Abrir SB13/SB14 deixou os CEs flutuantes: a corrente em VBUS não mudou e AVDD permaneceu em 1,79 V. Com ambos os CEs forçados a GND por resistores de 10 kOhm, a corrente caiu de aproximadamente 49 mA para 6 mA. Assim, abrir o link não constitui um comando OFF válido e o teste localizou cerca de 43 mA nos ramos que ainda permaneciam ativos, sem ainda separar a contribuição individual de AVDD e DVDD. | Com o link aberto, medir CE menor ou igual a 0,3 V, saída descarregada para menos de 50 mV e ausência de comutação. Com o link fechado, confirmar tensão nominal e partida estável. Medir individualmente os quatro estados U2/U3 (ON/ON, OFF/ON, ON/OFF, OFF/OFF), em VBAT e VBUS, registrando corrente de entrada, VSYS, CE, DVDD e AVDD. Repetir power-up/down e verificar a sequência do ADAU. |

## P0 - correções de firmware associadas à segurança

| ID | Mudança proposta | Estado observado | Verificação de aceite |
|---|---|---|---|
| ECO-FW-001 | Inicializar pinos ligados ao ADAU em alta impedância/sleep e só aplicar pinctrl ativo depois que os rails e PD estiverem válidos; voltar a Hi-Z antes do desligamento. | O firmware configura o I2S antes do codec e configura MP3-MP6 como saídas durante a inicialização. | Captura de todos os pinos durante boot, reset, power cycle e falha de alimentação. |
| ECO-FW-002 | Implementar sequência explícita do ADAU: PD baixo, rails válidos, liberação de PD, estágios de `CHIP_PWR`, lock da PLL e `POWER_UP_COMPLETE` antes do download de memórias/enable final, conforme decisão fechada com a ADI. | O export atual começa com `CHIP_PWR = 0x17`; `POWER_UP_COMPLETE` é apenas logado após o download. | Máquina de estados com timeout e códigos de falha; teste de cold boot, warm reset e brownout. |
| ECO-FW-003 | Corrigir `SIGMA_WRITE_DELAY` para interpretar todo o valor exportado. O array `{0x00,0x23}` deve produzir 35 ms se esse for o formato confirmado. | A macro atual usa somente `*(pData)` e transforma a espera em 0 ms. | Teste unitário do parser e captura I2C mostrando o intervalo correto. |
| ECO-FW-004 | Verificar e propagar retorno de `i2c_configure`, adicionar timeouts aos waits de clock/status e impedir mensagem de sucesso após falha parcial. | `i2c_configure()` não é checado; existem waits/status sem gate completo. | Fault injection de I2C, clock e codec ausente; boot termina em estado seguro e log inequívoco. |
| ECO-FW-005 | Produzir logging de soak legível por máquina: boot ID, reset reason, contadores I2S/BLE, locks, primeiro/último erro e timestamp monotônico. | Há logs de underrun/overrun, mas ainda não existe artefato formal do soak. | Parser gera tabela de eventos e resumo pass/fail sem edição manual. |

## P1 - correções funcionais e de testabilidade

| ID | Mudança proposta | Decisão atual | Gate |
|---|---|---|---|
| ECO-HW-007 | Rerotear o divisor de bateria para entrada SAADC adequada, com RC, proteção e impedância compatível; avaliar chaveamento do divisor para reduzir consumo. | O sinal está em GPIO digital e não fornece telemetria válida. | Calibração contra DMM/fonte em toda a faixa da bateria e erro máximo definido. |
| ECO-HW-008 | Reposicionar o conector de 1,27 mm e criar keepout mecânico para cabo, trava e ferramenta. | Há conflito físico com conector adjacente. | Revisão 3D e teste de inserção/remoção no protótipo mecânico. |
| ECO-HW-009 | Preservar IOVDD no VDD compartilhado; não adicionar regulador dedicado somente por ruído. Melhorar desacoplamento/retorno apenas se layout review indicar. | VDD foi equivalente ou marginalmente melhor que a EVAL na rodada disponível. | Repetir ruído/ripple em Rev B; reabrir arquitetura apenas diante de benefício repetível. |
| ECO-HW-010 | Remover a rede T reconfigurável entre o conector comutado J1 e a antena A1 e substituí-la por uma interconexão fixa de 50 ohm. Manter a rede obrigatória de matching/filtro entre o pino ANT do nRF5340 e J1. Manter o MM8130-2600: sem probe ele conecta a antena interna; com o adaptador Murata correto, desconecta a antena interna e disponibiliza a porta de RF para medição ou antena externa eventual. | Os testes de matching foram inconclusivos, provavelmente por contato instável da probe improvisada. Sem equipamento/adaptador apropriado, uma rede ajustável sem valores validados adiciona descontinuidades e risco de montagem sem produzir evidência útil. | DRC de impedância e keepout conforme Nordic/Murata; continuidade até A1 sem probe; com adaptador correto, comutação e isolamento da antena interna; teste funcional BLE/RSSI. O matching da antena só será reaberto quando houver VNA, fixture e probe adequados. |
| ECO-HW-012 | Não substituir o BMI270 pelo BMX160. Manter o BMI270 e adicionar magnetômetro BMM150 externo, preferencialmente no I2C primário compartilhado para uso direto pelo Zephyr; reservar alimentação, desacoplamento e, se necessário, DRDY/INT. A interface auxiliar do BMI270 pode ser considerada numa segunda etapa. | BMI270 e BMX160 têm LGA de 14 pads e dimensões de 2,5 x 3,0 mm, mas não são drop-in: no BMX160 os pads 2 e 3 são GND, enquanto no BMI270 são ASDx/ASCx e estão sem conexão na placa atual. Além da mudança de footprint/conexão e firmware, o BMX160 não aparece no portfólio atual da Bosch; a recomendação do fabricante é BMI270 + BMM150. O BMM150 tem driver I2C no Zephyr. | Atualizar esquema/BOM/driver; validar heading estático, drift em trajetória repetível, calibração hard/soft iron e interferência magnética da placa. Comparar consumo e erro com BMI270 sozinho. |
| ECO-HW-014 | Redimensionar e balancear todos os LEDs tomando LD3/LD4 como referência de corrente. CHG e ERR do nPM1100 são drivers low-side que drenam 5 mA quando ativos e ficam em alta impedância quando inativos; portanto os LEDs do PMIC não devem ser calculados como GPIOs comuns. Selecionar cores e resistores pela tensão direta na pior condição de VSYS, pela margem de compliance do PMIC e pela luminosidade percebida. Ajustar os LEDs controlados pelo nRF separadamente para brilho comparável e corrente segura nos GPIOs. | A tarefa de Matheus confirmou o uso dos indicadores CHG/ERR; a troca de cor sem recalcular Vf pode deixar azul/verde fracos em bateria baixa. Corrente igual não implica brilho visual igual entre cores. O orçamento deve considerar até 5 mA por indicador PMIC ativo, além dos LEDs do nRF. | Tabela por LED com rail, driver, cor, Vf min/típ/máx, resistor, corrente min/típ/máx e pior consumo simultâneo. Medir corrente de ramo e verificar visibilidade em VSYS mínimo/nominal/máximo e em duas iluminações ambientes. |

## P2 - melhorias condicionadas a experimento

| ID | Mudança proposta | Condição |
|---|---|---|
| ECO-HW-011 | Manter ou reposicionar o VPU e revisar sua montagem mecânica. | Somente após TIR-25 medir acoplamento estrutural, ruído aéreo e repetibilidade. |
| ECO-HW-013 | Adicionar segundo controle de usuário e/ou pads para sensor capacitivo. | Improvement; não bloqueia segurança nem publicação atual. |

## Fechamento do soak de consumo e escopo de ECO-HW-004 — 16/09/2026

A campanha exploratória de consumo fica encerrada com **anomalia em aberto**,
sem continuar a desmontagem da única placa funcional. Na mesma imagem
`adau-awake-idle`, I2C suspenso em ambos os estados e sem debugger/RTT, o
botão que afirma `!PD` reduziu a corrente total em VBUS de aproximadamente
30 mA para 10 mA. Isto discrimina o estado aplicado, mas **não** identifica a
corrente do ADAU nem a causa da diferença. Os 0 V relatados sobre os
resistores série de 33 ohm são apenas uma observação DC pontual. Os cerca de
2,5 mA em VDD e 4 mA em AVDD de uma placa sem PMIC, com ADAU danificado e
IOVDD cortado, não formam um baseline comparável. Não houve dez ciclos
VBUS/VBAT, medição independente de rails ou confirmação nas duas placas VRI.
Esses resultados permanecem pendentes de verificação após o retrabalho,
durante o aceite do kit redundante para Hamburgo.

Na revisão, separar a **medição de tensão** da **medição de corrente**:

| Domínio/caminho | Instrumentação prevista | Decisão de layout |
|---|---|---|
| VBAT, VBUS e VSYS | Pontos de tensão e acesso para corrente de entrada/saída do PMIC, respeitando fluxo bidirecional de VBAT | Identificar lado fonte e lado carga; não unir fontes durante a medição |
| VDD compartilhado | Um acesso antes da divisão e ramos medíveis separadamente para nRF e ADAU IOVDD | Manter a alimentação nominal; usar links/shunts em série por ramo |
| AVDD/HPVDD | Pontos na saída de U3 e junto às cargas ADAU; acesso em série para medir o ramo analógico | Se AVDD e HPVDD forem compartilhados, discriminar apenas o que o roteamento efetivamente separar; não prometer corrente por pino sem separação |
| DVDD | Pontos de tensão no domínio e caminho de medição da fonte **externa** quando habilitada | Com REG_EN ativo e LDO interno, não atribuir corrente DVDD a um TP; inferir por comparação controlada, nunca com sequências proibidas |
| REG_EN, `!PD` e CEs | Pontos de tensão/estado lógico | Não tratar esses sinais de controle como rails de carga |

Especificar corrente máxima, resistência de shunt e *burden voltage* antes de
selecionar footprints. Os links devem manter a configuração funcional por
padrão e oferecer um procedimento inequívoco para abrir, inserir instrumento
e restaurar; considerar pads Kelvin quando for preciso resolver correntes
pequenas. Não instalar um load switch em cada rail por padrão: resistência
ligada, corrente quiescente, fuga, área, ruído e estado durante brownout
podem piorar o circuito. Usá-lo somente para um isolamento/encadeamento
necessário, com o requisito de AVDD/HPVDD antes ou junto de IOVDD preservado.
Com links abertos, garantir que não haja alimentação pelos pinos digitais ou
pelo debugger. Esta definição é para **projeto e verificação da próxima PCB**,
não instrução para modificar as placas atuais.

Como referência de instrumentação — não como cópia direta do circuito — o
nRF5340 DK usa conectores e solder bridges para medir VDD/VDDH separadamente;
o nPM1100 EK oferece acessos para VBUS, VBAT e VOUTB. O nRF5340 Audio DK também
declara monitores dedicados de tensão e corrente.

- <https://docs.nordicsemi.com/r/bundle/ug_nrf5340_dk/page/ug/dk/hw_measure_current.html>
- <https://docs.nordicsemi.com/r/bundle/ug_npm1100_ek/page/ug/npm1100_ek/measuring_current.html>
- <https://docs.nordicsemi.com/r/bundle/ug_nrf5340_audio/page/ug/nrf5340_audio/intro.html>

## Decisões que não devem ser reabertas sem nova evidência

- Não atribuir as falhas ao nPM1100: ele foi removido e o curto permaneceu no
  domínio do ADAU1787 em uma placa.
- Não afirmar que sequenciamento ou SB19 causou os quatro danos: ambos são
  riscos plausíveis, ainda sem nexo causal demonstrado.
- Não retrabalhar a única placa funcional para confirmar R21: a causa do
  SPORT0 já foi localizada visual e eletricamente.
- Não adicionar regulador dedicado de IOVDD apenas por expectativa de menor
  ruído.
- Não trocar o BMI270 pelo BMX160 em uma nova revisão; a solução aprovada é
  BMI270 mais magnetômetro externo com suporte de firmware mantido.
- Não remover a rede de matching/filtro exigida na saída ANT do nRF5340. A
  simplificação aprovada é somente depois do conector J1.
- Não considerar SB13 ou SB14 aberto como regulador desligado. Sem pull-down,
  os pinos CE dos XCL232/XCL210 ficam flutuantes e o estado é indefinido.

## Fontes técnicas para as decisões desta revisão

- Nordic Semiconductor, nPM1100, seção `CHARGER`: CHG e ERR drenam 5 mA quando
  ativos e ficam em alta impedância quando desabilitados.
  <https://docs.nordicsemi.com/r/bundle/ps_npm1100/page/chapters/charger.html>
- Bosch Sensortec, BMI270: LGA de 14 pinos, 2,5 x 3,0 x 0,8 mm e interface
  auxiliar disponível.
  <https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi270>
- Bosch Sensortec, recomendação para substituir BMX160: BMI160 ou BMI270 mais
  BMM150 externo.
  <https://community.bosch-sensortec.com/mems-sensors-forum-jrmujtaw/post/bmx160-replacement-frff9aC6iG1OdJs>
- Zephyr, binding e driver I2C do BMM150.
  <https://docs.zephyrproject.org/latest/build/dts/api/bindings/sensor/bosch%2Cbmm150-i2c.html>
- Murata, MM8130-2600: conector RF comutado de 50 ohm, até 6 GHz, para uso com
  probe apropriada.
  <https://www.murata.com/en-us/products/connector/switchconnector/overview/lineup/swf>
- Texas Instruments, seção `Partial Power Down (Ioff)` do SN74AXC4T245:
  entradas e saídas ficam em alta impedância com o dispositivo desligado.
  <https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf>
- Torex Semiconductor, XCL210, seções `CE Pin Function` e `Note on Use`: CE
  aberto é proibido e o pino não possui pull-up ou pull-down interno.
  <https://product.torexsemi.com/system/files/series/xcl210.pdf>
- Torex Semiconductor, XCL232, seções `Function` e `Note on Use`: CE aberto
  é estado indefinido; tensão intermediária no pino pode aumentar a corrente.
  <https://product.torexsemi.com/system/files/series/xcl232.pdf>

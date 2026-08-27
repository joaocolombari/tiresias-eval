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
| ECO-HW-004 | Adicionar isolamento e pontos de medição explícitos para VDD, IOVDD, AVDD, HPVDD, DVDD, REG_EN e PD. Usar links removíveis/0 ohm onde permitam medir corrente e separar fonte de carga. | O diagnóstico exigiu remoção de PMIC e corte/isolamento manual; faltou observabilidade dos domínios. | Cada rail isolável sem cortar trilha; pontos acessíveis ao osciloscópio; procedimento de bring-up documentado. |
| ECO-HW-005 | Revisar arbitragem entre VBAT, VBUS e qualquer fonte externa/debug. Evitar duas fontes simultâneas e tornar estados proibidos fisicamente difíceis. | Histórico de 4 V em VBAT, hot-plug provável e debug com SB19 fechado. | Matriz de conexão mostrando ausência de corrente reversa e de alimentação cruzada em todas as combinações permitidas/proibidas. |
| ECO-HW-006 | Revisar DFM/footprints e montagem do caminho SPORT, especialmente R21: geometria e balanço térmico dos pads, máscara, stencil, orientação, inspeção AOI e teste elétrico de continuidade. Incluir inspeção do ADAU e dos microfones. | O SPORT0 falhou por tombstone em R21; houve microfone desprendido e um ADAU trincado. | Cupom ou lote piloto; continuidade de todos os dutos em 100% das placas; relatório AOI e inspeção microscópica. |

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

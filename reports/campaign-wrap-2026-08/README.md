# Fechamento técnico da campanha Tiresias - agosto de 2026

Snapshot preparado em 2026-08-27 a partir do repositório de avaliação e do
projeto `Tiresias - Campanha de debug e caracterização (ago/2026)` no Linear.
O soak test da TIR-26 ainda está em execução; portanto, este documento não o
classifica como aprovado ou reprovado.

## Resumo executivo

A campanha produziu um resultado científico forte e um conjunto útil de
decisões de engenharia, mas ainda não constitui uma caracterização completa do
Tiresias como sistema. O núcleo mais maduro é a implementação elétrica de WDRC
no ADAU1787 EVAL, comparada ao openMHA/CEC1 para dez audiogramas de Bisgaard.
O núcleo de debug localizou falhas, identificou um defeito de montagem que
explicava o SPORT0 e demonstrou uma condição real de alimentação parcial pela
interface de debug. O mecanismo que destruiu quatro ADAU1787, entretanto, não
foi demonstrado causalmente.

### Resultados confirmados

1. **WDRC/openMHA x SigmaDSP concluído.** Foram validados N1-N7 e S1-S3 em
   níveis equivalentes de 45, 65 e 85 dB SPL, com 66 exports REW válidos nas
   campanhas com e sem SoftClip. A implementação sem SoftClip coincidiu com o
   modelo Sigma com erro absoluto mediano global de 0,067 dB. A repetição N7
   apresentou erro máximo de 0,28 dB e mediana absoluta de 0,10 dB.
2. **SoftClip é a implementação principal.** Contra a mesma referência CEC1,
   ele reduziu a diferença em aproximadamente 62% a 65 dB SPL e 70% a 85 dB
   SPL. Em 45 dB SPL a diferença não foi material e permanece condicionada ao
   piso de ruído. A implementação deve ser descrita como aproximação funcional,
   não reprodução bit a bit da CEC1.
3. **A falha do SPORT0 foi localizada em montagem.** O resistor R21, ligado a
   `SDATAI_0`, apresentava tombstone/mau contato. Não há evidência de uma
   incompatibilidade intrínseca entre o SPORT0 do ADAU1787 e o nRF5340.
4. **O curto foi localizado no ADAU1787 em pelo menos uma placa.** Após isolar
   IOVDD, o restante do VDD deixou de apresentar curto. A remoção do nPM1100 não
   eliminou a falha; o PMIC não é sustentado como causa primária nessa placa.
5. **Existe back-powering pela configuração de debug testada.** Com o nRF5340
   DK energizado e SB19 fechado, a placa sem alimentação intencional apresentou
   tensão residual e atividade I2C/I2S em torno de 0,64-0,66 V. O ensaio prova a
   condição indevida, mas não prova que ela destruiu o ADAU1787.
6. **O VDD compartilhado pode permanecer como fonte de IOVDD.** Na rodada
   comparativa, seu piso de ruído foi equivalente ou marginalmente inferior ao
   da EVAL. Não há justificativa para adicionar um regulador exclusivo de
   IOVDD apenas por ruído.

### Decisões de engenharia fechadas para a próxima revisão

1. **Debug e interfaces desligadas devem ser isolados.** VTref será somente a
   referência fornecida pelo alvo; alimentação externa será separada do SWD.
   SWD, I2S e GPIO devem usar proteção de partial power-down com `Ioff` onde
   necessário, e I2C deve usar isolamento próprio para barramento open-drain.
2. **BMX160 não será adotado.** Apesar da matriz LGA e das dimensões próximas
   às do BMI270, os pads 2 e 3 mudam de interface auxiliar para GND e o
   componente não oferece uma rota de lifecycle adequada. A revisão manterá o
   BMI270 e acrescentará um BMM150 externo, inicialmente no I2C primário para
   aproveitar o driver mantido no Zephyr.
3. **A rede RF será simplificada sem apagar o filtro do rádio.** A rede de
   matching/filtro exigida entre ANT do nRF5340 e J1 permanece. A rede T
   reconfigurável depois de J1 será removida e substituída por uma conexão fixa
   de 50 ohm até a antena. O MM8130-2600 permanece para comutação eventual para
   medição ou antena externa com adaptador apropriado. Essa decisão não equivale
   a afirmar que a antena interna está otimamente casada.
4. **Os LEDs serão dimensionados por driver e brilho, não apenas por cor.** CHG
   e ERR do nPM1100 drenam nominalmente 5 mA quando ativos. LD3/LD4 serão a
   referência de orçamento, considerando Vf, VSYS e compliance; LEDs do nRF
   serão calculados separadamente. A troca de cores só será liberada após
   tabela de corrente e verificação visual.

### Evidências fortes, mas não causais

- Com VBUS, AVDD iniciou aproximadamente 500 us antes de IOVDD.
- Com VBAT, as rampas foram próximas, mas IOVDD chegou ao regime ligeiramente
  antes de AVDD.
- Sequenciamento AVDD/HPVDD-IOVDD, injeção pelos pinos digitais e hot-plug são
  mecanismos plausíveis para as falhas, porém continuam sem confirmação
  causal ou análise física dos componentes.
- O ADAU1787 trincado representa uma falha provavelmente mecânica/interna, mas
  não deve ser agrupado automaticamente com os curtos de IOVDD.
- Os ensaios RF foram inconclusivos, provavelmente por contato instável entre
  a probe improvisada e o conector. Eles não suportam conclusão sobre S11,
  eficiência ou alcance.

### Itens ainda abertos

- resultado formal do soak test, incluindo duração, resets e power cycles;
- validação funcional BLE/RSSI do caminho RF simplificado e da comutação de J1;
- eventual caracterização quantitativa da antena somente quando houver VNA,
  fixture e probe adequados;
- integração e calibração do BMM150, incluindo hard/soft iron e interferência
  magnética da própria placa;
- tabela final de corrente, resistor, Vf e luminosidade dos LEDs;
- VPU V2S200D e decisão de posicionamento;
- bateria, autonomia e consumo por estado;
- latência, THD+N, ruído, crosstalk e resposta elétrica do sistema integrado;
- caracterização eletroacústica com microfones e receivers;
- mecanismo causal das falhas dos ADAU1787.

## Estado de configuração a congelar

- Firmware local `FW/new-tiresias`: `ed4cc8d` (`sigma program with volume
  working`), limpo e alinhado a `origin/main` no momento da inspeção.
- Repositório de avaliação: o `main` local contém `aed02e6` e `af3125c`, mas
  diverge do remoto, cujo topo é `309a644`. Há dois commits apenas locais e
  dezessete commits apenas remotos. A divergência inclui projeto/export
  SigmaStudio, scripts, LUT do SoftClip e resultados processados.
- Projeto Altium local: presente em `HW/Tiresias_HW-main`, mas fora do controle
  de versão deste repositório. A revisão e o hash do Job File ainda precisam
  ser registrados.

Essa divergência é um **bloqueador de freeze**. Ela deve ser resolvida
preservando os dados medidos locais e as alterações do SigmaStudio feitas no
Windows. Não usar merge destrutivo, reset ou checkout de arquivos antes de
criar um inventário e uma cópia identificada dos dois lados.

## Gates para encerrar a campanha

1. Concluir e revisar o soak test.
2. Reconciliar o repositório de avaliação sem perda de dados.
3. Regenerar auditorias, tabelas e figuras a partir do estado reconciliado.
4. Registrar hashes de FW, HW, projeto/export Sigma, dados e calibração.
5. Atualizar o Linear para refletir o estado real das tarefas e as decisões de
   RF, IMU, LEDs e proteção de interfaces.
6. Aprovar a lista de ECOs antes de modificar o Altium.

Documentos complementares:

- [ECOs priorizados](ECO.md)
- [Roadmap e milestones](MILESTONES.md)
- [Mapa de resultados publicáveis](PUBLICATION_MAP.md)
- [Checklist de freeze](FREEZE_CHECKLIST.md)

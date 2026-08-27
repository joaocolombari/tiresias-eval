# Checklist de encerramento e freeze

## 1. Soak test

- [ ] registrar identificador da placa e estado de retrabalho;
- [ ] registrar fonte, tensão, limite de corrente e presença de VBUS/VBAT/debugger;
- [ ] registrar commits de firmware e configuração do DSP;
- [ ] registrar horário inicial/final e duração efetiva;
- [ ] registrar número real de resets e ciclos de alimentação;
- [ ] salvar log bruto sem edição;
- [ ] resumir resets inesperados, underruns, perda de lock, falhas I2C/I2S/BLE e aquecimento;
- [ ] declarar PASS, PASS com ressalvas ou FAIL com critério explícito;
- [ ] vincular o artefato ao TIR-26.

## 2. Reconciliação do Git

- [ ] criar backup verificável dos dados e exports locais ainda não rastreados;
- [ ] documentar os dois commits locais e os commits remotos divergentes;
- [ ] integrar as alterações sem descartar medidas, LUTs, exports ou mudanças feitas no Windows;
- [ ] revisar conflitos manualmente, especialmente no projeto/export SigmaStudio e scripts de aplicação;
- [ ] executar novamente auditorias e geração de figuras;
- [ ] confirmar que arquivos grandes gerados continuam ignorados quando não forem necessários à reprodução;
- [ ] confirmar que todos os `.sss` necessários para o firmware estão rastreados;
- [ ] criar tag ou registrar commit final da campanha;
- [ ] não usar reset destrutivo como método de reconciliação.

## 3. Rastreabilidade da campanha WDRC

- [ ] congelar projeto SigmaStudio utilizado;
- [ ] congelar export compilado e relatório de recursos;
- [ ] congelar scripts de prescrição, headroom e SoftClip;
- [ ] congelar LUTs e calibrações;
- [ ] congelar dados REW brutos e textos exportados;
- [ ] congelar tabelas processadas e figuras finais;
- [ ] registrar versão do REW e configuração do sweep;
- [ ] registrar Scarlett com ganho de entrada removido e full scale de 9,74727 Vrms para a campanha final;
- [ ] registrar atenuação no bloco de saída e confirmar que o script de headroom não altera o DAC;
- [ ] registrar os hashes dos arquivos críticos em um manifesto;
- [ ] executar auditoria que conte perfis, níveis, variantes e arquivos esperados.

## 4. Hardware e firmware

- [ ] registrar revisão/Job File exatos da placa atual;
- [ ] registrar BOM e eventuais componentes removidos ou retrabalhados em cada amostra;
- [ ] registrar firmware `ed4cc8d` ou substituir pelo hash realmente usado no soak;
- [ ] arquivar o relatório de sequência de power-up do firmware;
- [ ] arquivar capturas de AVDD, IOVDD e alimentação para VBUS e VBAT;
- [ ] arquivar evidência da condição de debug com SB19 e distinguir SB19/SB47 e P19/P20 do nRF5340 DK;
- [ ] arquivar diagnóstico do R21/SPORT0;
- [ ] arquivar matriz de direção dos sinais ADAU-nRF e requisitos de `Ioff`, OE e isolamento de I2C;
- [ ] aprovar o redesenho SWD com VTref como referência, alimentação externa separada e proteção contra corrente reversa;
- [ ] arquivar os ensaios RF inconclusivos e registrar que a probe improvisada invalida conclusões de matching;
- [ ] aprovar a remoção da rede T pós-J1, preservando o matching/filtro do nRF, o MM8130 e a linha de 50 ohm;
- [ ] registrar a limitação aceita: a antena interna não será declarada otimamente casada sem VNA e fixture adequados;
- [ ] arquivar a comparação de pinout BMI270/BMX160 e a decisão BMI270+BMM150;
- [ ] registrar interface, alimentação, desacoplamento, endereço e pinos opcionais do BMM150;
- [ ] gerar tabela dos LEDs com driver, rail, cor, Vf, resistor, corrente e pior consumo simultâneo;
- [ ] conferir explicitamente que CHG e ERR do nPM1100 são contabilizados como sinks de 5 mA, não GPIOs comuns;
- [ ] vincular cada evidência a um item do ECO.

## 5. Governança no Linear

- [ ] atualizar o projeto, atualmente com datas e status da campanha original;
- [ ] concluir TIR-26 somente após revisar o soak;
- [ ] concluir TIR-14 ou marcá-lo como absorvido por TIR-11;
- [ ] atualizar TIR-7 preservando a distinção entre fato e hipótese;
- [ ] atualizar TIR-9 com resultado inconclusivo e decisão de arquitetura, sem apresentá-lo como caracterização concluída;
- [ ] registrar a decisão BMI270+BMM150 na tarefa de IMU correspondente;
- [ ] registrar na tarefa de Matheus que a troca de cores exige o balanço elétrico e fotométrico dos LEDs;
- [ ] manter TIR-10/TIR-25 e TIR-13 como trabalho futuro deliberado;
- [ ] criar/revisar itens correspondentes aos ECOs P0 aprovados;
- [ ] concluir TIR-16 quando o baseline, ECO, milestones e mapa de publicação estiverem revisados.

## 6. Assinatura do baseline

- [ ] João: hardware, riscos e escopo do ECO;
- [ ] Felipe: firmware, sequência de boot e artefatos Sigma/FW;
- [ ] Matheus: revisão independente de firmware, reprodução dos scripts e tabela de LEDs;
- [ ] registrar data da revisão;
- [ ] registrar exceções aceitas e itens explicitamente adiados.

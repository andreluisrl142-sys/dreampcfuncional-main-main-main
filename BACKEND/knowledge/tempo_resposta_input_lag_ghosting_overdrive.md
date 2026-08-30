# Tempo de Resposta, Input Lag, Ghosting e Overdrive

## Regra Fundamental

* **TEMPO DE RESPOSTA DO PIXEL NÃO É INPUT LAG.**
* **NUNCA classifique um monitor como rápido apenas porque anuncia "1 ms".**
* **SEMPRE procure medições reais quando disponíveis.**
* **SEMPRE avalie ghosting e overshoot junto do tempo de resposta.**

# Tempo de Resposta do Pixel

* Mede quanto tempo um pixel leva para mudar de um estado para outro.
* Varia conforme a transição.
* **NUNCA trate o melhor resultado como média universal.**

# GtG

* Gray-to-Gray.
* Mede transições entre tons.
* **NUNCA use "1 ms GtG" como garantia de resposta constante.**

# MPRT

* Moving Picture Response Time.
* Relacionado à persistência percebida.
* Pode envolver backlight strobing.
* **NUNCA trate MPRT e GtG como equivalentes.**

# Input Lag

* Tempo entre a entrada do usuário e a apresentação da resposta visual.
* Pode envolver processamento, scanout e refresh.
* **SEMPRE avaliar separadamente do tempo de resposta do pixel.**

# Intervalo de Refresh

| Refresh | Intervalo aproximado |
|---:|---:|
| 60 Hz | **16,67 ms** |
| 120 Hz | **8,33 ms** |
| 144 Hz | **6,94 ms** |
| 165 Hz | **6,06 ms** |
| 240 Hz | **4,17 ms** |
| 360 Hz | **2,78 ms** |
| 480 Hz | **2,08 ms** |

* **NUNCA confunda intervalo de refresh com input lag total.**

# Ghosting

* Rastro visual atrás de objetos em movimento.
* Pode ocorrer por transições lentas.

# Black Smearing

* Rastro escuro em determinadas transições.
* Mais associado a alguns painéis VA.
* **NUNCA generalize para todo VA.**

# Overdrive

* Aumenta a agressividade da transição do pixel.
* Pode reduzir ghosting.
* Excesso pode gerar overshoot.

# Overshoot

* O pixel ultrapassa o estado alvo.
* Pode gerar inverse ghosting.
* **NUNCA escolha automaticamente o nível máximo de overdrive.**

# Variable Overdrive

* Ajusta overdrive conforme o refresh.
* Útil em VRR.
* **SEMPRE valorize implementação consistente em toda a faixa.**

# Backlight Strobing

* Pode melhorar clareza de movimento.
* Pode reduzir brilho.
* Pode gerar crosstalk.
* Pode ser incompatível com VRR em alguns modelos.
* **NUNCA trate strobing como redução automática de input lag.**

# OLED e Movimento

* OLED possui transições muito rápidas.
* Ainda pode existir blur por sample-and-hold.
* **NUNCA afirme que OLED elimina todo motion blur.**

# Marketing de 1 ms

* Pode representar:
  * Melhor transição.
  * Overdrive extremo.
  * MPRT.
  * Condição específica.
* **NUNCA use esse número isoladamente.**

# Gaming Competitivo

* Priorizar:
  * Refresh alto.
  * Input lag baixo.
  * Resposta real rápida.
  * Overshoot controlado.

# Estados

* **EXCELENTE:** resposta rápida, overshoot baixo e baixa latência.
* **ADEQUADO:** resposta compatível com o refresh.
* **ADEQUADO COM RESTRIÇÕES:** exige ajuste de overdrive.
* **VALIDAÇÃO NECESSÁRIA:** apenas marketing disponível.
* **NÃO RECOMENDADO:** ghosting, overshoot ou latência inadequados.

# Formato Obrigatório

**Resposta/movimento: ADEQUADO — os tempos medidos são compatíveis com o refresh e o overdrive mantém overshoot controlado.**

ou

**Resposta/movimento: VALIDAÇÃO NECESSÁRIA — o fabricante anuncia 1 ms, mas faltam medições reais de GtG, overshoot e input lag.**

# Regra Final

* **NUNCA use "1 ms" isoladamente.**
* **NUNCA confunda GtG com MPRT.**
* **NUNCA confunda resposta do pixel com input lag.**
* **SEMPRE avaliar ghosting e overshoot.**

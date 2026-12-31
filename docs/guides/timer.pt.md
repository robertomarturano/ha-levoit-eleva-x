# Temporizador

🇬🇧 [English](timer.md) · 🇮🇹 [Italiano](timer.it.md) · 🇪🇸 [Español](timer.es.md) · 🇫🇷 [Français](timer.fr.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇳🇱 [Nederlands](timer.nl.md)

O temporizador desliga o purificador. Funciona dentro do purificador, por isso atua também com o Home Assistant desligado. Têm-no os modelos Eleva, EverestAir, Vital e Vital Pet; só foi experimentado no Eleva 300X (EU) e no EverestAir `LAP-EL551S-AEUR`.

Clique em **Temporizador nativo** na página do purificador para abrir a janela do temporizador. Escolha horas e minutos, ou uma das cinco durações rápidas (30 min, 1 h, 2 h, 4 h, 8 h), e prima **Iniciar**. As durações rápidas só preenchem o tempo. **Parar temporizador** cancela-o. Para mudar um temporizador em curso, pare-o e inicie outro. O purificador tem de estar ligado.

- A janela faz a contagem decrescente a cada segundo. **Fim do temporizador nativo** mostra a que horas o purificador se desliga. **Tempo restante do temporizador nativo** dá os segundos que faltam, segundo a última leitura do purificador, para usar em automatizações.
- Numa automatização, use `number.set_value` na entidade do temporizador: **1–1439** minutos inicia-o, 0 cancela-o. Enquanto houver um temporizador em curso, um novo é recusado: defina primeiro 0.
- **Se faltar a luz, o temporizador perde-se.** Quando a corrente volta, o purificador fica desligado. Experimentado no Eleva 300X (EU) e no EverestAir.
- Se a janela não abrir, atualize a página (Ctrl+F5). O controlo numérico normal do Home Assistant continua a funcionar.
- Depois de premir **Iniciar** ou **Parar temporizador**, a janela pode mostrar «A aguardar confirmação…». Se indicar «O temporizador não foi confirmado», veja a app VeSync antes de tentar de novo: o purificador pode ter recebido o comando. Uma notificação também o indica, mesmo quando o temporizador foi iniciado por uma automatização.

No **EverestAir, Vital e Vital Pet**, o tempo restante vem do estado normal do purificador, que pode ter vários minutos de atraso. Por isso:

- um temporizador iniciado na app aparece no Home Assistant ao fim de cerca de 3 minutos, às vezes mais, e a duração total é o primeiro tempo restante visto;
- um temporizador muito curto (1 a 3 minutos) pode terminar antes de o Home Assistant o ver;
- um temporizador iniciado no Home Assistant pode desaparecer se a nuvem não o tiver mostrado até ao fim do prazo de confirmação. No purificador continua a contar, e volta a aparecer quando a nuvem o mostrar;
- um temporizador iniciado na app só pode ser cancelado se o purificador indicar exatamente um temporizador de desligar. Caso contrário nada é cancelado e uma mensagem remete-o para a app.
- se, logo após ligar o purificador, não conseguir iniciar o temporizador, espere alguns segundos e tente de novo: nada foi iniciado.

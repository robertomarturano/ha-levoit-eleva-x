# Suporte, descoberta e mapeamento de funções

🇬🇧 [English](support.md) · 🇮🇹 [Italiano](support.it.md) · 🇪🇸 [Español](support.es.md) · 🇫🇷 [Français](support.fr.md) · 🇩🇪 [Deutsch](support.de.md) · 🇳🇱 [Nederlands](support.nl.md)

## Modo de suporte

Regista como a nuvem VeSync responde, para encontrar a causa de um problema. Não envia comandos ao purificador.

1. Abra Configurar → **Suporte e descoberta** e ative **Modo de suporte**.
2. Escolha ao fim de quantos minutos se desliga sozinho: 60–240, 60 por predefinição. Ao guardar, a integração é recarregada. Para registar durante mais tempo, desative o modo e volte a ativá-lo: mudar os minutos com o modo ativo não altera a hora a que termina.
3. Faça uma vez aquilo que não funciona.
4. Abra o menu de três pontos da entrada da integração e escolha **Descarregar dados de diagnóstico**. Leia o ficheiro antes de o partilhar.
5. Desative o modo. O relatório fica guardado: pode descarregá-lo mesmo depois de o modo terminar, até iniciar um novo.

**Atenção:** a VeSync limita os pedidos de cada conta. Com um só Eleva, uma sessão de suporte ou de descoberta faz cerca de 360 pedidos por hora, em vez de cerca de 180. Cada Eleva a mais acrescenta cerca de 240, e cada purificador de outro tipo cerca de 120. Num teste, o limite foi atingido ao fim de cerca de 36 minutos e a app VeSync mostrou «demasiadas tentativas» durante cerca de 1 h 40 min. Faça sessões curtas e use a app o menos possível entretanto.

## Modo de descoberta e purificadores desconhecidos

O **Modo de descoberta** está no mesmo passo e funciona como o modo de suporte. Regista também que valores da nuvem mudam quando altera algo na app. Enquanto está ativo, cada purificador tem uma lista, **Descoberta: alteração feita na app**, e um botão, **Descoberta: assinalar a alteração**: altere algo na app, escolha o que alterou e prima o botão. A integração observa durante 5 minutos. Nada é enviado ao purificador.

**Purificadores desconhecidos.** Um purificador Levoit que não está na tabela aparece só com sensores, para os valores que realmente comunica, e sem controlos. Um aviso em «Correções», no Home Assistant, informa-o disso. Para ajudar a acrescentá-lo, use o modo de descoberta e envie o ficheiro de diagnóstico. Também pode tentar o [mapeamento de funções](#mapeamento-de-funções).

## Mapeamento de funções

O mapeamento ensina à integração uma função da app que não tem controlo no Home Assistant. O utilizador altera a função na app; a integração vê o que mudou e, com o seu consentimento, experimenta alguns comandos. Quando um resulta, fica na página do purificador um interruptor ou uma lista para essa função.

Para começar, desative os modos de suporte e de descoberta, abra Configurar → **Mapear uma função (guiado)**, assinale a função e a caixa de consentimento e prima Enviar. Durante a sessão, a página do purificador mostra **Função a mapear**, **Estado do mapeamento** (diz o que fazer em cada momento) e os botões **Iniciar mapeamento**, **Sim, testar a partir do HA**, **É a função certa**, **Não é a função certa** e **Cancelar mapeamento**. Desaparecem quando a sessão termina. Se não fizer nada durante 10 minutos, a sessão termina sozinha.

- **Até agora só uma função foi mapeada num purificador real**: Arranque adaptativo, num Eleva 300X.
- Serve para os modelos Eleva, os Vital Pet e os purificadores desconhecidos. As funções que já têm a sua própria entidade não são propostas.
- **Se escrever o nome de uma função, escolha um nome neutro**, como «Luz noturna». O nome aparece no registo do mapeamento, e o registo é feito para ser partilhado: não use nomes de pessoas, divisões ou redes. Leia o registo antes de o partilhar.
- Enquanto trabalha, a integração lê a nuvem cerca de 4 vezes por minuto, até 35 minutos por função. O limite de pedidos da VeSync também se aplica aqui: não mapeie durante longos períodos. Se a VeSync responder que há demasiados pedidos, a sessão é interrompida de imediato.
- Se entretanto o acesso ao VeSync expirar, a sessão é interrompida e uma notificação indica-o. Inicie-a de novo.
- Se uma sessão terminar com uma definição ainda alterada, uma notificação indica os valores a repor na app.

**Mapeamentos que já tem:** um mapeamento confirmado mantém a sua entidade. Há uma exceção: um mapeamento do ecrã, do bloqueio do ecrã, da deteção de luz ou do silenciamento do áudio, num modelo que tem agora a sua própria entidade para essa função. Já não funciona e a entidade antiga fica indisponível: elimine-a à mão. Se tinha mapeado o período silencioso como interruptor, o interruptor fica e a nova lista **Período silencioso** não é acrescentada.

**Guia passo a passo**, com imagens, em sete idiomas: [mapeamento de funções guiado](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=pt).

# Definições

🇬🇧 [English](settings.md) · 🇮🇹 [Italiano](settings.it.md) · 🇪🇸 [Español](settings.es.md) · 🇫🇷 [Français](settings.fr.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇳🇱 [Nederlands](settings.nl.md)

Abra Configuração → Dispositivos & serviços → Levoit Eleva X → Configurar. Cada página tem o botão **Menu principal**: volta atrás sem guardar essa página.

Há sete páginas:

- **Registo na nuvem**: voltar a iniciar sessão no VeSync ([Conta VeSync](#conta-vesync)).
- **Confirmação da nuvem**: quanto tempo o Home Assistant espera pela nuvem.
- **Velocidades para a Alexa**: dizer 1, 2, 3 em vez de uma percentagem.
- **Idioma**: o idioma dos nomes, dos modos e das mensagens ([como fazer](automations.pt.md)).
- **Novas versões**: um aviso quando há uma ([como](#novas-versões-da-integração)).
- **Suporte e descoberta**: registar o que acontece, para encontrar um problema.
- **Mapear uma função (guiado)**: acrescentar uma função da app ([como fazer](support.pt.md#mapeamento-de-funções)).

## Atualizações e prazo de confirmação

Abra Configurar → **Confirmação da nuvem**. Há um só valor a escolher, o prazo de confirmação:

- **A cada 120 segundos** é lido o estado completo de cada purificador. Este tempo é definido pela integração e não pode ser alterado.
- No **Eleva**, ligar/desligar, modo, velocidade, PM e índice de qualidade do ar são lidos também a cada 30 segundos. Uma alteração feita na app vê-se em cerca de 30 segundos. As outras definições e os filtros atualizam-se em cerca de 120 segundos, mais o atraso da nuvem.
- **Uma vez por dia**, a integração pergunta ao VeSync se há um firmware mais recente, com um único pedido para todos os purificadores. O primeiro é enviado cinco minutos depois do arranque.
- **Prazo de confirmação de comandos (segundos, 150–600)**: 240 por predefinição. Durante quanto tempo o Home Assistant continua a mostrar o que pediu, enquanto a nuvem se atualiza. Se o prazo terminar antes, volta a ver o valor da nuvem. Uma notificação indica os controlos em causa e desaparece sozinha se a alteração aparecer mais tarde. Se alterar um controlo e o repuser antes de a nuvem mostrar a primeira alteração, espere pelo fim do prazo: até lá, o Home Assistant pode não mostrar uma alteração feita na app e, no Eleva, **Ativar ecrã** pode continuar indisponível durante algum tempo mesmo depois de desativar a deteção de luz.

**Mantenha o prazo mais longo do que o atraso da sua nuvem.** No EverestAir, a nuvem demorou até 185 segundos a mostrar uma alteração. Com um prazo de 150 segundos, o modo antigo pode voltar ao ecrã durante algum tempo, embora o purificador já tenha mudado. Deixe 240 ou escolha um valor mais alto.

Se a nuvem tiver um problema breve, os últimos valores ficam no máximo 90 segundos. Depois, as entidades ficam indisponíveis até à próxima leitura correta. Se a VeSync responder que há demasiados pedidos, ficam indisponíveis de imediato: a integração espera 1 minuto, depois cada vez mais, até 15 minutos, e volta a tentar sozinha.

## Novas versões da integração

Abra Configurar → **Novas versões**. **Verificar atualizações automaticamente** está ativada no início. Uma vez por dia, o Home Assistant pergunta ao GitHub se há uma versão nova, e a entidade **Atualização do Levoit Eleva X** indica-o: também aparece em Configuração → Sistema → Atualizações, entre as que não podem ser instaladas a partir daí. Nada é transferido: para atualizar, siga os passos do [README](../../README.pt.md#atualizar).

Destina-se a quem copiou os ficheiros à mão. Se usa o Marketplace ou o HACS, eles já avisam e esta entidade não existe. A primeira verificação acontece cinco minutos depois do arranque. Se o GitHub não responder, nada acontece e o Home Assistant tenta de novo no dia seguinte.

## Acesso expirado

De vez em quando a VeSync faz expirar o acesso. A integração volta a iniciar sessão sozinha. Se isso acontecer precisamente quando usa o temporizador, o silenciamento do áudio, o ângulo da saída de ar, ECO, uma função adicional do Eleva, uma função mapeada ou qualquer controlo de um Vital Pet, o comando não é repetido e o Home Assistant mostra: «O acesso ao VeSync tinha expirado e o comando não foi executado. Tente novamente.» Dê o comando outra vez. Não precisa de introduzir a palavra-passe. O Home Assistant só lhe pede que inicie sessão de novo se a VeSync recusar o novo acesso.

## Conta VeSync

Na app VeSync, a integração aparece como um dispositivo chamado `HA-` seguido do nome do administrador do Home Assistant. Para fazer um novo acesso, prima o botão **Voltar a autenticar na nuvem**, ou abra Configurar → **Registo na nuvem**, assinale **Registar novamente na nuvem agora** e prima Enviar. O botão pertence à conta: encontra-o entre as entidades da integração, não na página do purificador. Um novo acesso não retira as entradas antigas da lista da VeSync. A palavra-passe fica na entrada de configuração do Home Assistant.

**Mudou o e-mail, a palavra-passe ou o país?** Em Configuração → Dispositivos & serviços → Levoit Eleva X, abra o menu de três pontos da entrada (chama-se **VeSync Cloud**) e escolha **Reconfigurar**. Tem de ser a mesma conta VeSync. As entidades, os nomes, o histórico e as definições ficam. Para outra conta, adicione uma nova entrada.

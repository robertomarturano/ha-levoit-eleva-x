# Problemas, privacidade e remoção

🇬🇧 [English](problems.md) · 🇮🇹 [Italiano](problems.it.md) · 🇪🇸 [Español](problems.es.md) · 🇫🇷 [Français](problems.fr.md) · 🇩🇪 [Deutsch](problems.de.md) · 🇳🇱 [Nederlands](problems.nl.md)

- **Um controlo volta ao valor anterior.** A nuvem não confirmou a alteração dentro do prazo. O Home Assistant avisa com uma notificação. Veja a app ou o purificador antes de tentar de novo, e leia [Prazo de confirmação](settings.pt.md#atualizações-e-prazo-de-confirmação).
- **Ativar ecrã não pode ser usado.** Desative a deteção de luz e espere alguns minutos até a nuvem o confirmar. (A VeSync responde com o erro 11017000 se o ecrã for alterado com a deteção de luz ativa.) No Eleva também não está disponível em Sono: escolha outro modo.
- **«Esta função ainda não foi experimentada no seu modelo».** Veja [Funções ainda não experimentadas no seu modelo](compatibility.pt.md#funções-ainda-não-experimentadas-no-seu-modelo).
- **«O comando falhou ou o purificador está indisponível».** O comando pode ter chegado ou não. Veja o purificador ou a app, verifique se o purificador está ligado e online, espere um minuto e tente mais uma vez.
- **Todas as entidades estão indisponíveis.** Verifique na app VeSync se o purificador está online. Se o Home Assistant arrancar quando a internet ou o VeSync não estiverem acessíveis, a integração espera e liga-se sozinha; a palavra-passe continua correta.
- **O purificador está desligado depois de uma falha de energia.** Quando a corrente volta, o Eleva 300X (EU) e o EverestAir ficam desligados e o temporizador em curso perde-se. O Eleva mantém o silenciamento do áudio como estava. O EverestAir volta a ativar o ecrã e, quando for ligado, abre a saída de ar a 75°, mesmo que o utilizador tivesse escolhido outra coisa. Os outros modelos não foram experimentados.
- **Um purificador que retirou da conta VeSync ainda está no Home Assistant.** As entidades dele estão indisponíveis. Abra a página do dispositivo e elimine-o no menu. O Home Assistant recusa enquanto o purificador ainda estiver na conta, mesmo offline. Se o registar de novo, volta sozinho.
- **A app VeSync diz «demasiadas tentativas», ou todas as entidades ficaram indisponíveis durante o suporte, a descoberta ou o mapeamento.** Desative os modos de suporte e de descoberta, pare o mapeamento se estiver em curso e não use a app durante algum tempo. A integração volta a tentar sozinha: não a recarregue nem inicie sessão de novo.

**Privacidade.** Partilhe só os ficheiros de diagnóstico, e leia-os primeiro. Nunca partilhe palavras-passe, tokens de acesso nem identificadores da conta ou dos dispositivos.

**Remoção.** Elimine a entrada Levoit Eleva X em Configuração → Dispositivos & serviços, elimine a pasta `/config/custom_components/levoit_eleva_x` e reinicie o Home Assistant. O purificador continua na sua conta VeSync. Para voltar a uma versão anterior, reponha a pasta que guardou e reinicie.

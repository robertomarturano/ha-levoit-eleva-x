# Levoit Eleva X

Integração do Home Assistant para os purificadores de ar Levoit, controlados através da nuvem VeSync.

🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md) · 🇳🇱 [Nederlands](README.nl.md)

> Experimentada em purificadores reais: **Eleva 300X** `LAP-C341S-WEU` e **EverestAir** `LAP-EL551S-AEUR`. Para todos os outros modelos, consulte [Purificadores suportados](docs/guides/compatibility.pt.md). Home Assistant 2026.7.0 ou posterior.

## O que oferece

- **Ventoinha**: ligar e desligar, velocidades e modos do seu modelo.
- **Medições**: PM 1.0, PM 2.5, PM 10, qualidade do ar e duração dos filtros.
- **Definições**: ecrã, bloqueio do ecrã, deteção de luz, silenciar áudio, ângulo da saída de ar e as funções adicionais do Eleva.
- **Temporizador** do próprio purificador: funciona mesmo quando o Home Assistant está desligado.
- **Mapeamento de funções**: acrescenta uma função da app que a integração ainda não conhece.

O que vê depende das funções do seu modelo: estão na [tabela dos modelos](docs/guides/compatibility.pt.md).

## O que pode fazer com ela

- Pôr o purificador a funcionar mais depressa quando o ar está mau, e em silêncio à noite.
- Desligá-lo ao fim de algum tempo, mesmo com o Home Assistant desligado.
- Acompanhar ao longo do tempo os valores PM e a qualidade do ar, e comparar divisões.
- Receber um aviso antes de um filtro se esgotar.
- Usar um só painel, e um só assistente de voz, para o purificador e para o resto da casa.

Há automatizações prontas em [Exemplos de automatizações](docs/guides/automations.pt.md#exemplos-de-automatizações).

## Instalar e atualizar

Precisa do Home Assistant 2026.7.0 ou mais recente, de uma ligação à internet e de um purificador já adicionado à app VeSync, com uma conta de e-mail e palavra-passe. Antes de começar, procure o código exato do seu purificador na [tabela dos modelos](docs/guides/compatibility.pt.md#modelos-e-funções).

### 1. Transferir a integração

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 ou posterior, com o Marketplace:**

1. Prima o botão acima e confirme. Ou abra Configuração → Marketplace → **Adicionar a partir do link** e introduza `https://github.com/robertomarturano/ha-levoit-eleva-x`. O Home Assistant pode pedir-lhe que ligue uma conta GitHub.
2. Abra **Levoit Eleva X** e prima **Instalar**. Da primeira vez, o Home Assistant pede-lhe que aceite um aviso sobre os riscos dos projetos da comunidade.
3. Reinicie o Home Assistant.

**Home Assistant da 2026.7 à 2026.10, com o HACS já instalado:**

Use o mesmo botão ou adicione `https://github.com/robertomarturano/ha-levoit-eleva-x` no HACS como repositório personalizado do tipo integração. Depois transfira **Levoit Eleva X** e reinicie o Home Assistant.

**À mão, sem o Marketplace nem o HACS:**

1. Transfira `levoit_eleva_x-X.Y.Z-install.zip` da [versão mais recente](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Faça uma cópia da pasta `/config/custom_components/levoit_eleva_x`, se já existir.
3. Extraia o ZIP de modo que exista `/config/custom_components/levoit_eleva_x/manifest.json`.
4. Reinicie o Home Assistant e atualize a página do navegador (Ctrl+F5).

### 2. Ligar a conta VeSync

Abra Configuração → Dispositivos & serviços → **Adicionar integração**, escolha **Levoit Eleva X** e introduza estes três valores:

- **Endereço de e-mail**: o endereço da sua conta VeSync.
- **Palavra-passe**: a palavra-passe da mesma conta.
- **País**: o país escolhido na conta VeSync. É proposto o que está definido no Home Assistant. Determina qual o servidor VeSync usado.

Os seus purificadores aparecem com as respetivas entidades. Quais vê, e para que servem, está explicado em [Controlos](docs/guides/controls.pt.md). Se algo não estiver disponível, consulte [Problemas](docs/guides/problems.pt.md).

Se o formulário mostrar um erro:

- **«A autenticação falhou»**: verifique o endereço e a palavra-passe, iniciando sessão na app VeSync. A verificação em dois passos não é suportada: se estiver ativada na sua conta VeSync, desative-a.
- **«Não é possível ligar ao VeSync ou foi atingido o limite de pedidos da nuvem»**: a palavra-passe pode estar certa. Espere alguns minutos e tente novamente.
- **«Não foi encontrado nenhum purificador Levoit suportado»**: verifique o país e confirme que o purificador está nesta conta e na [tabela](docs/guides/compatibility.pt.md#modelos-e-funções).

O Home Assistant também pode encontrar o purificador sozinho, quando este entra na mesma rede com um nome que começa por `levoit-`. A integração aparece então entre as descobertas; continua a ter de introduzir os três valores. Ainda não foi experimentado.

### Atualizar

- **Com o Marketplace ou o HACS:** a atualização aparece em Configuração. Instale-a e reinicie o Home Assistant.
- **À mão:** repita os passos com o novo ficheiro ZIP. Em ambos os casos, leia primeiro o [registo de alterações](CHANGELOG.md).

**Porquê uma conta GitHub:** esta integração é adicionada a partir do seu endereço, por isso o Home Assistant pergunta ao GitHub se há uma versão nova. Liga a sua conta gratuita uma única vez, e o Home Assistant só lê informações públicas. Se a desligar, a integração continua a funcionar, mas deixa de receber os avisos de atualização. Com o ficheiro ZIP não é necessária uma conta: a própria integração procura uma versão nova uma vez por dia ([como](docs/guides/settings.pt.md#novas-versões-da-integração)).

Ao atualizar, mantenha a entrada que já tem: os nomes, os ID das entidades e as definições ficam. Quando adiciona um novo purificador à app VeSync, ele aparece sozinho no Home Assistant, normalmente em menos de um minuto.

### Voltar a uma versão anterior

- **Com o Marketplace:** abra **Levoit Eleva X**, escolha **Instalar outra versão** no menu e reinicie o Home Assistant.
- **À mão:** reponha a pasta que guardou e reinicie o Home Assistant.

### Remover

1. Elimine a entrada **Levoit Eleva X** em Configuração → Dispositivos & serviços.
2. Prima **Desinstalar** no Marketplace, retire-a do HACS ou elimine a pasta `/config/custom_components/levoit_eleva_x`.
3. Reinicie o Home Assistant. O purificador continua na sua conta VeSync.

## Limitações conhecidas

- Funciona apenas através da internet: se a nuvem da VeSync ou a sua linha falharem, não há controlo. Não existe controlo local.
- A VeSync não publica uma interface oficial para isto. Uma alteração do lado da VeSync pode impedir a integração de funcionar.
- Uma alteração pode demorar alguns minutos a aparecer ([porquê](docs/guides/settings.pt.md#atualizações-e-prazo-de-confirmação)).
- A VeSync limita os pedidos de cada conta; a app e a integração partilham o limite.
- Só são suportados purificadores de ar. Os humidificadores, ventoinhas, tomadas e outros produtos VeSync são ignorados; é possível que a integração oficial VeSync os suporte. Se usar as duas com a mesma conta, cada purificador aparece duas vezes e os pedidos de ambas contam para o mesmo limite. Desativar um dispositivo numa delas não reduz os pedidos dessa integração.
- As horas do período silencioso e a limpeza automática dos modelos Vital Pet estão apenas na app.

## Documentação

Todas as páginas estão no [índice](docs/README.pt.md): controlos, temporizador, definições, Alexa, automatizações, mapeamento de funções, problemas e remoção.

## Licença

Utilização gratuita para fins não comerciais, também para a modificar e partilhar, segundo a [PolyForm Noncommercial License 1.0.0](LICENSE). A utilização comercial requer a autorização escrita do autor, Roberto Marturano. O tipo de letra das bandeiras em `frontend/assets` tem uma licença própria, a OFL.

## Agradecimentos

Aos autores do [pyvesync](https://github.com/webdjoe/pyvesync) (licença MIT), a biblioteca com que esta integração comunica com a VeSync. É um projeto separado: os problemas desta integração comunicam-se aqui, não lá.

Projeto independente, não criado nem apoiado pela Levoit ou pela VeSync: consulte o [aviso legal](DISCLAIMER.md).

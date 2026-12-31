# Controlos

🇬🇧 [English](controls.md) · 🇮🇹 [Italiano](controls.it.md) · 🇪🇸 [Español](controls.es.md) · 🇫🇷 [Français](controls.fr.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇳🇱 [Nederlands](controls.nl.md)

Depois de um comando, a nuvem pode demorar alguns minutos a mostrar o novo estado. Até lá, o controlo tem o aspeto habitual e mostra o que pediu ([Prazo de confirmação](settings.pt.md#atualizações-e-prazo-de-confirmação)). A integração não repete um comando por si só, com uma exceção: se o acesso ao VeSync tinha expirado, volta a iniciar sessão e envia o comando mais uma vez. Os comandos que nunca são repetidos estão em [Acesso expirado](settings.pt.md#acesso-expirado).

## Velocidade e modo

- Se escolher uma velocidade, o purificador passa para **Manual**. No Eleva, escolher uma velocidade ou um modo com o purificador desligado também o liga.
- **Velocidades e Turbo**: no Eleva e no EverestAir o controlo deslizante tem as velocidades 1, 2 e 3 (33, 66 e 100%), como na app. Turbo é um modo, mais forte do que a velocidade 3, e não mostra percentagem; no Eleva o sensor «Velocidade atual da ventoinha» indica então 4. «Diminuir a velocidade da ventoinha» a partir de Turbo passa para a velocidade 3. Enquanto a velocidade for desconhecida, por exemplo durante alguns minutos depois de escolher Automático ou Sono, «Diminuir a velocidade da ventoinha» desliga o purificador. Até à versão 0.9.0, 100% no Eleva era Turbo: uma automatização que o usava para Turbo tem agora de escolher o modo `turbo`.
- Nos modelos de quatro velocidades, o controlo deslizante tem 25, 50, 75 e 100%. Em Turbo, «Aumentar a velocidade da ventoinha» não faz nada.
- **ECO** (só EverestAir) é o modo Automático com o perfil de poupança de energia da app. Escolhe-se na lista de modos da ventoinha. Se o ECO for recusado, o purificador pode ficar em Automático. Se depois escolher **Automático**, sai do ECO. Outro perfil que tenha escolhido na app não é alterado. Experimentado no EverestAir `LAP-EL551S-AEUR`.
- **Animais** (Vital) e os três modos de escudo antiodores (Vital Pet, Vital Pet Pro) são os da app. A limpeza automática dos Vital Pet não está disponível. Não experimentados num purificador.
- O Eleva tem ainda dois sensores. **Modo atual** mostra Desligado, Manual, Automático, Sono ou Turbo. **Velocidade atual da ventoinha** é a velocidade a que a ventoinha gira realmente: de 1 a 3, ou 4 em Turbo; com o purificador desligado, é 0 ou desconhecida.

## Ângulo da saída de ar (EverestAir)

Escolha 45°, 60°, 75° ou 90°. O purificador tem de estar ligado: o Home Assistant não o liga por si e avisa-o. 45° e 90° foram experimentados no EverestAir `LAP-EL551S-AEUR`.

## Ecrã e deteção de luz

Com a **Deteção de luz** ativa, é o purificador que decide sobre o ecrã. Por isso **Ativar ecrã** não pode ser usado enquanto a deteção de luz não estiver desativada. No Eleva, o controlo fica indisponível até a nuvem o confirmar; no EverestAir e no Vital, o comando é recusado com uma mensagem. Em Sono não é possível alterar o ecrã do Eleva em caso algum, tal como na app. A integração não desativa a deteção de luz por si. O **Bloqueio do ecrã** bloqueia os botões do purificador.

Nos Vital Pet, o ecrã e o bloqueio são enviados com outras definições, copiadas do último estado. Se o purificador não as comunicou, nada é enviado e uma mensagem indica-o. Tente novamente após a próxima atualização.

## Silenciar áudio

Quando está ativo, o purificador não emite sons. O purificador já tem de estar ligado. Durante alguns minutos após uma alteração, até a nuvem a confirmar, a alteração contrária é recusada com uma mensagem. Nem todos os Eleva têm este controlo: veja a [tabela](compatibility.pt.md#modelos-e-funções).

## Luz noturna (Core 200S)

A pequena luz do purificador: ligada, reduzida ou desligada. Não foi experimentada num purificador.

## Funções adicionais do Eleva

Estas seis funções da app já não precisam do mapeamento: estão na página do purificador, entre as entidades de configuração. **No 300X (EU) foram experimentadas as seis a partir do Home Assistant**, Arranque adaptativo com o interruptor criado pelo mapeamento; a opção **Programado** do período silencioso não foi experimentada.

| Função | O que pode escolher |
| --- | --- |
| **Perfil automático** | Conforto diário, Purificação direcionada, Cuidado avançado |
| **Arranque adaptativo** | ligado / desligado |
| **Manual dinâmico** | ligado / desligado |
| **Sono dinâmico** | ligado / desligado |
| **Anel luminoso** (não no `LAP-C342S-WUSR`) | Brilhante, Atenuado |
| **Período silencioso** | Desligado, Segue a luz, Programado |

- **As horas de início e fim do período silencioso definem-se na app VeSync.** O Home Assistant não as mostra e devolve-as sem alterações. Se o purificador não comunicar horas válidas, **Programado** é recusado e uma mensagem pede-lhe que as defina na app. **Desligado** também pode ser recusado, quando o período definido na app é programado mas sem horas válidas.
- O perfil e os três interruptores são sempre enviados em conjunto. Antes de uma alteração, a integração volta a ler o purificador e devolve os outros valores tal como estão. Se faltar algum, nada é enviado e uma mensagem indica-o.
- Depois de uma alteração na app, espere alguns minutos antes de mudar uma destas funções no Home Assistant: a nuvem pode ainda mostrar os valores antigos.
- **O perfil automático só pode ser alterado com o purificador ligado em Automático.** Nos outros modos e com o purificador desligado não está disponível: uma automatização tem de escolher primeiro Automático.
- **«Manual dinâmico» só pode ser alterado com o purificador ligado em Manual (não em Turbo), e «Sono dinâmico» só com o purificador ligado em Sono.** Nos outros casos não estão disponíveis: uma automatização tem de escolher primeiro o modo. Mesmo indisponíveis, mantêm a definição que tinham.
- **Em Sono não é possível alterar o anel luminoso, o ecrã nem o silenciamento do Eleva**, tal como na app VeSync: os três controlos ficam indisponíveis até escolher outro modo.
- Se já tinha mapeado uma destas funções, a sua entidade fica, com o nome e o histórico, e a nova não é acrescentada.

## Medições

Os sensores PM usam µg/m³. **Índice de qualidade do ar do dispositivo** (Eleva) é o número dado pelo purificador. **Nível de qualidade do ar** é a avaliação que o purificador faz: no Eleva por palavras (Ótima, Razoável, Má, Muito má), nos outros modelos com um número de 1 (melhor) a 4 (pior). Um valor em falta ou impossível aparece como desconhecido, nunca como um número inventado. Os sensores dos filtros dão a percentagem que resta: **Vida útil do filtro HEPA** e **Vida útil do filtro de carvão** no Eleva, **Vida útil do filtro** nos outros modelos. Cada modelo só tem os sensores dos valores que comunica.

Cada valor PM tem também um sensor por palavras: **PM 1.0 · Qualidade**, **PM 2.5 · Qualidade** e **PM 10 · Qualidade**. Seguem as faixas abaixo, que foram escolhidas para esta integração e não são um índice oficial de qualidade do ar.

| PM | Excelente | Razoável | Má | Muito má |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Pré-filtro, luz e firmware

Estes sensores só aparecem se o purificador ou o VeSync comunicar o valor. **Dias restantes do filtro**, **Luz ambiente** e **Firmware** foram experimentados no Eleva 300X (EU). A app não mostra **Vida útil do pré-filtro**, por isso não foi possível comparar.

- **Vida útil do pré-filtro** (Eleva): a percentagem que resta até o pré-filtro precisar de atenção, segundo o cálculo do VeSync.
- **Dias restantes do filtro** (Eleva): os dias de utilização que restam segundo a estimativa do VeSync. O número desce com a utilização, e não um por dia.
- **Luz ambiente** (Eleva, EverestAir e Vital): «Luz detetada» quando o purificador vê luz na divisão, «Sem luz» quando a divisão está às escuras. Se **Deteção de luz** estiver desativada, o valor é desconhecido, porque o purificador deixa de o atualizar. Uma alteração pode demorar alguns minutos a aparecer, e uma luz acesa só durante alguns minutos pode não ser notada. No EverestAir experimentado, este sensor indicou sempre «Luz detetada», mesmo às escuras: não confie nele nesse modelo.
- **Firmware**: avisa-o quando o VeSync oferece um firmware mais recente para o purificador. Se o purificador tiver dois firmwares, a versão do segundo aparece entre parênteses, como na app. Não instala nada: atualize o purificador na app VeSync. Depois disso, o aviso pode manter-se durante um dia, no máximo.

# Temporizador

🇬🇧 [English](timer.md) · 🇮🇹 [Italiano](timer.it.md) · 🇫🇷 [Français](timer.fr.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇳🇱 [Nederlands](timer.nl.md) · 🇵🇹 [Português](timer.pt.md)

El temporizador apaga el purificador. Funciona dentro del purificador, así que también actúa con Home Assistant apagado. Lo tienen los modelos Eleva, EverestAir, Vital y Vital Pet; solo se ha probado en el Eleva 300X (EU) y en el EverestAir `LAP-EL551S-AEUR`.

Haz clic en **Temporizador nativo** en la página del purificador para abrir la ventana del temporizador. Elige horas y minutos, o una de las cinco duraciones rápidas (30 min, 1 h, 2 h, 4 h, 8 h), y pulsa **Iniciar**. Las duraciones rápidas solo rellenan el tiempo. **Detener temporizador** lo cancela. Para cambiar un temporizador en marcha, detenlo e inicia otro. El purificador debe estar encendido.

- La ventana hace la cuenta atrás segundo a segundo. **Fin del temporizador nativo** muestra a qué hora se apagará el purificador. **Tiempo restante del temporizador nativo** indica los segundos que faltan, según la última lectura del purificador, para usarlos en automatizaciones.
- En una automatización, usa `number.set_value` en la entidad del temporizador: con **1–1439** minutos se inicia, con 0 se cancela. Mientras hay un temporizador en marcha, no se acepta otro: envía antes 0.
- **Si se va la luz, el temporizador se pierde.** Cuando vuelve la corriente, el purificador se queda apagado. Probado en el Eleva 300X (EU) y en el EverestAir.
- Si la ventana no se abre, actualiza la página (Ctrl+F5). El control numérico normal de Home Assistant sigue funcionando.
- Después de pulsar **Iniciar** o **Detener temporizador**, la ventana puede mostrar «Esperando confirmación…». Si indica «No se ha confirmado el temporizador», mira la app VeSync antes de volver a intentarlo: puede que el purificador haya recibido el comando. Una notificación avisa también de que no se ha confirmado, incluso si el temporizador lo inició una automatización.

En **EverestAir, Vital y Vital Pet**, el tiempo restante procede del estado normal del purificador, que puede tener varios minutos de antigüedad. Por eso:

- un temporizador iniciado en la app aparece en Home Assistant al cabo de unos 3 minutos, a veces más, y su duración total es el primer tiempo restante visto;
- un temporizador muy corto (de 1 a 3 minutos) puede terminar antes de que Home Assistant llegue a verlo;
- un temporizador iniciado desde Home Assistant puede desaparecer si la nube no lo ha mostrado al terminar el plazo de confirmación. En el purificador sigue en marcha, y vuelve a aparecer cuando la nube lo muestra;
- un temporizador iniciado en la app solo se puede cancelar si el purificador indica exactamente un temporizador de apagado. Si no, no se cancela nada y un mensaje te remite a la app.
- si el inicio del temporizador falla justo después de encender el purificador, espera unos segundos y vuelve a intentarlo: no se ha iniciado nada.

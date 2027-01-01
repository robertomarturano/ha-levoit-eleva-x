# Soporte, descubrimiento y mapeo de funciones

🇬🇧 [English](support.md) · 🇮🇹 [Italiano](support.it.md) · 🇫🇷 [Français](support.fr.md) · 🇩🇪 [Deutsch](support.de.md) · 🇳🇱 [Nederlands](support.nl.md) · 🇵🇹 [Português](support.pt.md)

## Modo de soporte

Registra cómo responde la nube de VeSync, para encontrar la causa de un problema. No envía comandos al purificador.

1. Abre Configurar → **Soporte y descubrimiento** y activa **Modo de soporte**.
2. Elige al cabo de cuántos minutos se desactiva solo: 60–240, 60 de forma predeterminada. Al guardar, la integración se recarga. Para registrar durante más tiempo, desactiva el modo y vuelve a activarlo: si cambias los minutos mientras está activo, la hora de fin no se mueve.
3. Haz una vez lo que no funciona.
4. Abre el menú de tres puntos de la entrada de la integración y elige **Descargar diagnósticos**. Lee el archivo antes de compartirlo.
5. Desactiva el modo. El informe se conserva: puedes descargarlo también cuando el modo ya ha terminado, hasta que inicies otro.

**Atención:** VeSync limita las solicitudes de cada cuenta. Con un Eleva, una sesión de soporte o de descubrimiento hace unas 360 solicitudes por hora, en lugar de unas 180. Cada Eleva más añade unas 240, y cada purificador de otro tipo, unas 120. En una prueba, el límite se alcanzó al cabo de unos 36 minutos y la app VeSync mostró «demasiados intentos» durante aproximadamente 1 h 40 min. Haz sesiones cortas y usa la app lo menos posible mientras tanto.

## Modo de descubrimiento y purificadores desconocidos

El **Modo de descubrimiento** está en la misma página y funciona como el modo de soporte. Además, registra qué valores de la nube cambian cuando modificas algo en la app. Mientras está activo, cada purificador tiene una lista, **Descubrimiento: cambio hecho en la app**, y un botón, **Descubrimiento: marcar el cambio**: cambia algo en la app, elige qué has cambiado y pulsa el botón. La integración observa durante 5 minutos. No se envía nada al purificador.

**Purificadores desconocidos.** Un purificador Levoit que no está en la tabla aparece solo con sensores, para los valores que comunica realmente, y sin controles. Un aviso de reparación te lo indica. Para ayudar a añadirlo, usa el modo de descubrimiento y envía el archivo de diagnóstico. También puedes probar el [mapeo de funciones](#mapeo-de-funciones).

## Mapeo de funciones

El mapeo enseña a la integración una función de la app que no tiene control en Home Assistant. Cambias la función en la app; la integración ve qué ha cambiado y, con tu consentimiento, prueba unos pocos comandos. Cuando uno funciona, en la página del purificador queda un interruptor o una lista para esa función.

Para empezar, desactiva los modos de soporte y de descubrimiento, abre Configurar → **Mapear una función (guiado)**, marca la función y la casilla de consentimiento, y pulsa «Enviar». Durante la sesión, la página del purificador muestra **Función que mapear**, **Estado del mapeo** (te dice qué hacer en cada momento) y los botones **Iniciar mapeo**, **Sí, probar desde HA**, **Es la función correcta**, **No es la función correcta** y **Cancelar mapeo**. Desaparecen cuando termina la sesión. Si no haces nada durante 10 minutos, la sesión termina sola.

- **Hasta ahora solo se ha mapeado una función en un purificador real**: Arranque adaptativo, en un Eleva 300X.
- Sirve para los modelos Eleva, los Vital Pet y los purificadores desconocidos. Las funciones que ya tienen su propia entidad no se ofrecen.
- **Si escribes tú el nombre de una función, elige uno neutro**, como «Luz nocturna». El nombre aparece en el registro del mapeo, y el registro está pensado para compartirse: no uses nombres de personas, habitaciones o redes. Lee el registro antes de compartirlo.
- Mientras trabaja, la integración lee la nube unas 4 veces por minuto, durante un máximo de 35 minutos por función. El límite de solicitudes de VeSync también se aplica aquí: no mapees durante mucho tiempo seguido. Si VeSync responde que hay demasiadas solicitudes, la sesión se detiene en el acto.
- Si mientras tanto caduca el acceso a VeSync, la sesión se detiene y una notificación lo indica. Iníciala de nuevo.
- Si una sesión termina con un ajuste todavía cambiado, una notificación indica los valores que debes restablecer en la app.

**Mapeos que ya tienes:** un mapeo confirmado conserva su entidad. Hay una excepción: un mapeo de la pantalla, de su bloqueo, de la detección de luz o de «Silenciar audio», en un modelo que ahora tiene su propia entidad para esa función. Ya no funciona y su antigua entidad queda como no disponible: elimínala a mano. Si habías mapeado la franja silenciosa como interruptor, el interruptor se conserva y no se añade la nueva lista **Franja silenciosa**.

**Guía paso a paso**, con imágenes, en siete idiomas: [mapeo de funciones guiado](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=es).

# Problemas, privacidad y eliminación

🇬🇧 [English](problems.md) · 🇮🇹 [Italiano](problems.it.md) · 🇫🇷 [Français](problems.fr.md) · 🇩🇪 [Deutsch](problems.de.md) · 🇳🇱 [Nederlands](problems.nl.md) · 🇵🇹 [Português](problems.pt.md)

- **Un control vuelve a su valor anterior.** La nube no ha confirmado el cambio dentro del plazo. Home Assistant te avisa con una notificación. Mira la app o el purificador antes de volver a intentarlo, y consulta [Plazo de confirmación](settings.es.md#actualizaciones-y-plazo-de-confirmación).
- **Activar pantalla no se puede usar.** Desactiva la detección de luz y espera unos minutos a que la nube lo confirme. (VeSync responde con el error 11017000 si se cambia la pantalla con la detección de luz activada.) En el Eleva tampoco está disponible en Sueño: elige otro modo.
- **«Esta función todavía no se ha probado en tu modelo».** Consulta [Funciones todavía sin probar en tu modelo](compatibility.es.md#funciones-todavía-sin-probar-en-tu-modelo).
- **«El comando ha fallado o el purificador no está disponible».** El comando puede haber llegado o no. Mira el purificador o la app, comprueba que está encendido y conectado, espera un minuto y vuelve a intentarlo una sola vez.
- **Ninguna entidad está disponible.** Comprueba en la app VeSync que el purificador está conectado. Si Home Assistant arranca cuando internet o VeSync no están accesibles, la integración espera y se conecta sola; la contraseña sigue siendo correcta.
- **El purificador está apagado después de un corte de luz.** Cuando vuelve la corriente, el Eleva 300X (EU) y el EverestAir se quedan apagados y el temporizador en curso se pierde. En el Eleva, «Silenciar audio» se queda como estaba. El EverestAir vuelve a activar la pantalla y, al encenderlo, abre la salida del aire a 75°, aunque hubieras elegido otra cosa. Los demás modelos no se han probado.
- **Un purificador que quitaste de la cuenta de VeSync sigue en Home Assistant.** Sus entidades no están disponibles. Abre la página del dispositivo y elimínalo desde el menú. Home Assistant no lo permite mientras el purificador siga en la cuenta, aunque esté desconectado. Si lo registras de nuevo, vuelve solo.
- **La app VeSync dice «demasiados intentos», o todas las entidades han dejado de estar disponibles durante el soporte, el descubrimiento o el mapeo.** Desactiva los modos de soporte y de descubrimiento, detén el mapeo si está en curso y no uses la app durante un rato. La integración vuelve a intentarlo sola: no la recargues ni inicies sesión de nuevo.

**Privacidad.** Comparte solo los archivos de diagnóstico, y léelos antes. No compartas nunca contraseñas, tokens de acceso ni identificadores de la cuenta o de los dispositivos.

**Eliminación.** Elimina la entrada Levoit Eleva X en Configuración → Dispositivos y servicios, elimina la carpeta `/config/custom_components/levoit_eleva_x` y reinicia Home Assistant. El purificador sigue en tu cuenta de VeSync. Para volver a una versión anterior, restaura la carpeta que guardaste y reinicia.

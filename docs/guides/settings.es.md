# Ajustes

🇬🇧 [English](settings.md) · 🇮🇹 [Italiano](settings.it.md) · 🇫🇷 [Français](settings.fr.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇳🇱 [Nederlands](settings.nl.md) · 🇵🇹 [Português](settings.pt.md)

Abre Configuración → Dispositivos y servicios → Levoit Eleva X → Configurar. Cada página tiene el botón **Menú principal**: vuelve atrás sin guardar esa página.

Hay siete páginas:

- **Registro en la nube**: para volver a iniciar sesión en VeSync ([Cuenta de VeSync](#cuenta-de-vesync)).
- **Confirmación de la nube**: cuánto tiempo espera Home Assistant a la nube.
- **Velocidades para Alexa**: para decir 1, 2, 3 en lugar de un porcentaje.
- **Idioma**: el idioma de los nombres, los modos y los mensajes ([cómo se hace](automations.es.md)).
- **Nuevas versiones**: un aviso cuando hay una ([cómo](#nuevas-versiones-de-la-integración)).
- **Soporte y descubrimiento**: para registrar lo que ocurre y encontrar un problema.
- **Mapear una función (guiado)**: para añadir una función de la app ([cómo se hace](support.es.md#mapeo-de-funciones)).

## Actualizaciones y plazo de confirmación

Abre Configurar → **Confirmación de la nube**. Solo hay un valor que elegir, el plazo de confirmación:

- **Cada 120 segundos** se lee el estado completo de cada purificador. Este tiempo lo fija la integración y no se puede cambiar.
- En el **Eleva**, el estado de encendido o apagado, el modo, la velocidad, los valores PM y el índice de calidad del aire se leen además cada 30 segundos. Un cambio hecho en la app se ve en unos 30 segundos. Los demás ajustes y los filtros se actualizan en unos 120 segundos, más el retraso de la nube.
- **Una vez al día** la integración pregunta a VeSync si hay un firmware más reciente, con una sola solicitud para todos los purificadores. La primera se envía cinco minutos después del inicio.
- **Plazo de confirmación de comandos (segundos, 150–600)**: 240 de forma predeterminada. Cuánto tiempo sigue mostrando Home Assistant lo que has pedido mientras la nube se pone al día. Si el plazo termina antes, vuelves a ver el valor de la nube. Una notificación indica a qué controles afecta y desaparece sola si el cambio aparece más tarde. Si cambias un control y lo devuelves a su valor antes de que la nube haya mostrado el primer cambio, espera a que termine el plazo: hasta entonces Home Assistant puede no mostrar un cambio hecho en la app y, en el Eleva, **Activar pantalla** puede seguir sin estar disponible durante un rato aunque ya hayas desactivado la detección de luz.

**Mantén el plazo más largo que el retraso de tu nube.** En el EverestAir, la nube tardó hasta 185 segundos en mostrar un cambio. Con un plazo de 150 segundos, el modo antiguo puede volver a aparecer en Home Assistant durante un rato aunque el purificador ya haya cambiado. Deja 240 o elige un valor más alto.

Si la nube tiene un problema breve, los últimos valores se conservan hasta 90 segundos. Después, las entidades dejan de estar disponibles hasta la siguiente lectura correcta. Si VeSync responde que hay demasiadas solicitudes, dejan de estar disponibles en el acto: la integración espera 1 minuto, luego cada vez más, hasta 15 minutos, y vuelve a intentarlo sola.

## Nuevas versiones de la integración

Abre Configurar → **Nuevas versiones**. **Comprobar actualizaciones automáticamente** está activada al principio. Una vez al día, Home Assistant pregunta a GitHub si hay una versión nueva y la entidad **Actualización de Levoit Eleva X** lo indica: también aparece en Configuración → Sistema → Actualizaciones, entre las que no se pueden instalar desde allí. No se descarga nada: para actualizar, sigue los pasos del [README](../../README.es.md#actualizar).

Es para quienes han copiado los archivos a mano. Si usas el Marketplace o HACS, ya te avisan ellos y esta entidad no existe. La primera comprobación llega cinco minutos después del inicio. Si GitHub no responde, no pasa nada y Home Assistant lo intenta de nuevo al día siguiente.

## Acceso caducado

De vez en cuando VeSync hace caducar el acceso. La integración vuelve a acceder por sí sola. Si ocurre justo cuando usas el temporizador, «Silenciar audio», el ángulo de salida del aire, ECO, una función adicional del Eleva, una función mapeada o cualquier control de un Vital Pet, el comando no se repite y Home Assistant muestra: «El acceso a VeSync había caducado y el comando no se ha ejecutado. Inténtalo de nuevo.» Envía el comando otra vez. No tienes que introducir la contraseña. Home Assistant solo te pide que inicies sesión de nuevo si VeSync rechaza el nuevo acceso.

## Cuenta de VeSync

En la app VeSync, la integración aparece como un dispositivo llamado `HA-` seguido del nombre del administrador de Home Assistant. Para volver a iniciar sesión, pulsa el botón **Volver a autenticarse en la nube**, o abre Configurar → **Registro en la nube**, marca **Volver a registrarse en la nube ahora** y pulsa «Enviar». El botón pertenece a la cuenta: está entre las entidades de la integración, no en la página del purificador. Iniciar sesión de nuevo no quita las entradas antiguas de la lista de VeSync. La contraseña se queda en la entrada de configuración de Home Assistant.

**¿Has cambiado el correo, la contraseña o el país?** En Configuración → Dispositivos y servicios → Levoit Eleva X, abre el menú de tres puntos de la entrada (se llama **VeSync Cloud**) y elige **Reconfigurar**. Debe ser la misma cuenta de VeSync. Las entidades, los nombres, el historial y los ajustes se conservan. Para otra cuenta, añade una entrada nueva.

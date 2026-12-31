# Controles

🇬🇧 [English](controls.md) · 🇮🇹 [Italiano](controls.it.md) · 🇫🇷 [Français](controls.fr.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇳🇱 [Nederlands](controls.nl.md) · 🇵🇹 [Português](controls.pt.md)

Después de un comando, la nube puede tardar unos minutos en mostrar el nuevo estado. Mientras tanto, el control se ve como siempre y muestra lo que has pedido ([Plazo de confirmación](settings.es.md#actualizaciones-y-plazo-de-confirmación)). La integración no repite un comando por sí sola, con una excepción: si el acceso a VeSync había caducado, vuelve a acceder y envía el comando una vez más. Los comandos que nunca se repiten están en [Acceso caducado](settings.es.md#acceso-caducado).

## Velocidad y modo

- Si eliges una velocidad, el purificador pasa a **Manual**. En el Eleva, si eliges una velocidad o un modo con el purificador apagado, también se enciende.
- **Velocidades y Turbo**: en el Eleva y en el EverestAir el control deslizante tiene las velocidades 1, 2 y 3 (33, 66 y 100 %), como en la app. Turbo es un modo, más fuerte que la velocidad 3, y no muestra porcentaje; en el Eleva el sensor «Velocidad actual del ventilador» indica entonces 4. «Reducir velocidad del ventilador» desde Turbo pasa a la velocidad 3. Mientras no se conoce la velocidad, por ejemplo durante unos minutos después de elegir Automático o Sueño, «Reducir velocidad del ventilador» apaga el purificador. Hasta la versión 0.9.0, el 100 % en el Eleva era Turbo: una automatización que lo usaba para Turbo debe elegir ahora el modo `turbo`.
- En los modelos de cuatro velocidades, el control deslizante tiene 25, 50, 75 y 100 %. En Turbo, «Aumentar velocidad del ventilador» no hace nada.
- **ECO** (solo EverestAir) es Automático con el perfil de ahorro de energía de la app. Se elige en la lista de modos del ventilador. Si se rechaza ECO, el purificador puede quedarse en Automático. Si después eliges **Automático**, sales de ECO. Si elegiste otro perfil en la app, no se toca. Probado en el EverestAir `LAP-EL551S-AEUR`.
- **Mascotas** (Vital) y los tres modos de escudo antiolores (Vital Pet, Vital Pet Pro) son los de la app. La limpieza automática de los Vital Pet no está disponible. Sin probar en un purificador.
- El Eleva tiene además dos sensores. **Modo actual** muestra Apagado, Manual, Automático, Sueño o Turbo. **Velocidad actual del ventilador** es la velocidad a la que gira realmente el ventilador: de 1 a 3, y 4 en Turbo; con el purificador apagado es 0 o desconocida.

## Ángulo de salida del aire (EverestAir)

Elige 45°, 60°, 75° o 90°. El purificador debe estar encendido: Home Assistant no lo enciende por ti y te lo indica. 45° y 90° se han probado en el EverestAir `LAP-EL551S-AEUR`.

## Pantalla y detección de luz

Con **Detección de luz** activada, es el purificador quien decide sobre la pantalla. Por eso **Activar pantalla** no se puede usar hasta que la detección de luz esté desactivada. En el Eleva, el control no está disponible hasta que la nube lo confirme; en el EverestAir y el Vital, el comando se rechaza con un mensaje. En Sueño, la pantalla del Eleva no se puede cambiar en ningún caso, igual que en la app. La integración no desactiva la detección de luz por ti. **Bloqueo de pantalla** bloquea los botones del purificador.

En los Vital Pet, la pantalla y el bloqueo se envían junto con otros ajustes, copiados del último estado. Si el purificador no los ha comunicado, no se envía nada y un mensaje lo indica. Vuelve a intentarlo tras la próxima actualización.

## Silenciar audio

Cuando está activado, el purificador no emite sonidos. El purificador debe estar ya encendido. Durante unos minutos después de un cambio, hasta que la nube lo confirme, el cambio contrario se rechaza con un mensaje. No todos los Eleva tienen este control: consulta la [tabla](compatibility.es.md#modelos-y-funciones).

## Luz nocturna (Core 200S)

La pequeña luz del purificador: encendida, atenuada o apagada. No se ha probado en un purificador.

## Funciones adicionales del Eleva

Estas seis funciones de la app ya no necesitan el mapeo: están en la página del purificador, entre las entidades de configuración. **En el 300X (EU) se han probado las seis desde Home Assistant**, Arranque adaptativo con el interruptor creado por el mapeo; la opción **Programada** de la franja silenciosa no se ha probado.

| Función | Qué puedes elegir |
| --- | --- |
| **Perfil automático** | Confort diario, Purificación dirigida, Cuidado avanzado |
| **Arranque adaptativo** | activado / desactivado |
| **Manual dinámico** | activado / desactivado |
| **Sueño dinámico** | activado / desactivado |
| **Anillo luminoso** (no en `LAP-C342S-WUSR`) | Brillante, Atenuado |
| **Franja silenciosa** | Desactivada, Según la luz, Programada |

- **Las horas de inicio y fin de la franja silenciosa se configuran en la app VeSync.** Home Assistant no las muestra y las devuelve sin cambios. Si el purificador no comunica horas válidas, **Programada** se rechaza y un mensaje te pide configurarlas en la app. También **Desactivada** puede rechazarse, cuando la franja configurada en la app es programada pero no tiene horas válidas.
- El perfil y los tres interruptores van juntos. Antes de un cambio, la integración vuelve a leer el purificador y devuelve los demás valores tal como están. Si falta alguno, no se envía nada y un mensaje lo indica.
- Después de un cambio en la app, espera unos minutos antes de cambiar una de estas funciones desde Home Assistant: la nube puede mostrar todavía los valores antiguos.
- **El perfil automático solo se puede cambiar con el purificador encendido en Automático.** En los demás modos y con el purificador apagado no está disponible: una automatización debe elegir antes Automático.
- **«Manual dinámico» solo se puede cambiar con el purificador encendido en Manual (no en Turbo), y «Sueño dinámico» solo con el purificador encendido en Sueño.** En los demás casos no están disponibles: una automatización tiene que elegir antes el modo. El ajuste se queda como estaba.
- **En Sueño no se pueden cambiar el anillo luminoso, la pantalla ni «Silenciar audio» del Eleva**, igual que en la app VeSync: los tres controles no están disponibles hasta que elijas otro modo.
- Si ya habías mapeado una de estas funciones, tu entidad se conserva, con su nombre y su historial, y no se añade la nueva.

## Mediciones

Los sensores PM se expresan en µg/m³. **Índice de calidad del aire del dispositivo** (Eleva) es el número que da el purificador. **Nivel de calidad del aire** es su valoración: en el Eleva, con palabras (Óptima, Aceptable, Mala, Muy mala); en los demás modelos, con un número de 1 (la mejor) a 4 (la peor). Un valor que falta o es imposible se muestra como desconocido, nunca como un número inventado. Los sensores de los filtros indican el porcentaje que queda: **Vida útil del filtro HEPA** y **Vida útil del filtro de carbón** en el Eleva, **Vida útil del filtro** en los demás modelos. Cada modelo tiene solo los sensores de los valores que comunica.

Cada valor PM tiene además un sensor que lo describe con palabras: **PM 1.0 · Calidad**, **PM 2.5 · Calidad** y **PM 10 · Calidad**. Siguen las franjas de abajo, que se eligieron para esta integración y no son un índice oficial de calidad del aire.

| PM | Excelente | Aceptable | Mala | Muy mala |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Prefiltro, luz y firmware

Estos sensores solo aparecen si el purificador o VeSync comunica el valor. **Días restantes del filtro**, **Luz ambiental** y **Firmware** se han probado en el Eleva 300X (EU). La app no muestra **Vida útil del prefiltro**, así que no se ha podido comparar.

- **Vida útil del prefiltro** (Eleva): el porcentaje que queda antes de que el prefiltro necesite atención, según el cálculo de VeSync.
- **Días restantes del filtro** (Eleva): los días de uso que quedan según la estimación de VeSync. El número baja con el uso, no uno cada día.
- **Luz ambiental** (Eleva, EverestAir y Vital): «Luz detectada» cuando el purificador ve luz en la habitación y «Sin luz» cuando la habitación está a oscuras. Si **Detección de luz** está desactivada, el valor es desconocido, porque el purificador deja de actualizarlo. Un cambio puede tardar unos minutos en verse, y una luz encendida solo unos minutos puede pasar inadvertida. En el EverestAir probado, este sensor siempre ha indicado «Luz detectada», incluso a oscuras: no te fíes de él en ese modelo.
- **Firmware**: te avisa cuando VeSync ofrece un firmware más reciente para el purificador. Si el purificador tiene dos firmwares, la versión del segundo aparece entre paréntesis, como en la app. No instala nada: actualiza el purificador en la app VeSync. Después, el aviso puede seguir ahí hasta un día.

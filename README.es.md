# Levoit Eleva X

Integración de Home Assistant para los purificadores de aire Levoit, que se controlan a través de la nube de VeSync.

🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md) · 🇳🇱 [Nederlands](README.nl.md) · 🇵🇹 [Português](README.pt.md)

> Probada con purificadores reales: **Eleva 300X** `LAP-C341S-WEU` y **EverestAir** `LAP-EL551S-AEUR`. Para los demás modelos, consulta [Purificadores compatibles](docs/guides/compatibility.es.md). Home Assistant 2026.7.0 o posterior.

## Qué ofrece

- **Ventilador**: encendido y apagado, velocidades y modos de tu modelo.
- **Mediciones**: PM 1.0, PM 2.5, PM 10, calidad del aire y vida útil de los filtros.
- **Ajustes**: pantalla, bloqueo de pantalla, detección de luz, silenciar audio, ángulo de salida del aire y las funciones adicionales del Eleva.
- **Temporizador** del propio purificador: funciona aunque Home Assistant esté apagado.
- **Mapeo de funciones**: añade una función de la app que la integración todavía no conoce.

Lo que ves depende de las funciones de tu modelo: están en la [tabla de modelos](docs/guides/compatibility.es.md).

## Qué puedes hacer con ella

- Hacer que el purificador vaya más rápido cuando el aire es malo, y en silencio por la noche.
- Apagarlo al cabo de un tiempo, también cuando Home Assistant está apagado.
- Seguir en el tiempo los valores PM y la calidad del aire, y comparar habitaciones.
- Recibir un aviso antes de que se agote un filtro.
- Usar un solo panel, y un solo asistente de voz, para el purificador y el resto de la casa.

Hay automatizaciones listas en [Ejemplos de automatizaciones](docs/guides/automations.es.md#ejemplos-de-automatizaciones).

## Instalar y actualizar

Necesitas Home Assistant 2026.7.0 o posterior, conexión a internet y un purificador ya añadido a la app VeSync, con una cuenta de correo y contraseña. Antes de empezar, busca el código exacto de tu purificador en la [tabla de modelos](docs/guides/compatibility.es.md#modelos-y-funciones).

### 1. Descargar la integración

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 o posterior, con el Marketplace:**

1. Pulsa el botón de arriba y confirma. O abre Configuración → Marketplace → **Añadir desde enlace** e introduce `https://github.com/robertomarturano/ha-levoit-eleva-x`. Home Assistant puede pedirte que conectes una cuenta de GitHub.
2. Abre **Levoit Eleva X** y pulsa **Instalar**. La primera vez, Home Assistant te pide que aceptes un aviso sobre los riesgos de los proyectos de la comunidad.
3. Reinicia Home Assistant.

**Home Assistant de la 2026.7 a la 2026.10, con HACS ya instalado:**

Usa el mismo botón o añade `https://github.com/robertomarturano/ha-levoit-eleva-x` en HACS como repositorio personalizado de tipo integración. Después descarga **Levoit Eleva X** y reinicia Home Assistant.

**A mano, sin el Marketplace ni HACS:**

1. Descarga `levoit_eleva_x-X.Y.Z-install.zip` de la [última versión](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Haz una copia de la carpeta `/config/custom_components/levoit_eleva_x`, si ya existe.
3. Extrae el ZIP de modo que exista `/config/custom_components/levoit_eleva_x/manifest.json`.
4. Reinicia Home Assistant y actualiza la página del navegador (Ctrl+F5).

### 2. Conectar la cuenta de VeSync

Abre Configuración → Dispositivos y servicios → **Añadir integración**, elige **Levoit Eleva X** e introduce estos tres valores:

- **Dirección de correo electrónico**: la dirección de tu cuenta de VeSync.
- **Contraseña**: la contraseña de la misma cuenta.
- **País**: el país elegido en la cuenta de VeSync. Se propone el configurado en Home Assistant. Decide qué servidor de VeSync se usa.

Tus purificadores aparecen con sus entidades. Cuáles ves y para qué sirven se explica en [Controles](docs/guides/controls.es.md). Si algo no está disponible, consulta [Problemas](docs/guides/problems.es.md).

Si el formulario muestra un error:

- **«Error de autenticación»**: comprueba la dirección y la contraseña iniciando sesión en la app VeSync. La verificación en dos pasos no es compatible: si está activada en tu cuenta de VeSync, desactívala.
- **«No se puede conectar con VeSync o se ha alcanzado el límite de solicitudes de la nube»**: puede que la contraseña sea correcta. Espera unos minutos y vuelve a intentarlo.
- **«No se ha encontrado ningún purificador Levoit compatible»**: comprueba el país, y que el purificador esté en esta cuenta y en la [tabla](docs/guides/compatibility.es.md#modelos-y-funciones).

Home Assistant también puede encontrar el purificador por sí mismo, cuando entra en la misma red con un nombre que empieza por `levoit-`. La integración aparece entonces entre las descubiertas; los tres valores se introducen igualmente. Todavía no se ha probado.

### Actualizar

- **Con el Marketplace o HACS:** la actualización aparece en Configuración. Instálala y reinicia Home Assistant.
- **A mano:** repite los pasos con el nuevo archivo ZIP. En ambos casos lee antes el [registro de cambios](CHANGELOG.md).

**Por qué una cuenta de GitHub:** esta integración se añade desde su dirección, así que Home Assistant pregunta a GitHub si hay una versión nueva. Conectas tu cuenta gratuita una sola vez y Home Assistant solo lee información pública. Si la desconectas, la integración sigue funcionando, pero dejas de recibir los avisos de actualización. Con el archivo ZIP no hace falta una cuenta: la propia integración busca una versión nueva una vez al día ([cómo](docs/guides/settings.es.md#nuevas-versiones-de-la-integración)).

Al actualizar, conserva la entrada que ya tienes: los nombres, los ID de entidad y los ajustes se mantienen. Si añades un purificador nuevo a la app VeSync, aparece solo en Home Assistant, normalmente en menos de un minuto.

### Volver a una versión anterior

- **Con el Marketplace:** abre **Levoit Eleva X**, elige **Instalar otra versión** en el menú y reinicia Home Assistant.
- **A mano:** restaura la carpeta que guardaste y reinicia Home Assistant.

### Eliminar

1. Elimina la entrada **Levoit Eleva X** en Configuración → Dispositivos y servicios.
2. Pulsa **Desinstalar** en el Marketplace, quítala de HACS o elimina la carpeta `/config/custom_components/levoit_eleva_x`.
3. Reinicia Home Assistant. El purificador sigue en tu cuenta de VeSync.

## Limitaciones conocidas

- Funciona solo a través de internet: si la nube de VeSync o tu línea no funcionan, no hay control. No existe un control local.
- VeSync no publica una interfaz oficial para esto. Un cambio por su parte puede detener la integración.
- Un cambio puede tardar unos minutos en aparecer ([por qué](docs/guides/settings.es.md#actualizaciones-y-plazo-de-confirmación)).
- VeSync limita las solicitudes de cada cuenta; la app y la integración comparten el límite.
- Solo son compatibles los purificadores de aire. Los humidificadores, ventiladores, enchufes y otros productos VeSync se ignoran; puede que la integración oficial de VeSync los admita. Si usas las dos con la misma cuenta, cada purificador aparece dos veces y las solicitudes de ambas cuentan para el mismo límite. Deshabilitar un dispositivo en una de ellas no reduce las solicitudes de esa integración.
- Las horas de la franja silenciosa y la limpieza automática de los modelos Vital Pet solo están en la app.

## Documentación

Todas las páginas están en el [índice](docs/README.es.md): controles, temporizador, ajustes, Alexa, automatizaciones, mapeo de funciones, problemas y eliminación.

## Licencia

Uso gratuito con fines no comerciales, también para modificarla y compartirla, según la [PolyForm Noncommercial License 1.0.0](LICENSE). Para el uso comercial hace falta el permiso por escrito del autor, Roberto Marturano. La fuente de las banderas en `frontend/assets` tiene su propia licencia, la OFL.

## Agradecimientos

A los autores de [pyvesync](https://github.com/webdjoe/pyvesync) (licencia MIT), la biblioteca con la que esta integración se comunica con VeSync. Es un proyecto aparte: los problemas de esta integración se comunican aquí, no allí.

Proyecto independiente, no creado ni respaldado por Levoit o VeSync: consulta el [aviso legal](DISCLAIMER.md).

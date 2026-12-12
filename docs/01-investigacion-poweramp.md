# Investigación Poweramp — Fase 0

> Resultado de revisar el SDK oficial (`maxmpz/powerampapi`, build 1039 de Poweramp),
> el código de `PowerampAPI.java`, los readmes oficiales y el SDK de skins.
>
> **Alcance:** investigación documental. Lo marcado como *pendiente* requiere prueba en un
> dispositivo con Poweramp instalado.

---

## Resumen ejecutivo

1. **La API pública sí permite** detectar Poweramp, leer canción/estado, controlar reproducción,
   recibir eventos en segundo plano, consultar la biblioteca y abrir una pista concreta.
2. **No permite** acceder a los buffers de audio, reproducir dos pistas a la vez, ni controlar
   el crossfade interno de Poweramp. Tampoco ofrece una posición en milisegundos.
3. **La cola se puede leer, pero no modificar** mediante una API documentada.
4. Por tanto, el **Motor A (Poweramp)** puede implementar un Automix de *selección de pistas*
   y *saltos/transiciones discretas*, pero **no un beatmatch real**. El beatmatch pertenece al
   Motor B (motor de audio propio).
5. El **SDK de skins** es suficiente para un tema "liquid glass" real basado en el fondo de
   carátula difuminada de Poweramp, pero **no existe blur del wallpaper** desde una skin.

---

## Fuentes consultadas

| Fuente | Qué aporta |
|---|---|
| `poweramp_api_lib/readme.md` | API de intents, eventos, MediaSession, Content Provider |
| `poweramp_api_lib/src/.../PowerampAPI.java` | Comandos, extras, estados, URIs y bundles exactos |
| `poweramp_skin_sample/readme.md` | Formato de skins v3, opciones, verificación |
| `poweramp_skin_sdk/reference_resources/` | Atributos, estilos y drawables reales de Poweramp |
| `Poweramp-build-1039-resources.zip` | Recursos con los que se compila la skin |

Build de referencia: **1039**. El SDK usa `targetBuild` para evitar capas de compatibilidad.

---

## 1. Integración y control

### Detectar Poweramp

- Paquete estándar: `com.maxmpz.audioplayer`.
- Con `targetSdk 30+` hace falta declarar en el manifest:

```xml
<queries>
    <intent>
        <action android:name="com.maxmpz.audioplayer.API_COMMAND" />
    </intent>
</queries>
```

- También existen ediciones con paquete distinto. `PowerampAPIHelper.getPowerampPackageName()`
  resuelve el paquete real. Para una primera versión basta el paquete estándar + fallback por
  `queryIntentServices`.

### Enviar comandos

Acción: `com.maxmpz.audioplayer.API_COMMAND`
Extra: `cmd` (`int` o nombre del comando desde build 867).

Destinos:

| Destino | Componente | Nota |
|---|---|---|
| Receiver | `com.maxmpz.audioplayer.player.PowerampAPIReceiver` | **Preferido** desde build 855; evita límites de servicios en segundo plano |
| Activity | `com.maxmpz.audioplayer.PowerampAPIActivity` | Solo para lo que no puede ir por broadcast |
| Service | `com.maxmpz.audioplayer.player.PlayerService` | Legacy; sujeto a restricciones de background |

Comandos relevantes confirmados en `PowerampAPI.Commands`:

- `TOGGLE_PLAY_PAUSE` (1), `PAUSE` (2), `RESUME`/`PLAY` (3)
- `NEXT` (4), `PREVIOUS`/`PREV` (5) — con throttling de 200 ms
- `NEXT_IN_CAT` (6), `PREVIOUS_IN_CAT` (7)
- `STOP` (14), `SEEK` (15), `POS_SYNC` (16)
- `REPEAT` (8), `SHUFFLE` (9)
- `SEEK_JUMP_FORWARD` (22), `SEEK_JUMP_BACKWARD` (23)
- `OPEN_TO_PLAY`/`OPEN` (20) — abre una URI o una pista de una categoría de Poweramp
- `SET_RATING` (24), `LIKE`/`UNLIKE`, `SLEEP_TIMER`
- `SET_EQU_PRESET` (50), `SET_EQU_STRING` (51), etc.

**No existen comandos** para: añadir a la cola, reordenar la cola, precargar la siguiente pista,
configurar crossfade, ni ajustar volumen por pista.

### `OPEN_TO_PLAY` (importante)

Permite abrir una pista concreta de una lista de Poweramp:

```text
content://com.maxmpz.audioplayer.data/albums/12/files/345
content://com.maxmpz.audioplayer.data/queue
```

Extras:

- `paused: true` — abre sin reproducir.
- `pos: int` — posición inicial en **segundos**.

Limitación: abrir una pista **reemplaza la reproducción actual**. No hay dos decks: no se puede
preparar la siguiente canción mientras suena la actual. Además, en playlists/cola el `id` debe ser
`playlist_entries._id` / `queue._id`, no el id del archivo.

---

## 2. Observación de estado

| Evento | Tipo | Contenido |
|---|---|---|
| `STATUS_CHANGED` | Sticky | `state`, `paused`, `pos` (segundos, opcional), `ts`; desde 948 también todos los extras de pista |
| `STATUS_CHANGED_EXPLICIT` | Explícito | Igual, pero llega en segundo plano |
| `TRACK_CHANGED` | Sticky | Bundle `track`, `ts` |
| `TRACK_CHANGED_EXPLICIT` | Explícito | Igual, para segundo plano |
| `TRACK_POS_SYNC` | No sticky | `pos` en segundos; respuesta a `POS_SYNC` |
| `PLAYING_MODE_CHANGED` | Sticky | `repeat`, `shuffle` |
| `AA_CHANGED` | Sticky, deprecado | Carátula para API antigua |

Estados: `STATE_NO_STATE = -1`, `STATE_STOPPED = 0`, `STATE_PLAYING = 1`, `STATE_PAUSED = 2`.

Bundle de pista (`PowerampAPI.Track`): `id`, `realId`, `cat`, `catUri`, `isCue`, `fileType`,
`path`, `title`, `album`, `artist`, `dur`, `durMs`, `rating`, `pos`.

> **No incluye BPM, tonalidad, género, energía ni loudness.** Esos datos hay que analizarlos o
> consultarlos aparte.

### Restricciones de segundo plano (Android 8+)

- Los intents **sticky no llegan** a una app en background.
- Los `*_EXPLICIT` son intents explícitos y requieren receptores **declarados en el manifest**.
- Poweramp cachea la lista de apps a las que envía los explícitos. Se actualiza al arrancar
  Poweramp o al reanudar reproducción. Si instalamos la app mientras Poweramp ya está sonando,
  puede que no recibamos eventos hasta el siguiente ciclo pausa/reanudar.
- Para trabajo continuo: **Foreground Service** con notificación, o depender de los explícitos
  del manifest.

---

## 3. Posición de reproducción

- `STATUS_CHANGED.pos` y `TRACK_POS_SYNC.pos` son **segundos enteros** (no ms).
- Se puede pedir un refresco con el comando `POS_SYNC`.
- No hay un stream continuo de posición; hay que interpolar con tiempo transcurrido.
- Precisión real: suficiente para UI y para decidir "quedan ~15 s", **insuficiente para beatmatch**
  (un beat a 128 BPM dura ~469 ms).

**Conclusión:** para transiciones al beat se necesita el Motor B. Para el Motor A, planificar por
frases/segundos es viable con margen de error de ±1 s.

---

## 4. Biblioteca y Content Provider

Content Provider: `content://com.maxmpz.audioplayer.data/...`

Categorías consultables (documentadas):

- `files` (todas las pistas), `most_played`, `top_rated`, `recently_added`, `recently_played`, `long`
- `folders`, `folders_hier`
- `genres`, `years`, `artists`, `composers`, `albums`, `album_artists`
- `playlists`, `queue`, `streams`, `bookmarks`
- `search?flt=...`, `eq_presets`, `reverb_presets`

Parámetros soportados: `lim` (LIMIT), `shf` (shuffle).

En **Android 8+** se necesita permiso de datos de Poweramp:
`ACTION_ASK_FOR_DATA_PERMISSION` → el usuario concede acceso en Poweramp.

Advertencia oficial: escrituras imprecisas pueden **corromper la base de datos** de Poweramp.
La API documentada es de consulta. Modificar la cola por provider no es un camino soportado.

También existe `content://com.maxmpz.audioplayer.aa/` para carátulas, y URIs REST para imágenes de
entidades (álbum, artista, género...) desde build 817.

---

## 5. MediaSession / MediaBrowser

Desde build 817 Poweramp implementa `MediaSessionCompat` y `MediaBrowserServiceCompat`.

- `MediaSessionCompat`: soporta todo **excepto** `AddQueueItem` y `RemoveQueueItem`.
- `MediaBrowserCompat`: soporta todo, pero las listas resultantes están limitadas (hasta ~800
  elementos según el cliente).
- La sesión es una alternativa más estándar para play/pause/seek/next/prev, pero no añade cola
  editable ni mezcla.

Para nuestra app, los intents son más simples y no requieren mantener una conexión de browser.
MediaSession puede servir como capa de compatibilidad o para integración con asistentes.

---

## 6. Crossfade y transiciones

- Poweramp tiene sus propias opciones de crossfade/gapless en su configuración de audio.
- **No hay API documentada** para leerlas ni escribirlas.
- No hay forma de decirle a Poweramp "haz esta transición de 8 s con esta curva".
- `OPEN_TO_PLAY` no precarga: cambia la pista actual.
- La única transición "sin corte" disponible es la que Poweramp ya aplique por su cuenta
  (crossfade/gapless configurado por el usuario), fuera de nuestro control.

**Consecuencia para el producto:**

- Motor A: selección inteligente + cambio de pista + como mucho, transiciones discretas
  (fade-out/fade-in no disponibles; solo corte o lo que haga Poweramp).
- Motor B: crossfade real, beatmatch, EQ, efectos y control de la mezcla.

Esto no invalida el Automix: Spotify Automix también es selección + transición, pero aquí la
transición fina dependerá de Poweramp hasta la Fase 6.

---

## 7. Tabla de capacidades

### ✅ Confirmadas (documentadas y con API pública)

| Capacidad | Cómo |
|---|---|
| Detectar instalación | `queries` + package manager |
| Canción actual | `TRACK_CHANGED`, extras de `STATUS_CHANGED` (948+) |
| Estado play/pause/stop | `STATUS_CHANGED` (`state`, `paused`) |
| Play, pausa, stop, siguiente, anterior | `API_COMMAND` |
| Seek absoluto/relativo | `SEEK`, `SEEK_JUMP_*` |
| Repetir / aleatorio | `REPEAT`, `SHUFFLE`, `PLAYING_MODE_CHANGED` |
| Posición aproximada | `STATUS_CHANGED.pos`, `POS_SYNC` (segundos) |
| Eventos en background | `*_EXPLICIT` con receiver en manifest |
| Abrir una pista concreta | `OPEN_TO_PLAY` + URI de categoría |
| Abrir pausado en una posición | `OPEN_TO_PLAY` + `paused` + `pos` |
| Leer biblioteca y cola | Content Provider (con permiso de datos) |
| Carátulas | `content://com.maxmpz.audioplayer.aa/...` |
| Control estándar | MediaSessionCompat / MediaBrowserCompat |

### ⚠️ Posibles, con limitaciones

| Capacidad | Limitación |
|---|---|
| Posición precisa | Solo segundos enteros; hay que interpolar |
| Cambio de pista "programado" | Se ejecuta al recibir el comando; no hay scheduler interno |
| Segundo plano fiable | Requiere foreground service o receivers explícitos; caché de apps de Poweramp |
| Listas grandes vía MediaBrowser | Límite ~800 elementos |
| Cola actual | Solo lectura; no hay add/remove/reorder documentado |
| Transición fluida | Solo la que Poweramp ya tenga configurada |
| Iniciar pista concreta sin cortar | No: `OPEN_TO_PLAY` reemplaza la reproducción |

### 🔧 Requieren ingeniería adicional (fuera de la API pública)

| Capacidad | Camino |
|---|---|
| Beatmatching / sync de BPM | Motor B con dos decks y DSP propio |
| Crossfade con curva y duración | Motor B |
| EQ, filtros, efectos por deck | Motor B |
| Pitch shifting / time-stretch | Motor B (FFmpeg/Oboe/SoundTouch) |
| Análisis de BPM/key/energía | Módulo propio (Essentia u otro), no viene de Poweramp |
| Beat grid y frases | Análisis propio sobre el archivo |
| Escritura en la cola de Poweramp | No soportado; escribir en su BD es riesgoso |
| Sincronización fina con Poweramp | Imposible sin acceso a su reloj/posición en ms |

### ❌ No disponibles / tratar como imposibles

| Capacidad | Motivo |
|---|---|
| Acceder a buffers de audio de Poweramp | No hay API; `AudioPlaybackCapture` no sustituye los buffers originales |
| Reproducir dos pistas dentro de Poweramp | Poweramp es un reproductor de una pista |
| Precargar la siguiente pista | No hay API de preload/segundo deck |
| Controlar el crossfade interno | Sin API documentada |
| Volumen/EQ/efectos por pista | Sin API |
| Posición en milisegundos | Sin API |
| Modificar la cola de forma soportada | Sin API |

> **Regla del proyecto:** si una capacidad no está en "Confirmadas" o "Posibles con limitaciones",
> no se implementa como si existiera. La UI debe indicarlo.

---

## 8. Implicaciones para la arquitectura

1. `PowerampPlaybackEngine` es viable para:
   - leer estado y biblioteca,
   - elegir la siguiente pista,
   - abrirla en Poweramp,
   - reaccionar a cambios,
   - mantener una sesión y un historial.

2. `TransitionPlan` debe tener un **nivel de ejecución**:

```kotlin
enum class ExecutionCapability {
    FULL_DSP,          // Motor B
    NATIVE_CROSSFADE,  // Poweramp, si el usuario lo tiene activado (no controlable)
    CUT,               // cambio de pista
    UNAVAILABLE
}
```

3. El planner no debe prometer `BEATMATCH` cuando el motor activo es Poweramp.

4. El análisis musical (BPM/key/energía) es **imprescindible** y **no** lo proporciona Poweramp.

5. El MVP debe centrarse en:
   - selección inteligente,
   - cola propia (en nuestra BD),
   - ejecución pista a pista,
   - UI honesta sobre las transiciones.

---

## 9. POC pendiente en dispositivo

Checklist para cerrar la Fase 0:

- [ ] Instalar Poweramp y la app POC.
- [ ] Verificar recepción de `TRACK_CHANGED_EXPLICIT` con la app cerrada.
- [ ] Medir latencia real de `NEXT` y `OPEN_TO_PLAY`.
- [ ] Comprobar si `STATUS_CHANGED.pos` llega siempre y con qué frecuencia.
- [ ] Verificar `OPEN_TO_PLAY` con `paused=true` y `pos`.
- [ ] Consultar `queue` vía provider y comprobar columnas reales.
- [ ] Verificar el comportamiento con crossfade activado en Poweramp.
- [ ] Probar en Android 13/14/15/16: restricciones de FGS y battery optimization.
- [ ] Medir el desfase entre `pos` y la reproducción real.
- [ ] Documentar qué pasa al pausar/reanudar Poweramp desde otra app.

---

## 10. Hallazgos del SDK de skins (para el tema)

- Una skin v3 es un **APK Android normal** con:
  - `<meta-data android:name="com.maxmpz.PowerampSkins" android:resource="@xml/skins"/>`
  - `res/xml/skins.xml` con una o más skins y sus opciones.
  - Una `Activity` para aplicar la skin / abrir sus ajustes.
  - Estilos que **derivan** de estilos de Poweramp (`com.maxmpz.audioplayer:style/...`).
- **No se pueden reemplazar layouts** salvo merges concretos (`merge_*`). La personalización es
  vía estilos, colores, drawables, dimens y fuentes.
- El fondo del reproductor es la **carátula difuminada** (Milk) con parámetros `aaBlur*`.
- Para ver el wallpaper: `android:windowShowWallpaper=true` + `TopMilk` oculto. **No hay blur
  real del wallpaper** desde la skin.
- Opciones de skin: `option`, `radio`, `popup`, `multiSwitch`, `seekbar`, `seekbarOptions`,
  `category`, `page`, `msg`, `globalOption`.
- Los IDs de estilos deben mantenerse estables (`stable-ids.txt`) para no perder las preferencias
  del usuario.
- Build 1026+ introdujo verificación por firma: una skin no allowlisted se degrada
  (`[unverified]`, opciones no persistentes, deselección a las 48 h). Para desarrollo local sigue
  funcionando.
- `targetBuild` debe declararse (por ejemplo `1003`) para evitar capas de compatibilidad.

**Conclusión:** "liquid glass" es alcanzable como **cristal translúcido sobre la carátula
difuminada**, no como blur en vivo del sistema. Ver [`02-skin-liquid-glass.md`](02-skin-liquid-glass.md).

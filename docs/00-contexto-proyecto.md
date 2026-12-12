# Poweramp DJ Engine — Contexto del proyecto

> Documento de referencia. Describe la visión, la arquitectura y el roadmap acordados.
> El nombre "Poweramp DJ Engine" es provisional.

- **Estado:** Fase 0 (investigación y prueba de concepto) + trabajo paralelo en la skin Liquid Glass.
- **Prioridad absoluta:** validar la API pública de Poweramp antes de comprometer la arquitectura definitiva.
- **Repositorio de referencia:** <https://github.com/maxmpz/powerampapi>

---

## 1. Descripción general

Aplicación Android complementaria para Poweramp que transforma una biblioteca musical local en una experiencia similar a Spotify Automix, con capacidades adicionales inspiradas en software profesional de DJ.

El objetivo es un DJ automático inteligente capaz de seleccionar canciones, analizar sus características musicales y realizar transiciones fluidas considerando BPM, tonalidad, energía, género y estructura musical.

No es "otro reproductor musical". **Poweramp sigue siendo el reproductor principal**; nuestra aplicación actúa como una capa inteligente que controla y automatiza la reproducción.

La visión a largo plazo combina dos experiencias:

1. **Spotify Automix:** selección inteligente y transiciones automáticas.
2. **Software DJ profesional:** beatmatching, sincronización de BPM, mezcla armónica, ecualización, efectos y transiciones avanzadas.

Prioridades: funcionamiento local, privacidad y ausencia de dependencias de servidores externos.

---

## 2. Objetivos del producto

La aplicación debe poder:

- Detectar y consultar la biblioteca musical de Poweramp.
- Analizar automáticamente los archivos de audio.
- Detectar BPM.
- Detectar tonalidad musical.
- Calcular energía musical.
- Analizar loudness y características espectrales.
- Detectar intros, outros y posibles puntos de transición.
- Crear colas de reproducción inteligentes.
- Seleccionar canciones musicalmente compatibles.
- Evitar repeticiones frecuentes.
- Mantener continuidad energética.
- Planificar transiciones.
- Controlar Poweramp mediante su API oficial.
- Ejecutarse en segundo plano durante una sesión DJ.
- Permitir intervención manual del usuario.

Debe funcionar sin conexión a Internet después de instalarse y analizar la biblioteca.

---

## 3. Decisión arquitectónica principal

Separar completamente el motor inteligente del reproductor.

### POWERAMP

- Reproducción musical.
- Decodificación.
- Gestión de biblioteca.
- Salida de audio.
- Controles de reproducción.

### NUESTRA APLICACIÓN

- Análisis musical.
- Inteligencia de selección.
- Generación de colas.
- Planificación de transiciones.
- Gestión de sesiones DJ.
- Automatización.
- Interfaz especializada.

Se usará la API oficial siempre que sea posible.

> **Limitación clave:** la API pública permite operaciones de control y consulta, pero no expone de forma general los buffers internos de audio para mezclar dos pistas simultáneamente. No se debe asumir beatmatching profesional ni mezcla directa dentro del motor de Poweramp. Esta limitación se investiga en el primer prototipo.

---

## 4. Stack tecnológico propuesto

Aplicación Android nativa:

| Área | Tecnología |
|---|---|
| Lenguaje | Kotlin |
| UI | Jetpack Compose + Material 3 |
| Arquitectura | Clean Architecture + MVVM |
| Persistencia | Room / SQLite |
| Preferencias | DataStore |
| Concurrencia | Coroutines + Flow |
| Segundo plano | Foreground Service |
| Integración | Poweramp API |
| Evaluación multimedia | Media3 |
| Audio nativo (futuro) | Oboe |
| Decodificación / DSP (futuro) | FFmpeg |
| Análisis musical | Essentia |
| Prototipado de análisis | Librosa |
| Modelos locales (futuro) | ONNX Runtime |

No es necesario incorporar todas las dependencias desde el principio. Se integran solo cuando exista una necesidad concreta.

Documentación:

- <https://developer.android.com/develop/ui/compose>
- <https://developer.android.com/training/data-storage/room>
- <https://developer.android.com/media/media3>
- <https://github.com/google/oboe>
- <https://essentia.upf.edu/>
- <https://librosa.org/>
- <https://ffmpeg.org/>

---

## 5. Arquitectura modular

```text
poweramp-dj/
├── app/
│   ├── presentation/
│   │   ├── home/
│   │   ├── dj/
│   │   ├── library/
│   │   ├── queue/
│   │   └── settings/
│   └── service/
│       └── DjForegroundService
├── core/
│   ├── common/
│   ├── database/
│   ├── audio/
│   └── poweramp/
├── feature/
│   ├── music-analysis/
│   ├── track-selection/
│   ├── transition-engine/
│   └── session-manager/
└── data/
    ├── repository/
    ├── datasource/
    └── model/
```

Responsabilidades:

- **APP:** interfaz, ciclo de vida de las sesiones.
- **CORE:** componentes compartidos, base de datos, abstracciones de audio e integración con Poweramp.
- **MUSIC ANALYSIS:** análisis de archivos y generación de características.
- **TRACK SELECTION:** decide qué canción suena después.
- **TRANSITION ENGINE:** cálculo y planificación de transiciones.
- **SESSION MANAGER:** sesiones, estados, historial y recuperación.
- **DATA:** repositorios, fuentes de datos y modelos.

Mantener bajo acoplamiento entre módulos.

---

## 6. Integración con Poweramp

Investigar e implementar la API oficial.

Funciones de interés:

- `API_COMMAND` para enviar comandos.
- `STATUS_CHANGED` para observar estados.
- `TRACK_CHANGED` para detectar cambios de canción.
- `TRACK_CHANGED_EXPLICIT` para notificaciones explícitas.
- Content Provider para consultar información.
- APIs de playlists y cola, según lo expuesto.

El sistema debe poder:

1. Detectar si Poweramp está instalado.
2. Comprobar si está disponible.
3. Consultar la canción actual.
4. Consultar el estado de reproducción.
5. Detectar cambios de canción.
6. Controlar reproducción y pausa.
7. Consultar la posición de reproducción cuando sea posible.
8. Modificar o preparar la cola cuando la API lo permita.
9. Configurar las opciones de transición que Poweramp exponga.
10. Recuperarse ante cierres o interrupciones.

No depender de consultas constantes de posición. Priorizar eventos y usar polling solo cuando sea necesario.

Investigar también permisos de Android y restricciones de ejecución en segundo plano.

> Resultados de la investigación: ver [`01-investigacion-poweramp.md`](01-investigacion-poweramp.md).

---

## 7. Music Analysis Engine

Analiza canciones y guarda resultados para no procesar repetidamente los mismos archivos.

Características por canción:

- BPM.
- Musical Key.
- Energy.
- Loudness.
- Duration.
- Intro Position.
- Outro Position.
- Beat Grid.
- Género, cuando pueda obtenerse.
- Características espectrales.

Ejemplo ilustrativo:

```text
Track:
  BPM: 124
  Key: 8A
  Energy: 0.82
  Loudness: -8.5 LUFS
  Duration: 235 s
  Intro: 12 s
  Outro: 18 s
  Time Signature: 4/4
```

Essentia será la primera herramienta a evaluar. Librosa para prototipar y validar algoritmos.

El análisis debe ser incremental:

- Analizar cada archivo una sola vez.
- Identificar cambios por metadatos, URI y huella del archivo.
- Reanalizar solo cuando sea necesario.
- Ejecutar en segundo plano.
- Permitir consultar el progreso.

---

## 8. Track Selection Engine

Componente de inteligencia del proyecto. No selecciona solo por similitud de BPM.

Considera:

- Compatibilidad de BPM.
- Compatibilidad de tonalidad.
- Continuidad de energía.
- Compatibilidad de género.
- Variedad musical.
- Historial reciente.
- Evitar repeticiones.
- Preferencias del usuario.

Propuesta inicial:

```text
Score = w1*B + w2*K + w3*E + w4*G + w5*V

B = compatibilidad de BPM
K = compatibilidad tonal
E = continuidad energética
G = compatibilidad de género
V = variedad musical
```

Pesos iniciales:

| Factor | Peso |
|---|---|
| BPM | 25 % |
| Key | 25 % |
| Energy | 25 % |
| Género | 15 % |
| Variedad | 10 % |

Configurables. La selección no debe ser completamente determinista: usar aleatoriedad ponderada para no elegir siempre la mejor puntuación.

Debe considerar el contexto de la sesión:

- **Party:** energía elevada, transiciones dinámicas.
- **Chill:** continuidad energética, cambios graduales.

---

## 9. Transition Engine

Calcula cómo conectar dos canciones.

Tipos previstos:

- **Smooth:** crossfade gradual.
- **Beatmatch:** sincronización de BPM.
- **Harmonic:** transición compatible en tonalidad.
- **Bass Swap:** intercambio progresivo de graves.
- **Echo Out:** salida con eco.
- **Drop Mix:** entrada sincronizada con un drop.

Objeto `TransitionPlan`:

```kotlin
data class TransitionPlan(
    val outgoingTrackId: Long,
    val incomingTrackId: Long,
    val startPositionMs: Long,
    val durationMs: Long,
    val outgoingBpm: Float,
    val incomingBpm: Float,
    val speedRatio: Float,
    val transitionType: TransitionType
)
```

La planificación debe estar desacoplada de la ejecución para que el mismo algoritmo funcione con diferentes motores de reproducción.

---

## 10. Dos motores de reproducción

### MOTOR A — Poweramp Playback Engine (primera implementación)

- Controlar Poweramp mediante su API.
- Consultar información.
- Preparar colas.
- Ejecutar cambios de canción.
- Aprovechar las transiciones nativas disponibles.
- Automatizar sesiones.

Limitación: no asumir acceso a buffers internos ni mezcla simultánea.

### MOTOR B — Native DJ Playback Engine (futuro experimental)

- Decodificar dos archivos simultáneamente.
- Dos decks.
- Sincronizar BPM.
- Pitch shifting.
- Beatmatching.
- Mezcla PCM.
- EQ, filtros y efectos.
- Salida de audio de baja latencia.

Tecnologías a evaluar: Media3, FFmpeg, Oboe, AudioTrack, DSP en C++.

Este motor reproduce directamente el audio; no es una mezcla dentro de Poweramp.

No usar `AudioPlaybackCapture` como sustituto de los buffers originales de Poweramp.

---

## 11. Abstracción del motor

Interfaz común:

```kotlin
interface PlaybackEngine {
    suspend fun connect()
    suspend fun getCurrentTrack(): Track?
    suspend fun getPlaybackState(): PlaybackState
    suspend fun playNext()
    suspend fun seekTo(positionMs: Long)
    suspend fun setQueue(tracks: List<Track>)
    fun observePlayback(): Flow<PlaybackEvent>
}
```

Implementaciones:

- `PowerampPlaybackEngine`
- `NativeDjPlaybackEngine`

Las operaciones no soportadas por un motor deben comunicarse explícitamente. No simular capacidades inexistentes.

La interfaz podrá evolucionar para sincronización, volumen por deck y efectos.

---

## 12. Base de datos

Room / SQLite.

Entidades iniciales:

**TRACK**

- id
- uri
- title
- artist
- album
- duration
- fileHash

**TRACK_ANALYSIS**

- trackId
- bpm
- musicalKey
- energy
- loudness
- introPosition
- outroPosition
- beatGrid
- analyzedAt

**DJ_SESSION**

- id
- startedAt
- mode
- status

**SESSION_TRACK**

- sessionId
- trackId
- position
- transitionPlan

**DJ_SETTINGS**

- crossfadeDuration
- bpmTolerance
- energyPreference
- harmonicMixing
- transitionMode

`beatGrid` y puntos de transición pueden serializarse inicialmente.

Usar índices donde aporten valor y evitar relaciones innecesariamente complejas.

---

## 13. Interfaz de usuario

Diseño oscuro, moderno, inspirado en software profesional de DJ, optimizado para Android.

Pantallas principales:

**HOME**

- Canción actual.
- Botón de inicio DJ Mode.
- Biblioteca.
- Sesiones recientes.

**DJ MODE**

- Canción actual y siguiente.
- BPM de ambas.
- Tonalidad.
- Energía.
- Progreso.
- Tipo de transición.
- Controles manuales.

**QUEUE**

- Próximas canciones.
- Compatibilidad musical.
- Reordenar.
- Cambiar siguiente.
- Bloquear canciones.

**LIBRARY ANALYSIS**

- Biblioteca analizada.
- BPM, tonalidad, energía.
- Estado del análisis.
- Reanalizar.

Modos:

- **AUTO DJ:** selección y transición automáticas.
- **PARTY:** energía elevada.
- **CHILL:** transiciones suaves.
- **HARMONIC:** prioridad tonal.
- **MANUAL:** el usuario decide.

La interfaz debe mostrar claramente cuándo una función está disponible y cuándo está limitada por Poweramp.

---

## 14. Roadmap

### FASE 1 — Poweramp Integration

Demostrar que podemos controlar Poweramp de forma confiable.

- Crear proyecto Android.
- Integrar API oficial.
- Detectar reproducción.
- Obtener canción actual.
- Enviar comandos.
- Observar cambios de canción.
- Investigar posición.
- Investigar cola y playlists.
- Probar segundo plano.

**Entregable:** app Android que controla Poweramp y muestra información de reproducción.

### FASE 2 — Music Analyzer

- Leer biblioteca.
- Extraer metadatos.
- Calcular BPM, tonalidad, energía, loudness.
- Persistir resultados.
- Procesamiento incremental.

**Entregable:** biblioteca analizada y consultable.

### FASE 3 — Intelligent DJ

- Puntuación de compatibilidad.
- Selección de canciones.
- Evitar repeticiones.
- Variedad.
- Generar colas.
- Modos musicales.

**Entregable:** DJ automático capaz de crear sesiones.

### FASE 4 — Transition Planner

- Detectar intros, outros, frases.
- Calcular puntos de entrada y salida.
- Generar planes.
- Ejecutar transiciones compatibles con Poweramp.

**Entregable:** transiciones automatizadas.

### FASE 5 — DJ Interface

- Pantalla DJ.
- Visualización de canciones.
- BPM, tonalidad, progreso.
- Cola interactiva.
- Controles manuales.
- Configuración.

**Entregable:** aplicación funcional y utilizable.

### FASE 6 — Advanced Audio Engine

- Decodificación simultánea.
- Dos decks.
- Mezclador PCM.
- Beatmatching.
- Pitch shifting.
- EQ, filtros, efectos.
- Salida de baja latencia.

**Entregable:** motor experimental de mezcla profesional.

---

## 15. Estimación de tiempos

Para un desarrollador individual con experiencia previa:

| Fase | Estimación |
|---|---|
| Integración Poweramp | 3–5 días |
| Análisis musical | 1–2 semanas |
| DJ inteligente | 1 semana |
| Transition Planner | 1–2 semanas |
| Interfaz | 1 semana |
| Motor avanzado | 3–6 semanas adicionales |

MVP orientativo: **4–6 semanas**. Depende de las capacidades reales de la API y de la complejidad del análisis.

El motor profesional no forma parte obligatoria del MVP.

---

## 16. Principios del proyecto

1. Offline-first.
2. Sin backend en la primera versión.
3. Privacidad: biblioteca y análisis locales.
4. Arquitectura modular.
5. Bajo acoplamiento.
6. Motor de reproducción intercambiable.
7. Análisis incremental.
8. Ejecución confiable en segundo plano.
9. Recuperación ante interrupciones.
10. No implementar funciones ficticias que Poweramp no soporte.
11. Priorizar una experiencia funcional antes que efectos visuales.
12. Mantener el motor inteligente independiente del reproductor.

---

## 17. Primera tarea para el agente de desarrollo

**No comenzar desarrollando toda la aplicación.**

Primero, investigación técnica y proof of concept de la integración con Poweramp.

Investigar:

1. Qué operaciones permite la API oficial.
2. Cómo consultar la canción actual.
3. Cómo recibir eventos de cambio de canción.
4. Cómo consultar la posición.
5. Cómo modificar la cola.
6. Cómo configurar crossfade.
7. Qué información da el Content Provider.
8. Restricciones de Android moderno.
9. Si es posible preparar transiciones sin interrupciones.
10. Qué capacidades no están disponibles.

Después:

- Crear proyecto Android mínimo en Kotlin.
- Integrar la API oficial.
- Detectar reproducción.
- Mostrar canción actual y estado.
- Enviar comandos.
- Probar segundo plano.
- Documentar resultados y limitaciones.

Entregar una tabla que distinga:

- Funciones confirmadas.
- Funciones posibles con limitaciones.
- Funciones que requieren ingeniería adicional.
- Funciones imposibles mediante la API pública.

Solo tras validar esta fase, comenzar el resto de módulos.

---

## 18. Visión final

El producto debe sentirse como un DJ personal que conoce la biblioteca del usuario.

No debe limitarse a canciones aleatorias ni a un crossfade genérico. Debe entender cada canción, elegir la siguiente de forma inteligente, mantener una dirección musical y ejecutar transiciones coherentes.

Prioridad: una experiencia similar a Spotify Automix conservando Poweramp como reproductor.

Después, evolucionar hacia mezcla profesional: BPM sincronizado, beatmatching, mezcla armónica, ecualización y efectos.

**El nombre Poweramp DJ Engine es provisional.**

---

## 19. Línea de trabajo actual: skin Liquid Glass

En paralelo a la investigación de la API se desarrolla un tema para Poweramp con estética **liquid glass**: discreto, moderno y sencillo.

- Especificación de diseño: [`02-skin-liquid-glass.md`](02-skin-liquid-glass.md)
- Proyecto: [`skin/`](../skin/)

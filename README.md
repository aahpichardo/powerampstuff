# powerampstuff

Proyecto en dos líneas de trabajo:

1. **Poweramp DJ Engine** — app Android complementaria a Poweramp para selección musical
   inteligente y transiciones automáticas. Fase 0: investigación de la API oficial.
2. **Liquid Glass** — skin para Poweramp v3 con estética de cristal oscuro, discreta y moderna.
   Es la primera entrega tangible del repositorio.

Poweramp sigue siendo el reproductor. Ni la skin ni la futura app intentan sustituirlo:
lo controlan mediante su API pública.

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/00-contexto-proyecto.md`](docs/00-contexto-proyecto.md) | Visión, objetivos, arquitectura, roadmap y principios |
| [`docs/01-investigacion-poweramp.md`](docs/01-investigacion-poweramp.md) | API real, eventos, Content Provider, tabla de capacidades y límites |
| [`docs/02-skin-liquid-glass.md`](docs/02-skin-liquid-glass.md) | Especificación visual, tokens, anatomía, opciones y build |

## Estado

| Línea | Estado |
|---|---|
| Investigación de la API | Documentada. Queda la prueba en dispositivo (ver checklist en el doc 01) |
| Skin Liquid Glass | **Compila**. APK de debug generado; pendiente de validación visual |
| App DJ Engine | No iniciada. Solo tras validar la API en un dispositivo |

## Skin Liquid Glass

```bash
cd skin
./scripts/fetch-poweramp-resources.sh   # recursos de Poweramp para compilar (10 MB)
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

La app instalada permite aplicar la skin y abrir sus ajustes dentro de Poweramp.
La build de desarrollo no está en la allowlist de Poweramp, así que aparece como
`[unverified]`: se instala y se ve, pero sus opciones no persisten, puede no mostrar su página
de ajustes y la skin se deselecciona a las 48 h. Es lo esperado; para distribuirla hay que
pedir la inclusión de la huella de firma al autor de Poweramp.

Detalles, tokens y limitaciones: [`docs/02-skin-liquid-glass.md`](docs/02-skin-liquid-glass.md).

## Estructura

```text
docs/                         Documentación del proyecto y de la skin
skin/                         Proyecto Android de la skin (Kotlin + recursos)
  app/src/main/res/values/    Tema, colores y estilos de Poweramp
  app/src/main/res/xml/       Definición de skins y opciones
  scripts/                    Assets y descarga de recursos de Poweramp
```

La futura app DJ vivirá en un módulo/proyecto aparte (`poweramp-dj/`), con la arquitectura
descrita en el documento de contexto.

## Principios

- Offline-first, sin backend y con análisis local.
- No implementar funciones que la API de Poweramp no soporte.
- La UI debe indicar cuándo una capacidad está limitada.
- Motor de reproducción intercambiable (Poweramp primero; motor propio solo como experimento).

## Licencia

MIT © 2026 aahpichardo. Ver [`LICENSE`](LICENSE).

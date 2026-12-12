# Skin Liquid Glass — especificación y estado

> Skin para **Poweramp v3** (build 1039 de referencia) con estética *liquid glass*:
> cristal oscuro translúcido, discreto, moderno y sencillo.
>
> Código: [`skin/`](../skin/) · Estado: **compila y genera APK**; pendiente de revisión visual en dispositivo.

---

## 1. Idea

Poweramp ya dibuja la carátula de la canción actual desenfocada como fondo del reproductor
(efecto Milk/AA). La skin aprovecha ese fondo como si fuera una fotografía detrás de un cristal
esmerilado: no inventa blur, no añade capas pesadas y no distrae.

Principios:

1. **El contenido manda.** El cristal es un soporte, no un protagonista.
2. **Una sola luz.** Un brillo especular superior muy tenue y un borde capilar de 1 dp.
3. **Superficies oscuras.** El texto siempre tiene contraste suficiente sobre la carátula.
4. **Movimiento mínimo.** Se desactivan rotaciones y escalados de lista; solo queda el ripple.
5. **Nada de layouts nuevos.** Todo se resuelve con estilos, colores y drawables de la API de skins.

La skin no reproduce audio ni cambia el comportamiento de Poweramp. No añade pantallas,
no modifica la biblioteca y no altera la cola.

---

## 2. Restricciones reales de una skin v3

| Se puede | No se puede |
|---|---|
| Cambiar colores, tipografía, tamaños y radios | Cambiar layouts completos |
| Sustituir drawables y ripples | Añadir pantallas propias dentro de Poweramp |
| Definir opciones con `overlapStyle` | Desenfocar el wallpaper en vivo |
| Ajustar el blur de la carátula (Milk) | Controlar el crossfade o el audio |
| Inyectar fragmentos con `merge_*` | Acceder a datos internos de Poweramp |

Por eso "liquid glass" aquí significa **cristal sobre la carátula difuminada de Poweramp**,
no un blur dinámico del sistema. Ver la investigación completa en
[`01-investigacion-poweramp.md`](01-investigacion-poweramp.md).

---

## 3. Tokens de diseño

### 3.1 Color

| Token | Valor | Uso |
|---|---|---|
| `lg_window_bg` | `#0B0D12` | Fondo de ventana y de la app contenedora |
| `lg_bg_primary` | `#E611141A` | Superficie principal translúcida |
| `lg_bg_primary_alpha` | `#9911141A` | Superficies secundarias |
| `lg_bg_less_alpha` | `#CC12161D` | Paneles con más cuerpo |
| `lg_bg_strict_alpha` | `#F20E1117` | Zonas que deben tapar el fondo |
| `lg_bg_navbar` | `#A1121720` | Barra de navegación flotante |
| `lg_glass_fill` | `#73151A22` | Relleno base del cristal |
| `lg_glass_edge` | `#24FFFFFF` | Borde capilar (14 %) |
| `lg_glass_highlight` | `#12FFFFFF` | Brillo especular superior (7 %) |
| `lg_text_primary` | `#F4F6FA` | Títulos y pista actual |
| `lg_text_secondary` | `#A8AFBC` | Artista, metadatos |
| `lg_track_meta` | `#9199A7` | Información secundaria de pista |
| `lg_icon` | `#F4F6FA` | Iconos principales |
| `lg_stroke` | `#26FFFFFF` | Bordes de controles |
| `lg_separator` | `#1BFFFFFF` | Separadores de lista |
| `lg_ripple` | `#2EFFFFFF` | Ripple general |
| `lg_playback_ripple` | `#40FFFFFF` | Ripple de los botones de reproducción |

La paleta completa, con los valores usados por Poweramp, está en
[`skin/app/src/main/res/values/colors.xml`](../skin/app/src/main/res/values/colors.xml).

### 3.2 Radios

| Elemento | Radio |
|---|---|
| Carátula principal | 26 dp |
| Barra de navegación | 24 dp |
| Paneles y popups | 20 dp |
| Superficies medianas | 16–18 dp |
| Carátulas de lista | 16 dp |
| Miniaturas y botones de navbar | 10–12 dp |
| Píldoras de metadatos | 40 dp (forma completa) |

### 3.3 Tipografía

Se usa la tipografía del sistema Android (`sans-serif` / `sans-serif-medium`).
En v0.1 no se incluyen fuentes propias: añadir un TTF aumenta el APK y no aporta
legibilidad sobre cristal. Queda como opción futura, siempre con licencia compatible.

### 3.4 Luz y elevación

- Elevación real de la navbar: **0 dp**. La separación se logra con borde + brillo, no con sombras.
- El brillo especular es un degradado vertical blanco al 7 % que se apaga a los ~40 % de la altura.
- El borde capilar es blanco al 14 %, 1 dp.
- Sin rotaciones 3D de lista: `aaMaxYRotation = 0`, `aaMaxZRotation = 0`, `aaMaxScale = 1`.

---

## 4. Anatomía

### 4.1 Pantalla principal

- **Fondo:** carátula difuminada de Poweramp, atenuada (`aaBlurDarken 0.68`, saturación 0.85).
- **Carátula:** esquinas de 26 dp.
- **Información de pista:** píldora de cristal (`lg_pill`) al abrir el popup de metadatos;
  en reposo no se pinta fondo, igual que en Poweramp.
- **Botón play/pausa:** disco de cristal de 1 dp de borde con el icono tintado de Poweramp.
- **Waveseek:** barras finas, separación 1.5 dp, divisor central de 1 dp, lados difuminados.
  Barra no reproducida al 33 % de opacidad; reproducida al 91 %.

### 4.2 Barra de navegación

- Flotante, con márgenes de 10 dp laterales y 8 dp inferiores.
- Fondo `lg_navbar`: relleno translúcido, borde capilar y brillo superior.
- Radio 24 dp, sin elevación.
- Se aplica también en las escenas de una y dos líneas.

### 4.3 Listas

- Carátulas de 16 dp, artistas/álbumes con radio de altura completa (`matchHeight`).
- Separadores al 10 % de blanco.
- Cabeceras con scrim inferior (`lg_header_scrim`) para que los botones sigan legibles
  sobre carátulas claras.
- Sin animaciones de rotación ni escalado.

### 4.4 Popups y buscador

- Panel `lg_panel`: relleno `colorBgLight`, borde capilar y brillo superior.
- Radio 20 dp.
- Ripple general `lg_ripple` en las filas pulsables.

### 4.5 App contenedora (instalador)

La app que distribuye la skin no es un reproductor. Su única función es:

1. Detectar Poweramp.
2. Aplicar la skin (`theme_pak` + `theme_id`).
3. Abrir los ajustes de la skin dentro de Poweramp.

Usa la misma estética: tarjeta de cristal, botón claro primario y botón translúcido secundario.

---

## 5. Opciones de la skin

Se definen en [`skins.xml`](../skin/app/src/main/res/xml/skins.xml) y se aplican como
`overlapStyle` sobre el tema base.

| Categoría | Opción | Valores | Efecto |
|---|---|---|---|
| Apariencia | Tinte del cristal | Humo / Grafito / Noche | Cambia la temperatura de las superficies |
| Fondo | Fondo | Carátula difuminada / Sólido / Wallpaper | Fondo de la pantalla principal |

- **Carátula difuminada** es el modo recomendado y el único que produce el efecto de cristal real.
- **Sólido** oculta el fondo Milk y usa `#0B0D12`.
- **Wallpaper** es experimental: muestra el fondo del sistema tal cual, sin desenfoque,
  porque una skin no puede aplicar blur al wallpaper.

Cada opción tiene su propio `style` en [`styles.xml`](../skin/app/src/main/res/values/styles.xml).

---

## 6. Qué no hace esta skin

- No cambia la disposición de los botones ni de las pantallas.
- No añade un ecualizador, una cola ni ajustes de DJ.
- No desenfoca el wallpaper del sistema.
- No controla el crossfade de Poweramp.
- No modifica la biblioteca ni la base de datos de Poweramp.
- No incluye fuentes ni imágenes con licencias dudosas: los únicos assets son PNG generados
  por [`scripts/make_assets.py`](../skin/scripts/make_assets.py) y drawables XML propios.

---

## 7. Compilar e instalar

Requisitos: JDK 17, Android SDK con `compileSdk 36` y build-tools 36.

```bash
cd skin
./scripts/fetch-poweramp-resources.sh      # solo la primera vez (10 MB, no se versiona)
./gradlew :app:assembleDebug
```

APK generado:

```text
skin/app/build/outputs/apk/debug/app-debug.apk
```

Instalación:

```bash
adb install -r skin/app/build/outputs/apk/debug/app-debug.apk
```

Después:

1. Abrir **Liquid Glass**.
2. Pulsar **Aplicar en Poweramp**, o ir a Poweramp → Ajustes → Apariencia → Tema.
3. Seleccionar **Liquid Glass**.

> La build de desarrollo está firmada con la clave de debug y **no está verificada** por el autor
> de Poweramp. Poweramp la marca como `[unverified]`: se instala y se ve, pero las opciones viven
> solo en memoria (no persisten ni se exportan), puede no mostrar la página de opciones de la skin
> y la deselecciona a las 48 h. Es el comportamiento esperado fuera de la allowlist; para
> distribuirla hace falta que el autor añada la huella SHA-256 del certificado de firma.

### IDs estables

`skin/app/stable-ids.txt` fija los IDs de recursos de la skin para que las preferencias del
usuario sobrevivan a futuras compilaciones. **No borrar** y no renombrar estilos ni colores
existentes. Si se añaden recursos nuevos, regenerar el archivo desde el APK:

```bash
./gradlew :app:assembleDebug
python3 scripts/update_stable_ids.py
```

---

## 8. Validación pendiente en dispositivo

La skin compila y el APK contiene los estilos y drawables esperados. Antes de considerarla
cerrada hay que comprobarla visualmente:

- [ ] Pantalla principal con carátula clara, oscura y monocroma.
- [ ] Legibilidad del título/artista sobre fondos con mucho contraste.
- [ ] Navbar en Android con gestos y con botones.
- [ ] Listas largas, búsqueda y popups.
- [ ] Waveseek en pista con y sin forma de onda.
- [ ] Botón play/pausa en reproducción y pausa.
- [ ] Cambio de tinte y de fondo desde los ajustes de la skin.
- [ ] Rotación y modo apaisado.
- [ ] Comportamiento con la skin marcada como `[unverified]`.

---

## 9. Mapa de archivos

```text
skin/
├── app/src/main/
│   ├── AndroidManifest.xml          # meta-data PowerampSkins + SKIN_MAIN
│   ├── java/.../SkinInfoActivity.kt # aplicar skin / abrir ajustes
│   └── res/
│       ├── xml/skins.xml            # definición de la skin y opciones
│       ├── values/styles.xml        # tema LiquidGlass y overrides
│       ├── values/colors.xml        # paleta
│       ├── values/strings.xml       # textos (ES)
│       ├── drawable/lg_*.xml        # cristal: navbar, panel, píldora, scrim, play
│       ├── drawable-*/lg_bar.png    # barras del waveseek
│       └── layout/activity_skin_info.xml
├── scripts/
│   ├── fetch-poweramp-resources.sh  # recursos de compilación de Poweramp
│   ├── make_assets.py               # barras e iconos
│   └── update_stable_ids.py         # regenera stable-ids.txt desde el APK
├── stable-ids.txt                   # IDs estables (no borrar)
└── vendor/poweramp-resources.zip    # no versionado
```

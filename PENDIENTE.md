# PENDIENTE — skin Liquid Glass

Estado: skin compilada contra Poweramp **build 1035** (la instalada en el S23) e instalada en el dispositivo.

## Problemas detectados en el teléfono

1. **No se ve como cristal**: las listas quedan sobre el fondo (carátula difuminada) casi sin velo; se lee "literalmente transparente".
2. **Texto fantasma** del título/artista y de items de la lista detrás del contenido (revisar si es el fondo AA o un artefacto de composición).
3. **Faltan botones anterior/siguiente** en la pantalla del reproductor.

## Siguiente paso (ya identificado en la SDK de referencia)

- Añadir el overlay `MoreButtons` directamente en `skin/app/src/main/res/values/styles.xml`:
  - incluir `merge_topwaveseeklayout_extralayout.xml` como layout propio y `TopWaveseekLayout_extraLayout`;
  - mapear `TopPlay_scene_playing`, `TopPause`, `TopPause_scene_playing`, `TopTrackElapsed*`, `TopTrackDuration*` a las variantes `*MoreButtons`;
  - estilizar `TopPrevCat` / `TopNextCat` / `TopRw` / `TopFf` con la iconografía del tema.
  - Referencia: `reference_resources/values/black-styles.xml` (`ActivityTheme_Blackpro_MoreButtons`).
- Subir la opacidad del cristal (listas y popups) o añadir panel translúcido a la lista, para que no se vea el fondo a través.
- Recompilar, reinstalar y revisar: player, listas, miniplayer, navbar, popups, rotación.
- Al cerrar la validación visual, actualizar el checklist de `docs/02-skin-liquid-glass.md`.

## Notas de build

- `JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-17.jdk/Contents/Home ./gradlew :app:assembleDebug`
- Los recursos de Poweramp se bajan con `skin/scripts/fetch-poweramp-resources.sh 1035` (vendorizado, ignorado por git).

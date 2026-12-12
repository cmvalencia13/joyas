# Cómo agregar fotos nuevas del Drive al catálogo

Estas son las instrucciones que sigue la tarea automática (y cualquiera que la haga a mano).
Todo se escribe en español. Ninguna persona está mirando mientras corre: no preguntes nada,
decide lo más razonable y deja anotado en el resumen final lo que haya que confirmar.

## Datos fijos

- Carpeta de fotos en Google Drive: `1VETS7p1MFOpVI3Wm0g2uRs6LxwWJVq_C` ("Fotos Catálogo Joyería").
- Catálogo en Claude (artifact): slug `4a6e2001-39ac-4803-b680-0541862e5b37`, título `Catálogo de joyas`.
  Es público: toda llamada `publish_files` lleva `shared_live: "public"` y `artifact_title: "Catálogo de joyas"`,
  y toda llamada `db_write` lleva `shared_live: "public"`.
- Base de datos del artifact: colección `joyas`, un documento por pieza (`joyas/j01`, `joyas/j02`, …).
  Es la fuente de verdad: la dueña cambia precios, cantidades y visibilidad desde el panel.
- Sitio público: repositorio GitHub `cmvalencia13/joyas`, rama `main`, publicado en
  https://cmvalencia13.github.io/joyas/ . Lee `data.json` y las fotos de `img3/`.

## Reglas que no se rompen

- Nunca borres ni cambies piezas que ya existen en la base de datos. Solo se agregan piezas nuevas.
- Nunca toques la colección `ferias` (ventas del día) ni `index.html`.
- No subas al sitio ni al artifact nada que no sea `data.json`, fotos en `img3/` y `herramientas/estado.json`.
- Si una foto parece ser de una pieza que ya está en el catálogo, no la agregues: anótala en el resumen.

- Si las herramientas del artifact (`db_list`, `db_write`, `publish_files`) no están disponibles en la sesión,
  haz igual todo lo del sitio público con el `data.json` del repositorio y di en el resumen que las piezas
  nuevas todavía no están en el panel de Claude (no adivines ids: usa el siguiente libre de `data.json`).

## Pasos

1. **Repositorio.** Agrega `cmvalencia13/joyas` a la sesión con acceso `push`, clónalo y entra a la carpeta.
   Instala lo necesario: `pip install --break-system-packages numpy opencv-python-headless pillow pillow-heif`.

2. **Estado.** Lee `herramientas/estado.json`. Busca en Drive:
   `parentId = '<carpeta>' and createdTime > '<ultima_foto_procesada>'`, ordenado por `createdTime`.
   Haz también la misma búsqueda en la raíz de "Mi unidad" (`parentId = 'root'`) con
   `mimeType contains 'image/'`: a veces las fotos se suben ahí por error. De la raíz toma solo fotos que
   claramente sean de joyas (las demás no son del catálogo: no las toques ni las menciones).
   Descarta los ids que ya estén en `fotos_procesadas` y las fotos con el mismo nombre que otra ya procesada
   (la misma foto puede estar en las dos carpetas). Lo que quede son fotos nuevas.

3. **Sincroniza con el panel.** Lee toda la colección `joyas` con `db_list` (límite 1000). No copies los
   documentos completos: escribe un `resumen.json` fuera del repositorio con, por cada id, solo
   `codigo`, `precio`, `cantidad`, `estado` y `visible` (y `nombre` si cambió), y corre
   `python3 herramientas/sincronizar.py <resumen.json>`. Eso actualiza `data.json` y quita las piezas que
   la dueña borró en el panel. Si el script dice que falta alguna pieza, tráela completa con `db_get` y
   agrégala como pieza nueva (paso 6). Así el sitio público refleja los cambios del panel aunque no haya
   fotos nuevas. Usa también esta lista para saber cuál es el siguiente id, código y `orden` libres.

4. **Identifica las piezas nuevas** (solo si hay fotos nuevas).
   - Descarga cada foto con `download_file_content`. Las `.jpg` se ven directo; las `.HEIC` se guardan como
     archivo y se abren con `herramientas/fotos.py`. Guarda las descargas en una carpeta aparte, fuera del repositorio.
   - Mira cada foto. Agrupa las que son de la misma pieza (suelen subirse seguidas, con 1 a 3 fotos por pieza).
   - Para cada pieza decide: `tipo` (Aretes, Collares, Pulseras, Anillos o Conjuntos), `nombre` corto y bonito
     al estilo de los existentes ("Pulsera Roja Corazón", "Aretes Malla Dorada y Negro"), `materiales`,
     `colores` y una `descripcion` de una o dos frases, cálida y concreta. No inventes materiales
     preciosos: si no es seguro, di "tipo cuarzo", "tipo amatista", "cristales", etc.
   - **Código:** prefijo por tipo (AR aretes, CO collares, PU pulseras, AN anillos, CJ conjuntos) y el
     siguiente número libre de ese prefijo, con dos dígitos (por ejemplo PU-17).
   - **id:** `j` + el siguiente número libre (por ejemplo j65). **orden:** el mayor `orden` actual + 1.
   - **Precio preliminar** en dólares, comparando con piezas parecidas que ya están en `data.json`
     (los precios que la dueña ha puesto: pulseras de cristal sencillas $5–6, pulseras de cadena o perla
     $12, collares de mostacilla $10–15, collares de cadena con dije $12–20, aretes tejidos $10–15,
     conjuntos $10–20). Usa números redondos.
   - Campos fijos: `estado: "disponible"`, `cantidad: 1`, `visible: true`, `modelo3d: ""`,
     `notas: "Precio preliminar puesto automáticamente; revisar."`.

5. **Fotos.** Desde la raíz del repositorio, para cada foto de la pieza:
   `python3 herramientas/fotos.py <archivo> <nombre_imagen> [--caja x0,y0,x1,y1] [--cy 0.5] [--detalle cx,cy,lado] [--suave]`
   - `nombre_imagen`: el código en minúsculas sin guion y, si hay varias fotos, un sufijo
     (`pu17`, `pu17b`, `pu17c`).
   - Elige la `--caja` (fracciones de la foto) para que la pieza completa quede centrada y sin cortar.
     Usa `--suave` en fotos al sol o muy contrastadas.
   - Si la pieza tiene una sola foto y el detalle es pequeño (un dije), agrega `--detalle` para un acercamiento.
   - Abre las imágenes resultantes y revisa que se vean bien; si una queda cortada u oscura, rehazla.
   - `portada`: `img3/<nombre_imagen>.webp` de la mejor foto; `fotos`: la lista de todas, empezando por la portada.

6. **Guarda las piezas.** `db_write` con una op `set` por pieza nueva en `joyas/<id>` (máximo 50 ops por llamada,
   `shared_live: "public"`). Agrégalas también a `data.json` guardándolas en un `nuevas.json` (lista de piezas
   completas) y corriendo `python3 herramientas/sincronizar.py <resumen.json> <nuevas.json>`.

7. **Publica el artifact.** `get_artifact` para el `version` actual y luego `publish_files` en modo `patch`
   con `data.json` y las fotos nuevas (`img3/...` y `img3/t/...`), con `base_version`, `shared_live: "public"`
   y `artifact_title: "Catálogo de joyas"`. No envíes `index.html`. Si no hubo piezas nuevas pero `data.json`
   cambió, publica solo `data.json`.

8. **Actualiza el estado.** En `herramientas/estado.json` pon en `ultima_foto_procesada` el `createdTime` de
   la foto más nueva que revisaste y agrega sus ids a `fotos_procesadas` (también las que no se agregaron
   por estar repetidas).

9. **Sitio público.** Si algo cambió, haz commit (autor `cmvalencia13`) y `git push origin main`.
   Espera unos 90 segundos y revisa `https://cmvalencia13.github.io/joyas/data.json?x=<número al azar>`
   para confirmar que ya tiene las piezas nuevas.

10. **Resumen.** Envía con `SendUserMessage` un resumen corto en español: las piezas agregadas
    (código, nombre, precio), lo que conviene confirmar (precios, materiales, posibles repetidas) y si el
    sitio público quedó actualizado. Si no hubo fotos nuevas ni cambios, no envíes nada.

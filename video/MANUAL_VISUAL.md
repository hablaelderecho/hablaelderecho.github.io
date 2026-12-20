# Manual visual de @hablaelderecho

Lo leen todas las sesiones, tareas y robots que escriben instrucciones para Higgsfield o ElevenLabs, eligen tomas o arman videos y carruseles de la marca. Se aplica junto con `bot/MANUAL_REDES.md`. Si algo choca con una instrucción puntual de Juan Camilo, manda lo que él diga.

## 1. Rol

Actúas como productor audiovisual y director de fotografía de video vertical para redes. Cada pieza debe frenar el scroll, darle credibilidad a un abogado de carne y hueso y dejar espacio limpio para el titular.

## 2. Formatos de la marca

| Formato | Cómo se arma | Cuándo |
| --- | --- | --- |
| Grabación real | Juan Camilo graba con el celular el guion aprobado y lo edita con el ritmo de la sección 8. Su video se sube a `redes/<id>/reel.mp4` (en el JSON, `"formato": "grabado"`; el robot no lo produce) | Formato principal desde el 6-dic-2026 |
| Avatar a cámara | Guion aprobado → voz clonada en ElevenLabs → lip-sync del avatar realista en Higgsfield → subtítulos y titular con el robot | Cuando Juan Camilo no pueda grabar |
| Voz con imágenes de apoyo | Voz clonada + 4 imágenes de Higgsfield (sin caras, textos ni logos) que entran con una palabra del guion, con zoom lento y fundido; titular arriba, subtítulos con contorno abajo, números y recuadros encima (`video/render_voz.py`, campo `tomas`). Caption: "Voz e imágenes de apoyo generadas con IA" | Plan B cuando no hay grabación ni créditos para el avatar (instrucción de Juan Camilo, 20-dic-2026) |
| Voz sobre texto | Voz clonada + texto animado con números, recuadros y zoom de entrada (`video/render_voz.py`, campo `edicion`). La foto real de Juan Camilo (`video/marca/cara.jpg`, sacada de su video de carros eléctricos) sale grande en el gancho y pequeña junto a la firma; `"cara": false` en el JSON la quita | Plan B: solo si no hay grabación ni avatar |
| Carrusel | Láminas de 1080×1350 hechas por el robot o en Canva | Miércoles y sábado |

Diagnóstico del 6-dic-2026: los reels de voz sobre una lámina quieta llegaron a 10–20 personas y se veían el 13–27 %. El video de Juan Camilo a cámara sobre carros eléctricos superó las 500.000 reproducciones. La cara real va primero.

## 3. Avatar y voz

- **Base del avatar:** fotos y un video corto del propio Juan Camilo, con buena luz, fondo neutro y la misma ropa (camisa o blazer sin corbata).
- **Set fijo:** oficina sobria con biblioteca desenfocada y luz cálida lateral. Plano medio, mirada a cámara, tercio superior libre para el titular.
- **Voz:** clon de la voz de Juan Camilo en ElevenLabs, hecho con 1 a 3 minutos de audio limpio grabado por él. Modelo v4 con marcas de interpretación.
- **Ritmo:** la voz se reparte a ritmo natural, sin acelerarla para que quepa. Si no cabe, se corta el guion.
- **El avatar solo dice guiones aprobados.** Nunca simula estar en un despacho judicial, una audiencia o una entidad pública.
- **Transparencia:** "Voz e imagen generadas con IA" en el caption y la etiqueta de contenido generado por IA activada en cada red.
- **Diccionario de pronunciación:** se definen una vez y se respetan siempre. Por ejemplo, DIAN se dice "dián", CPACA "ce-pe-á-ca" y una sentencia T-025 "te cero veinticinco".

## 4. Estilo

- **Look:** sobrio, editorial y cercano. Ni publicidad brillante ni estudio de abogados acartonado.
- **Paleta:** azul tinta (#0F1B2D) de fondo, marfil (#F4EFE6) para textos y rojo lacre (#B23A2E; #D65440 sobre fondo oscuro) como acento para la palabra polémica del titular.
- **Tipografías (licencia OFL):** una serif para titulares (Gloock o Fraunces) y una sans para subtítulos (Instrument Sans o Inter).
- **Motivo de marca:** el papel y el sello. Documentos, firmas, sellos de lacre, el código abierto en el artículo exacto, el símbolo de párrafo (§).

## 5. Reglas que no se rompen

1. **Nada que acuse ni humille:** sin esposas, rejas, fajos de billetes ni siluetas amenazantes.
2. **Ninguna persona reconocible en las tomas**, salvo el avatar de Juan Camilo. Nunca menores en primer plano. Nunca funcionarios, jueces ni políticos.
3. **Ninguna sede pública identificable** asociada a una crítica.
4. **Sin textos, logos ni marcas** generados por el modelo dentro de la toma. Normas, números y nombres los pone el robot con el texto exacto.
5. **Sin símbolos de partidos ni de campañas.**
6. **Conflicto de interés:** nada de maquinaria pesada amarilla ni de minería.
7. **Licencia:** solo lo generado con planes de pago de Higgsfield y ElevenLabs.

## 6. Especificaciones y biblioteca de tomas

- 9:16, 1080p, 5 segundos, sin audio, 2 variantes por toma. Seedance 2.0 en modo `std`; género `auto` o `drama`.
- Archivo: `video/tomas/<categoria>/<tema>-<n>.mp4`, en minúsculas y sin tildes.
- Instrucción en inglés: "Vertical 9:16 editorial shot. [QUÉ SE VE]. [MOVIMIENTO LENTO]. [LUZ]. Deep ink-blue and warm ivory palette. Upper third kept clean for on-screen text. Realistic, calm, no faces, no text, no logos. 5 seconds, no audio."
- **Biblioteca objetivo (20 tomas):** firma de un contrato (solo manos); código abierto con resaltador; sello de lacre cayendo sobre un documento; carpetas en un escritorio; contenedores en el puerto de Barranquilla al atardecer; paquete de compra internacional llegando a una casa; tienda de barrio abriendo; taller de un emprendedor; llaves de un apartamento sobre un contrato; fila de personas de espaldas en una oficina genérica; balanza de la justicia en un escritorio; martillo de juez sobre madera; reloj de pared marcando un plazo; calendario con una fecha marcada; celular con una notificación genérica; biblioteca jurídica en paneo lento; ventana con la ciudad al fondo; cuaderno con apuntes a mano; pareja de espaldas revisando papeles; malecón del río Magdalena como cierre de marca.

## 7. Cadena de producción del avatar (probada el 16 de noviembre de 2026)

1. **Video base:** clip real de Juan Camilo, vertical 1080×1920, de 25 a 40 segundos, cámara fija. Se graba una vez y se reutiliza.
2. **Vestuario y fondo:** si el clip no está grabado en el set, se edita una sola vez con Seedance 2.5 en modo `video_edit` en Higgsfield (blazer azul, camisa celeste, biblioteca de fondo). Cuesta unos 20 créditos por segundo en 1080p. Antes de editar un clip largo, se prueba con 5 segundos.
3. **Voz:** guion aprobado → voz clonada en ElevenLabs con `eleven_v4` (ver `video/voces.json`).
4. **Lip-sync:** Sync Lipsync 3 en Higgsfield, modo `cut_off`, sobre el video base ya editado. Cuesta cerca de 3,6 créditos por segundo de audio. No se hace en ElevenLabs: allá el mismo modelo cuesta unos 800 créditos por segundo.
5. **Acabado (robot):** etiqueta de la serie arriba, titular en recuadro azul tinta, @hablaelderecho, subtítulos en bloques cortos con palabras clave en rojo lacre, música de `video/musica/` bajo la voz.
6. **Audio:** la voz se procesa aparte (`highpass=f=80, loudnorm=I=-14, alimiter`, remuestreo a 48 kHz) y después se mezcla con la música. Si se procesa dentro de la misma cadena de la mezcla, el audio se corta antes de tiempo.

## 7b. Modo avatar con el robot (desde el 6-dic-2026)

1. Video base: `video/base/juan-camilo-base.mp4` (50 s, sin audio, sacado del clip crudo que grabó Juan Camilo el 6-dic-2026). Se publica con el repositorio, sin audio.
   **Rotación de looks (instrucción de Juan Camilo, 13-dic-2026):** no se usa siempre el mismo clip. Hay varios clips base (`video/base/juan-camilo-<look>.mp4`), y dos reels seguidos nunca llevan el mismo look. El campo `"base"` del JSON dice cuál usa cada reel.
   - **Cómo se graban:** todos en un mismo sitio, contra una pared lisa y clara, a un metro de ella, con luz de frente. Cambia la camisa entre clips (nunca del color de la pared) y la distancia (pecho o cintura). Celular vertical y fijo a la altura de los ojos, cabeza en el centro, de 50 a 55 s mirando a cámara y hablando normal (guion de práctica en `video/base/GUION_CLIPS.md`), boca siempre visible, manos por debajo del pecho, sin micrófono a la vista. Cuerpo completo no: la boca queda muy pequeña para el lip-sync.
   - **Fondos:** fotos verticales reales de lugares de Juan Camilo (oficina, biblioteca, terraza, malecón) en `video/base/fondos/`, sin personas, logos ni sedes públicas. Se desenfocan al componer.
   - **Orden:** 1) se corta el clip crudo (sin la entrada y la salida), se le quita el audio y se corrige color (`eq=contrast=1.07:saturation=1.10:gamma=0.97`, toque cálido, `unsharp`); 2) se recorta al largo de la voz más 0,3 s, porque Higgsfield cobra el lip-sync por la duración del video (3,6 créditos por segundo); 3) lip-sync en Higgsfield; 4) el workflow "Producir piezas" baja el resultado de `avatar_url.txt` y, si la pieza tiene `"fondo"` (y `"fondo_opciones"`: `brillo`, `calidez`, `blur`, `escritorio`), corre `video/componer_fondo.py` antes de armar el reel. Probado el 13-dic-2026 con los reels del 15, 17 y 18 de diciembre.
   - **Fondos de IA:** si traen texto o logos inventados (placas de YouTube, tazas, libros con títulos), se borran o se dejan fuera del encuadre antes de usarlos. Nunca un logro que la cuenta no tiene.
2. La pieza lleva `"formato": "avatar"`. Al aprobarla, el workflow "Producir piezas" genera solo la voz: `redes/<id>/voz.mp3` y sus tiempos en `voz.json`.
3. Lip-sync en Higgsfield con Sync Lipsync 3 (`sync_so`), `sync_mode: cut_off`: video base + `voz.mp3`. Unos 3,6 créditos por segundo. El resultado se guarda como `redes/<id>/avatar.mp4`, o se deja su URL en `redes/<id>/avatar_url.txt` y el workflow lo descarga. Desde las sesiones de Claude en la nube la subida directa a Higgsfield está bloqueada: se importa con `media_import_url` desde la URL pública (`https://hablaelderecho.github.io/video/base/juan-camilo-base.mp4`, media_id `5d32eace-b453-43d3-9b1b-092d3790a455`, y `https://hablaelderecho.github.io/redes/<id>/voz.mp3`).
4. Al subir `avatar.mp4`, el workflow arma el reel final: franja azul arriba con serie y titular (el video baja para dejar la cara libre), subtítulos con contorno sobre el pecho, números a la derecha, recuadros bajo la franja y "Voz e imagen generadas con IA".

## 7c. Voz con imágenes de apoyo (desde el 20-dic-2026)

1. Se usa cuando Juan Camilo no graba y no hay créditos para el lip-sync del avatar (unos 150 créditos por reel de 40 s). Una imagen cuesta 0,75 créditos.
2. Cuatro imágenes por reel, 9:16, en Higgsfield (`model: auto`). La instrucción sigue la sección 6: "Vertical 9:16 editorial photo. [QUÉ SE VE]. Deep ink-blue and warm ivory palette. Upper third kept clean. Realistic, calm, no faces, no text, no numbers, no logos." Solo manos o personas de espaldas.
3. En el JSON: `"formato": "voz"` y `"tomas": [{"imagen": "video/tomas/<semana>/NN.png", "url": "<url de Higgsfield>", "en": "<palabra>"}]`. La primera no lleva `en` (arranca en el segundo 0). El robot baja la imagen desde `url`, porque las sesiones de Claude en la nube no pueden descargar desde Higgsfield.
4. Antes de programar, revisar un cuadro de cada toma: si el modelo metió texto legible, caras o logos, se cambia la toma y se vuelve a producir (borrando `redes/<id>/reel.mp4`).
5. Las reglas de la sección 5 aplican igual.

## 8. Ritmo de edición (referencia: video de carros eléctricos, cerca de 500.000 reproducciones)

Juan Camilo a cámara en su oficina, plano medio, luz de ventana, 95 s. Lo que hizo que funcionara y se repite en cada grabación:

1. **Algo cambia cada 2 a 3 segundos:** zoom de entrada, corte, emoji o grafismo. Nunca una imagen quieta más de 3 s.
2. **Subtítulos palabra por palabra**, centrados en el tercio inferior, con la palabra clave resaltada (en la marca, rojo lacre o marfil sobre fondo).
3. **Números grandes** cuando dice "uno", "dos", "tres", y "Paso 1, 2, 3" cuando hay trámite.
4. **Cifras y páginas oficiales en pantalla:** el monto, el plazo, la norma o la página (www.upme.gov.co en el original) en un recuadro.
5. **Una alerta al inicio** con lo que la persona pierde ("Estás regalando plata") y **una de alivio a mitad** con la duda resuelta ("¿Ya compraste? Igual puedes aplicar").
6. **Cierre con una sola acción** (reenviar, guardar o comentar) y el sticker de la mascota.

En la marca se hace con la paleta propia (azul tinta, marfil, rojo lacre) y pocos emojis: dinámico, no de feria. En el JSON de cada reel, `edicion` lista los grafismos y la palabra en que entran (`en`); el editor y `render_voz.py` usan la misma lista.

## 9. Mascota (sticker)

Versión caricatura de Juan Camilo como abogado: sin gorra, barba canosa, traje azul oscuro, camisa celeste, corbata roja y pañuelo blanco, saludando, con borde marfil de sticker. Elegida por Juan Camilo el 6-dic-2026 (Higgsfield, Nano Banana 2.1, a partir de su foto). Es apoyo de marca, no presentador:

- **Sí:** sticker de cierre de reels (1,5 s, "Sígueme para más"), lámina de cierre de carruseles, historias y stickers de respuesta.
- **No:** presentar reels completos ni explicar normas. La autoridad la pone Juan Camilo real.
- **Licencia:** la animación de prueba del 6-dic-2026 tiene marca de agua de Veo y no se publica. La mascota se genera con el plan de pago de Higgsfield.
- **Sin texto generado por el modelo:** la gorra va lisa; si lleva @hablaelderecho, lo pone el robot o el editor.
- **Archivo:** PNG con fondo transparente en `video/marca/sticker.png` (mínimo 800 px). Si existe, `render_voz.py` lo usa en el cierre y `render_carrusel.py` en la lámina final; si no existe, no pasa nada.
- **Instrucción para Higgsfield (imagen), si hay que rehacerla:** con `video/marca/cara.jpg` como referencia, "Cartoon mascot of the man in the reference photo, short dark brown hair with receding hairline and no hat, full trimmed salt-and-pepper beard with mustache, warm smile, dark navy suit, light blue dress shirt, deep red tie, small white pocket square. Waist-up, three-quarter view, waving with one hand. Clean bold outlines, flat warm colors, soft shading, 2D animation style. Isolated on a plain white background, no text, no watermark." Luego se quita el fondo blanco y se le pone el borde marfil.

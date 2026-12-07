# Cambios recientes de NumLearn

## Actualización de videos de YouTube

Se sustituyeron los identificadores de los siete videos de la portada en
`temario/videos.py`. La configuración está centralizada en el diccionario
`VIDEOS`, con una entrada por unidad (`1` a `7`). Los reproductores se generan
desde `templates/components/unit_video.html`, que construye automáticamente
las direcciones `https://www.youtube.com/embed/ID` y los enlaces para abrir
cada video en YouTube.

Los siete enlaces configurados son los proporcionados para esta actualización:

1. https://youtu.be/Qf77s-X3rog
2. https://youtu.be/Bjk9fhPlq5o
3. https://youtu.be/N-lImZoJzlw
4. https://youtu.be/RUtSno10TgQ
5. https://youtu.be/hbtPGP7AgKY
6. https://youtu.be/PI1B32KvSIY
7. https://youtu.be/K3b5WIGPSAI

Todos los videos comienzan desde el segundo 0. Para cambiar uno en el futuro,
basta con editar el campo `youtube_id` de la unidad correspondiente en
`temario/videos.py`.

## Pie de página

No se añadió ninguna atribución a herramientas de inteligencia artificial en
el pie de página. `templates/components/footer.html` conserva el nombre
NumLearn, la identificación del laboratorio, la carrera y los integrantes
del grupo.


## Transparencia sobre el uso de IA

Se añadió al pie de página del sitio una nota que indica que el desarrollo contó con apoyo de herramientas de inteligencia artificial (IA).

# JoseAbellaG.github.io
Personal website of Jose L. Abella-Gutiérrez: paleoecology, climate research, and the Paleociencia blog archive.

Web personal de Jose L. Abella Gutiérrez: paleoecología, clima y archivo del blog Paleociencia

## Website

- English: https://joseabellag.github.io/
- Español: https://joseabellag.github.io/es/
- Paleociencia: https://joseabellag.github.io/paleociencia/

A static, bilingual personal website. No WordPress, paid hosting, third-party fonts, analytics or JavaScript framework required. GitHub Pages serves the files on the `main` branch, from `/ (root)`.

## Actualizar el contenido

- `content/site.json`: presentación en inglés y español, correo y fotos de portada.
- `content/cv.html`: CV completo. Se mantiene en inglés en ambas versiones.
- `content/archive.json`: los 35 artículos y las 7 páginas de conceptos de Paleociencia, conservados en español.
- `assets/imagenes/`: imágenes guardadas localmente, sin depender del alojamiento de Weebly.
- `assets/site.css`: colores, tipografía y diseño.
- `scripts/build.py`: genera las páginas HTML y el mapa del sitio usando solo la biblioteca estándar de Python 3.

Después de editar el contenido:

```sh
python scripts/build.py
python scripts/check.py
```

Sube también los HTML generados. No hace falta ejecutar Python en GitHub: las páginas ya están generadas. Para cambios puntuales puedes editar el HTML directamente, pero deberás repetir el cambio en el archivo de contenido correspondiente para que no se pierda en la próxima generación.

Para ver la web localmente:

```sh
python -m http.server 8766 --bind 127.0.0.1
```

Abre http://127.0.0.1:8766/. Las rutas de enlaces e imágenes parten de la raíz; abrir `index.html` con doble clic no reproduce correctamente la web.

## CV y contacto

El botón «Print / save PDF» abre la impresión del navegador para guardar el CV como PDF. No requiere generar un archivo PDF separado. El contacto utiliza un enlace de correo, sin formulario ni servicio externo.

## Archivo de Paleociencia

Se han conservado los textos, fechas, imágenes y créditos disponibles en la recuperación de Weebly de octubre de 2026. Los vídeos externos se mantienen como enlaces. El archivo no incluye comentarios ni borradores privados. Los enlaces a los artículos recuperados se han actualizado al nuevo sitio.

Queda un enlace histórico sin contenido recuperado, conservado en `content/legacy-links.json`. No se ha comprobado la vigencia de todos los enlaces a sitios externos. Las posibles páginas ocultas de Weebly y una entrada de menú «Cronología» no se pudieron auditar; sí se incluyen las páginas sobre dataciones relativas y absolutas.

El CV conserva la información de la copia de octubre de 2026; no se han actualizado automáticamente cargos, proyectos o estados de publicación. Revisar estos datos antes de considerarlo actualizado.

No se concede una licencia general sobre las fotografías o el material de terceros: se conservan los créditos incluidos en las publicaciones originales.

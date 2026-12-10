# Guía del proyecto: gestor de música de anime (Python + React/TypeScript)

*Backend Python + frontend React con TypeScript, para desarrollar y ejecutar en Windows y en CachyOS (Hyprland). Documento de planificación, sin código del proyecto.*

**Versión 3.** Respecto a la primera versión se añaden: el trabajo en dos sistemas operativos (sección 4), un tutorial de CachyOS con Hyprland (sección 5), la elección de editor y extensiones (sección 3.5) y, en esta versión, la importación desde MyAnimeList, Excel y CSV (17), los datos de AnimeThemes y la numeración OP/ED (18), los estados y etiquetas (19), la descarga en mp3 con normalización y recorte de silencios (20), el detalle de las funcionalidades de prioridad alta y media (21 y 22), el diseño de ventanas (23), la estructura de carpetas (24), la instalación y el uso del stack (25) y los impactos y decisiones pendientes (26).

## Índice

1. Qué vamos a construir
2. Por qué este stack
3. Stack tecnológico detallado (incluye editor y extensiones)
4. Desarrollo y ejecución en Windows y CachyOS
5. Tutorial: CachyOS con Hyprland
6. Lo que necesitas aprender (en este orden)
7. Arquitectura
8. Integraciones externas
9. Modelo de datos propuesto
10. Persistencia y refresco
11. Tareas en segundo plano
12. Resumen de funcionalidades
13. Hoja de ruta por fases
14. Calidad y buenas prácticas
15. Riesgos y cómo mitigarlos
16. Reservado (antes "Siguientes pasos", ahora sección 27)
17. Importación de listas: AniList, MyAnimeList, Excel y CSV
18. Datos de canciones de AnimeThemes y numeración OP/ED
19. Estados y etiquetas de las canciones
20. Descarga en mp3 y procesamiento de audio
21. Funcionalidades de prioridad alta (en detalle)
22. Funcionalidades de prioridad media (en detalle)
23. Diseño de ventanas (interfaz)
24. Estructura de carpetas
25. Instalación y uso del stack paso a paso
26. Impactos y decisiones pendientes
27. Siguientes pasos

---

## 1. Qué vamos a construir

Una aplicación que no se maneja por consola y que reúne cuatro capacidades:

1. **Lista de anime desde AniList.** Pegas el enlace del perfil de un usuario y la app obtiene su lista de anime, con filtros para cada uno de los estados (viendo, completado, en pausa, abandonado, planeado y repitiendo).
2. **Canciones desde AnimeThemes.** Para los anime que queden tras aplicar los filtros, la app obtiene todas sus canciones con tres datos: **nombre, grupo (o "Unknown") y anime**.
3. **Descarga de listas de YouTube.** Una sección aparte para descargar listas de reproducción.
4. **Datos persistentes y refrescables.** Lo obtenido se guarda en local y se puede actualizar sin perder lo que el usuario haya marcado.

### Capacidades ampliadas (versión 3)

5. **Varias fuentes de lista:** además de AniList, importar desde **MyAnimeList, Excel y CSV** (sección 17).
6. **Numeración de los temas:** mostrar el número de opening o ending de cada anime, por ejemplo *Naruto Shippuden OP16 - Silhouette* (sección 18).
7. **Estados y etiquetas** en la lista de canciones: descargada, no encontrada, no quiero descargarla, etc. (sección 19).
8. **Descarga en mp3** con opciones de **normalizar el audio** y **recortar los silencios** del principio y del final (sección 20).
9. **Funcionalidades de prioridad alta y media** completas: filtros avanzados, plantillas de nombre, historial de cambios y sincronización programada (secciones 21 y 22).

### Requisitos no funcionales

- Que no bloquee la interfaz mientras trabaja (las sincronizaciones y descargas son lentas).
- Que tolere fallos: si una canción o un anime falla, el resto continúa.
- Que respete los límites de peticiones de las APIs externas.
- Que sea local y personal: sin cuentas, sin servidor en internet.
- **Que se pueda desarrollar y ejecutar tanto en Windows (PC de sobremesa) como en CachyOS (portátil)**, con el mismo código y sin versiones separadas.

---

## 2. Por qué este stack

El modelo híbrido separa el programa en dos piezas que se comunican por HTTP:

- **Backend en Python:** hace todo el trabajo (hablar con las APIs, guardar datos, descargar).
- **Frontend en React con TypeScript:** es lo que ves y pulsas.

**Motivos técnicos.** yt-dlp, la herramienta más usada para descargar de YouTube, es una librería de Python, así que se integra directamente. React y TypeScript dan una interfaz moderna con mucho ecosistema. Además, ambas piezas funcionan igual en Windows y en Linux, lo que encaja con tu requisito de usar dos equipos.

**Motivos de empleabilidad.** En una revisión de ofertas de noviembre de 2026 en España, Python era la habilidad más mencionada en el mercado general (alrededor del 29 % de unas 52.000 ofertas tech). En ofertas junior concretas, React con TypeScript aparecía a menudo junto a un backend en Python, Java o .NET. Este proyecto demuestra justo esa combinación. Es una observación sobre muestras de ofertas, no una estadística exacta, y las ofertas junior son un segmento pequeño y competido. Trabajar en Windows y en Linux es además una habilidad útil en sí misma.

**Rust y C.** No aportan ventaja en este proyecto, porque trabaja con red y disco, no con cómputo ni memoria. Conviene aprenderlos en otro proyecto más enfocado en sistemas.

---

## 3. Stack tecnológico detallado

Como Python y React/TypeScript no son tus tecnologías habituales, cada pieza viene con una explicación de para qué sirve.

### 3.1 Backend (Python)

| Pieza | Para qué sirve |
|---|---|
| **Python** | Lenguaje del backend. Usa la **misma versión menor en ambos equipos** (en Windows ya tienes la 3.14), comprobando antes de añadir cada librería que la soporta. |
| **uv** | Gestor de entornos, dependencias y versiones de Python. Funciona igual en Windows y Linux y evita depender del Python del sistema. |
| **FastAPI** | Framework web que expone la API que consumirá el frontend. Genera sola la documentación interactiva y un contrato OpenAPI. |
| **Uvicorn** | Servidor que ejecuta FastAPI. |
| **Pydantic** | Define y valida la forma de los datos (entrada, salida y respuestas de las APIs externas). |
| **httpx** | Cliente HTTP asíncrono para llamar a AniList y AnimeThemes. |
| **SQLite** | Base de datos en un único archivo. Ideal para una app local y personal. |
| **SQLModel o SQLAlchemy** | Capa para trabajar con la base de datos con objetos en lugar de SQL a mano. SQLModel es más sencillo; SQLAlchemy es más estándar en empresas. |
| **Alembic** | Migraciones: cambios versionados del esquema de la base de datos. |
| **platformdirs** | Calcula la carpeta correcta para datos y configuración en cada sistema operativo. |
| **yt-dlp + FFmpeg** | Descarga de YouTube y conversión a mp3 con metadatos. yt-dlp se instala como dependencia de Python; FFmpeg es un programa externo que hay que instalar en cada equipo. |
| **mutagen** | Escribe las etiquetas ID3 y la portada de los mp3. |
| **rapidfuzz** | Comparación aproximada de títulos (importación por título, detección de duplicados, escaneo de la biblioteca). |
| **openpyxl y el módulo csv** | Lectura de archivos Excel y CSV. |
| **Un detector de codificación** (por ejemplo charset-normalizer) | Adivina la codificación de los CSV (UTF-8, Windows-1252...). |
| **APScheduler** (comprueba la versión estable vigente) | Planificador de sincronizaciones programadas dentro de la aplicación. |
| **import-linter** | Comprueba en la integración continua que las capas de la arquitectura no se saltan las reglas. |
| **pytest** | Pruebas automáticas. |
| **respx o vcr** | Simulan las APIs externas en las pruebas, para no depender de internet. |
| **Ruff y mypy** | Formato/lint y comprobación de tipos. Sirven para que el código sea consistente. |

### 3.2 Frontend (React + TypeScript)

| Pieza | Para qué sirve |
|---|---|
| **TypeScript** | JavaScript con tipos. Detecta errores antes de ejecutar. |
| **Node.js (versión LTS) y pnpm o npm** | Entorno para ejecutar las herramientas del frontend y gestor de paquetes. Misma versión en ambos equipos. |
| **React** | Biblioteca para construir la interfaz con componentes reutilizables. |
| **Vite** | Herramienta que arranca el proyecto de desarrollo y lo compila. |
| **React Router** | Navegación entre secciones (Perfil, Anime, Canciones, YouTube, Ajustes). |
| **TanStack Query** | Gestiona las peticiones al backend: caché, recarga, estados de carga y error. Es la pieza que más trabajo te quita. |
| **Zustand** | Estado global ligero para lo que no viene del servidor (filtros activos, preferencias de interfaz). |
| **TanStack Table** | Tablas con ordenación, filtrado y paginación. |
| **TanStack Virtual** | Desplazamiento virtualizado: muestra solo las filas visibles, necesario para listas de miles de canciones. |
| **Tailwind CSS + una librería de componentes** (shadcn/ui o Mantine) | Estilos y componentes ya hechos. |
| **React Hook Form + Zod** | Formularios y validación. |
| **openapi-typescript** | Genera los tipos del frontend a partir del contrato OpenAPI del backend, de modo que ambos lados no se desincronizan. |
| **Vitest y Playwright** | Pruebas unitarias y de extremo a extremo. |

### 3.3 Herramientas transversales (para trabajar en dos equipos)

| Herramienta | Para qué sirve |
|---|---|
| **Git + un repositorio remoto** (GitHub o GitLab) | Es el único mecanismo para pasar el código de un equipo a otro. |
| **Un ejecutor de tareas multiplataforma** (por ejemplo `just`, o los scripts de npm/uv) | Define comandos como "arrancar", "probar" o "formatear" una sola vez y que valgan en PowerShell y en la shell de Linux. Un Makefile no funciona de forma nativa en Windows. |
| **.editorconfig y .gitattributes** | Fijan la codificación y los saltos de línea para que ambos equipos escriban igual. |
| **Archivos de versión** (`.python-version` y `.nvmrc`) | Indican qué versión de Python y de Node usa el proyecto. |
| **Archivos de bloqueo** (los lockfiles de uv y de pnpm/npm) | Garantizan que ambos equipos instalen exactamente las mismas dependencias. Se suben al repositorio. |
| **GitHub Actions con matriz Windows + Linux** | Ejecuta las pruebas en ambos sistemas en cada cambio (ver sección 4.7). |

### 3.4 Cómo conseguir que no sea "una app de consola"

El backend es un proceso que corre en segundo plano, pero el usuario no interactúa con una terminal. Hay tres niveles de acabado, de menos a más trabajo:

1. **Desarrollo:** el backend y el frontend se arrancan por separado y se usa en el navegador. Es lo que harás mientras construyes.
2. **Uso diario:** el backend sirve también el frontend ya compilado y se abre en el navegador en una dirección local. Se puede automatizar con un lanzador en cada sistema (un acceso directo en Windows y una entrada de menú en Linux).
3. **Aplicación de escritorio:** una ventana propia que envuelve la interfaz (por ejemplo con pywebview, o con Tauri/Electron lanzando el backend empaquetado). Es un paso final opcional y, con dos sistemas operativos, es donde más problemas de compatibilidad aparecen (sección 4.6). Conviene dejarlo para cuando todo lo demás funcione.

### 3.5 Editor de código y extensiones

#### Decisión: VS Code para todo

Se recomienda **Visual Studio Code para el backend y el frontend**:

- **Un solo editor para las dos mitades.** El proyecto mezcla Python y TypeScript/React, y VS Code maneja ambos a la vez, con un único proyecto abierto y una sola terminal.
- **Mismo editor en los dos equipos.** Funciona igual en Windows y en CachyOS, y la configuración se puede compartir (ver más abajo).
- **Menos curva de aprendizaje.** Ya vas a aprender Python, React, TypeScript, Git y un sistema operativo nuevo; conviene reducir las herramientas nuevas.
- **Empleabilidad.** Es el editor más extendido y se da por supuesto en casi cualquier empresa.

**Cuándo tendría sentido PyCharm:** si valoras su refactorización y su depurador, más potentes en Python, o si más adelante te enfocas en Python puro. Para el frontend necesitarías otro editor o su edición de pago, y moverte entre dos ventanas. Como los planes de JetBrains han cambiado en los últimos años, comprueba qué incluye hoy la versión gratuita. Una opción razonable es empezar con VS Code y probar PyCharm una semana cuando el proyecto esté avanzado.

#### Qué versión instalar en cada sistema

| Sistema | Recomendación | Motivo |
|---|---|---|
| **Windows** | VS Code de Microsoft. | Es la versión estándar. |
| **CachyOS** | VS Code de Microsoft desde el AUR (`visual-studio-code-bin`), para tener lo mismo que en Windows. | El paquete `code` de los repositorios oficiales es **Code - OSS**, la versión abierta. Usa otro catálogo de extensiones (Open VSX), donde no están algunas de Microsoft (Pylance, Dev Containers, las extensiones de Remote), y no incluye Settings Sync. |

Si prefieres Code - OSS, es perfectamente usable: sustituye Pylance por basedpyright y comparte la configuración mediante el repositorio, como se explica a continuación.

#### Compartir la configuración del editor mediante el repositorio

En lugar de depender solo de la sincronización de ajustes del editor, versiona una carpeta `.vscode` dentro del proyecto con dos archivos:

- **`extensions.json`:** la lista de extensiones recomendadas. Al abrir el proyecto en cualquier equipo, el editor propone instalarlas todas.
- **`settings.json`:** los ajustes del proyecto, de modo que ambos equipos se comporten igual:
  - Formatear al guardar.
  - Ruff como formateador de Python, y Prettier para TypeScript, JSON y CSS.
  - Organizar importaciones al guardar.
  - Edición enlazada de etiquetas en JSX/HTML (renombrar una etiqueta de apertura renombra la de cierre; está integrada en el editor y evita instalar una extensión).
  - **No fijar la ruta del intérprete de Python.** Cambia entre sistemas (en Windows el entorno virtual lo coloca en una carpeta y en Linux en otra); el editor detecta el entorno `.venv` que crea uv por sí solo.

Esto es un buen elemento de portafolio: quien clone el repositorio tiene el entorno del editor listo.

> Los identificadores de las extensiones (el texto entre comillas inversas) se pueden pegar en el buscador de extensiones. Compruébalos al instalar, porque los editores de extensiones a veces cambian de nombre o las retiran.

#### A. Extensiones generales (valen para cualquier proyecto)

| Extensión | Para qué sirve |
|---|---|
| **Prettier - Code formatter** (`esbenp.prettier-vscode`) | Formatea automáticamente TypeScript, JavaScript, JSON, CSS, HTML y Markdown. Elimina las discusiones de estilo. |
| **ESLint** (`dbaeumer.vscode-eslint`) | Detecta errores y malas prácticas en TypeScript/React mientras escribes. Reparto de funciones: Prettier formatea y ESLint avisa de errores; no dejes que ESLint formatee también. |
| **EditorConfig for VS Code** (`editorconfig.editorconfig`) | Aplica el archivo `.editorconfig` (saltos de línea, indentación) en ambos sistemas. |
| **Error Lens** (`usernamehw.errorlens`) | Muestra los errores y avisos en la misma línea del código, sin tener que pasar el ratón. Muy útil mientras se aprende. |
| **GitLens** (`eamodio.gitlens`) | Muestra quién cambió cada línea y cuándo. Parte de sus funciones es de pago; la base gratuita basta. |
| **Git Graph** (`mhutchie.git-graph`) | Visualiza ramas y commits como un gráfico. Ayuda mucho a entender Git. |
| **Code Spell Checker** (`streetsidesoftware.code-spell-checker`) + **diccionario en español** (`streetsidesoftware.code-spell-checker-spanish`) | Detecta erratas en nombres, comentarios y documentación. |
| **Material Icon Theme** (`pkief.material-icon-theme`) | Iconos por tipo de archivo; facilita localizar archivos en un proyecto con dos lenguajes. |
| **Markdown All in One** (`yzhang.markdown-all-in-one`) y **markdownlint** (`davidanson.vscode-markdownlint`) | Edición, vista previa y revisión de los documentos en markdown, como esta guía y el README. |
| **YAML** (`redhat.vscode-yaml`) | Validación y ayuda para los archivos YAML, como los de GitHub Actions. |
| **Even Better TOML** (`tamasfe.even-better-toml`) | Soporte para TOML, el formato de la configuración de Python (`pyproject.toml`). |

#### B. Extensiones para el backend (Python)

| Extensión | Para qué sirve |
|---|---|
| **Python** (`ms-python.python`) | La base: selección del entorno, ejecución, pruebas con pytest en el panel de pruebas y depuración. Incluye el depurador. |
| **Ruff** (`charliermarsh.ruff`) | Formato y análisis de estilo rapidísimos. **Sustituye a Black, isort, Flake8 y Pylint**, así que no instales esos. |
| **Pylance** (`ms-python.vscode-pylance`) | Autocompletado y comprobación de tipos. Solo está en la versión de Microsoft del editor. |
| **basedpyright** (`detachhead.basedpyright`) | Alternativa a Pylance que funciona también en Code - OSS. Instala **uno u otro**, no los dos. |
| **SQLite Viewer** (`qwtel.sqlite-viewer`) | Abre el archivo de la base de datos dentro del editor para ver las tablas y comprobar qué guarda la app. Muy útil en este proyecto. |
| **REST Client** (`humao.rest-client`) *(opcional)* | Prueba peticiones HTTP desde archivos del editor. FastAPI ya trae una interfaz de pruebas en el navegador, así que solo hace falta si quieres dejar peticiones de ejemplo en el repositorio. |

Nota sobre mypy: en la guía se propone mypy para comprobar tipos. Con Pylance o basedpyright ya tienes esa comprobación en el editor, así que lo razonable es **usar uno solo de ellos en el editor y dejar mypy para la integración continua** (o prescindir de mypy). Dos comprobadores a la vez duplican avisos y pueden contradecirse.

#### C. Extensiones para el frontend (React + TypeScript)

TypeScript ya viene integrado en el editor; no necesita extensión.

| Extensión | Para qué sirve |
|---|---|
| **Prettier** y **ESLint** | Ver sección A. Son las dos más importantes del frontend. |
| **Tailwind CSS IntelliSense** (`bradlc.vscode-tailwindcss`) | Autocompleta y explica las clases de Tailwind. Solo si usas Tailwind. |
| **Pretty TypeScript Errors** (`yoavbls.pretty-ts-errors`) | Presenta los errores de TypeScript de forma legible. Recomendable mientras aprendes, porque esos errores pueden ser muy largos. |
| **Vitest** (`vitest.explorer`) | Ejecuta y depura las pruebas del frontend desde el panel de pruebas. |
| **Playwright Test for VSCode** (`ms-playwright.playwright`) | Ejecuta y depura las pruebas de extremo a extremo y ayuda a grabarlas. |
| **i18n Ally** (`lokalise.i18n-ally`) *(opcional)* | Gestión de traducciones, solo si añades internacionalización. |

#### D. Extensiones específicas de este proyecto

| Extensión | Para qué sirve en este proyecto |
|---|---|
| **GitHub Actions** (`github.vscode-github-actions`) | Muestra el estado de la integración continua (matriz Windows + Linux) y valida los archivos de los flujos de trabajo. |
| **SQLite Viewer** | Inspeccionar la base de datos local (ver sección B). |
| **Just** (`nefrob.vscode-just-syntax`) *(solo si eliges `just`)* | Resaltado de sintaxis del archivo del ejecutor de tareas. |
| **Even Better TOML** y **YAML** | Configuración de Python (`pyproject.toml`) y de la integración continua. |
| **Docker** (`ms-azuretools.vscode-docker`) y **Dev Containers** (`ms-vscode-remote.remote-containers`) *(opcionales)* | Solo si añades Docker como extra. Son de Microsoft, y por tanto no están en Code - OSS. |

#### E. Opcionales según tus preferencias

| Extensión | Comentario |
|---|---|
| **Todo Tree** (`gruntfuggly.todo-tree`) | Lista los comentarios TODO del proyecto. |
| **Paquete de idioma en español** (`ms-ceintl.vscode-language-pack-es`) | Interfaz del editor en español. Valora usar la interfaz en inglés, porque la documentación y los mensajes de error que encontrarás están en inglés. |
| **Asistentes de IA** | Hay extensiones de autocompletado y de chat. Para aprender, conviene no dejar que escriban todo por ti; úsalos para preguntar y revisar, no para saltarte los conceptos de la sección 6. |

#### F. Extensiones que no hace falta instalar

- **Black, isort, Flake8, Pylint:** las sustituye Ruff.
- **Live Server:** Vite ya trae su propio servidor de desarrollo con recarga.
- **Una extensión de renombrado automático de etiquetas:** el editor lo hace con la edición enlazada.
- **Dos formateadores para el mismo lenguaje:** causan conflictos al guardar.

Menos extensiones significan un editor más rápido y menos problemas. Empieza con las de las secciones A, B, C y la de SQLite, y añade el resto cuando las necesites.

---

## 4. Desarrollo y ejecución en Windows y CachyOS

Tu requisito es poder **programar** y **ejecutar** el proyecto en ambos equipos. La buena noticia es que Python, Node, SQLite, FastAPI y React son multiplataforma. Las dificultades vienen de unos pocos puntos concretos, y casi todos se resuelven con disciplina desde el primer día.

### 4.1 Principios

1. **Un solo código para los dos sistemas.** Nada de ramas o carpetas por sistema operativo.
2. **Lo específico de cada sistema se aísla** en una pequeña parte del backend (carpetas de datos, localización de FFmpeg, lanzador) y en la configuración, nunca repartido por la lógica.
3. **El código viaja por Git; los datos no.** La base de datos y los archivos descargados se quedan en cada equipo.
4. **Se prueba en ambos sistemas desde el principio**, no al final.

### 4.2 Diferencias que suelen romper cosas

| Tema | Windows | Linux (CachyOS) | Qué hacer |
|---|---|---|---|
| **Rutas** | Letras de unidad y barras invertidas (`C:\...`) | Una sola raíz y barras normales (`/home/...`) | Usar siempre las herramientas de rutas de Python (pathlib) y nunca construir rutas uniendo texto. El frontend nunca maneja rutas; lo hace el backend. |
| **Carpetas de datos y configuración** | Dentro de AppData | Dentro de `~/.local/share` y `~/.config` | Calcularlas con platformdirs, nunca escribirlas a mano. |
| **Nombres de archivo** | Prohíbe `< > : " / \ \| ? *`, nombres reservados (CON, NUL...), puntos o espacios finales y limita la longitud de ruta por defecto | Solo prohíbe `/` y el carácter nulo | Los títulos de canciones suelen llevar `:` `?` o `/`. Tener **una única función de limpieza de nombres** y usarla en ambos sistemas, para que los archivos creados en uno se puedan copiar al otro. |
| **Mayúsculas y minúsculas** | No distingue | Distingue | Poner todos los nombres de archivos y carpetas del proyecto en minúsculas. Un import con otra capitalización funciona en Windows y falla en Linux. |
| **Saltos de línea** | CRLF | LF | Forzar LF en el repositorio con `.gitattributes` y `.editorconfig`. |
| **Permisos de ejecución** | No existen | Los scripts necesitan permiso de ejecución | Git guarda ese permiso; marcar los scripts desde Linux o evitar scripts de shell usando el ejecutor de tareas. |
| **Shell** | PowerShell | fish (por defecto en CachyOS), bash o zsh | No depender de scripts de shell propios. Con uv, `uv run` ejecuta comandos sin tener que activar el entorno virtual, que se activa de forma distinta en cada shell. |
| **Python del sistema** | Instalador normal | Gestionado por pacman y actualizado con el sistema; Arch impide instalar paquetes de pip globalmente | Trabajar siempre con un entorno virtual y que uv fije la versión. No tocar el Python del sistema. |
| **Programas externos (FFmpeg)** | Se instala con winget o a mano | Se instala con pacman | La app debe detectar si FFmpeg está disponible y mostrar un mensaje claro si no. Documentar la instalación en ambos sistemas. |
| **Dependencias con código nativo** | Pueden fallar si no hay versión precompilada para tu Python | Requieren herramientas de compilación | Antes de añadir una librería, comprobar que soporta tu versión de Python en ambos sistemas. |
| **Cortafuegos** | Puede mostrar un aviso al abrir un puerto | Normalmente no | Hacer que el backend escuche solo en la dirección local (127.0.0.1), no en toda la red. |
| **Carpetas sincronizadas en la nube** | OneDrive puede interferir con SQLite y con `node_modules` | Menos habitual | No poner el proyecto ni la base de datos en carpetas sincronizadas. |

### 4.3 Dos entornos idénticos

Objetivo: que `git clone` + instalar dependencias dé el mismo resultado en ambos equipos.

| Elemento | Cómo se consigue |
|---|---|
| Versión de Python | `.python-version` + uv, que descarga esa versión si no la tienes. |
| Dependencias de Python | Lockfile de uv versionado en Git. |
| Versión de Node | `.nvmrc` + un gestor de versiones de Node que exista en ambos sistemas (fnm o similar). |
| Dependencias del frontend | Lockfile de pnpm o npm versionado en Git. |
| FFmpeg y Git | Se instalan a nivel de sistema; se documenta cómo en cada sistema. |
| Comandos habituales | Un único ejecutor de tareas con los mismos nombres en ambos equipos. |
| Formato y estilo | Ruff, el formateador del frontend y EditorConfig con la misma configuración. |

Conviene crear dos archivos de ayuda en el repositorio, **`docs/instalacion-windows.md`** y **`docs/instalacion-cachyos.md`**, con los pasos exactos. Si algún día reinstalas un equipo, tendrás la receta.

### 4.4 Flujo de trabajo entre los dos equipos

- **Código:** commits pequeños y frecuentes, `pull` antes de empezar a trabajar y `push` al terminar. No copies el proyecto por USB ni por la nube.
- **Base de datos y descargas:** quedan fuera de Git (en `.gitignore`). Cada equipo tiene su propia base de datos.
- **Cómo compartir datos entre equipos**, de más a menos recomendable:
  1. **Volver a sincronizar desde AniList en cada equipo.** Los datos remotos se regeneran solos.
  2. **Exportar e importar los datos locales** (marcas de "la tengo", notas, listas de YouTube) en un archivo JSON. Es una función que merece subir de prioridad por este requisito.
  3. **Sincronizar la carpeta de datos con una herramienta como Syncthing.** Solo es seguro si la app está cerrada en ambos equipos, porque SQLite no tolera bien dos escrituras simultáneas. No recomendado como primera opción.
- **Ajustes por equipo:** las rutas (carpeta de descargas, carpeta de tu biblioteca de mp3) son distintas en cada máquina. Deben guardarse por equipo y no en los datos que se comparten.
- **Un editor en ambos:** cualquier editor sirve en los dos sistemas; si usas uno con sincronización de ajustes, tendrás la misma configuración.

### 4.5 Ejecución en cada sistema

- **Modo desarrollo (igual en ambos):** se arrancan el backend (con recarga automática) y el servidor de desarrollo del frontend, cada uno en su terminal. El frontend reenvía las peticiones a la API al backend, lo que evita problemas de CORS.
- **Modo uso diario (igual en ambos):** el backend sirve el frontend compilado y abres el navegador en la dirección local. En Windows se puede crear un acceso directo; en CachyOS, una entrada de menú de aplicaciones y, si quieres que arranque con la sesión, un servicio de usuario.
- **Ventana de escritorio (opcional):** pywebview usa WebView2 en Windows (incluido en Windows 11) y componentes de WebKitGTK o Qt en Linux, que hay que instalar aparte. Tauri también necesita WebKitGTK en Linux. Funciona bajo Hyprland, pero es un punto donde esperar problemas. **Recomendación:** que el modo navegador sea la base en ambos sistemas.

### 4.6 Empaquetado

Los empaquetadores como PyInstaller **no pueden generar el ejecutable de otro sistema operativo**: el `.exe` se construye en Windows y el binario de Linux se construye en Linux. Tienes dos caminos: construir en cada equipo, o hacer que las GitHub Actions construyan ambos (sección 4.7). Déjalo para la fase final.

### 4.7 Integración continua con matriz Windows + Linux

Configura GitHub Actions para que, en cada cambio, ejecute formato, tipos y pruebas **en un runner de Windows y otro de Linux**. Así detectas un error específico de un sistema aunque ese día solo estés usando el otro equipo. Incluye pruebas específicas para la limpieza de nombres de archivo y el manejo de rutas. Es además un buen elemento de portafolio.

---

## 5. Tutorial: CachyOS con Hyprland

> **Nota importante.** Esta sección se basa en la wiki oficial de CachyOS (página de Hyprland, actualizada en noviembre de 2026). CachyOS cambia sus configuraciones con frecuencia (por ejemplo, el paso de la versión 4 a la 5 de su shell Noctalia y el formato de configuración en Lua de Hyprland), así que **comprueba siempre los atajos en tu propio archivo `binds.lua` y en la wiki**. Los comandos de esta sección son de sistema, no código del proyecto.

### 5.1 Qué es cada cosa

- **Linux** es la familia de sistemas operativos; una **distribución** es una versión concreta con sus programas y su forma de actualizarse.
- **CachyOS** es una distribución basada en Arch Linux, centrada en rendimiento. Es de tipo **rolling release**: no hay versiones grandes cada cierto tiempo, sino actualizaciones continuas.
- **Hyprland** es un **compositor de Wayland con ventanas en mosaico (tiling)**. La propia wiki de CachyOS aclara que **no es un entorno de escritorio completo**: gestiona ventanas, pero el resto (barra, menú, notificaciones) lo aporta otra capa.
- **Wayland** es el sistema que dibuja las ventanas (el sucesor de X11). Las aplicaciones antiguas funcionan mediante una capa de compatibilidad.
- **Noctalia** es la capa de interfaz (barra, lanzador de aplicaciones, centro de control, notificaciones) que usa la configuración de CachyOS para Hyprland.
- **UWSM** es el gestor de sesión; en la pantalla de inicio de sesión verás algo como "Hyprland (UWSM)".
- **Mosaico (tiling):** las ventanas se colocan solas sin solaparse y se manejan sobre todo con el teclado. También puedes poner una ventana en modo flotante.

### 5.2 Los primeros 30 minutos

1. **Actualiza el sistema** (ver 5.5). Es lo primero en cualquier instalación nueva.
2. **Conecta la red** desde el centro de control (`Super + X`) o la barra.
3. **Distribución del teclado:** edita el archivo de entrada de Hyprland (ver 5.4) y añade tu distribución (por ejemplo `es`).
4. **Sensibilidad del touchpad:** en ese mismo archivo ajusta la sensibilidad y el desplazamiento natural a tu gusto.
5. **Pantalla del portátil:** con `hyprctl monitors` ves el nombre de tu pantalla; la escala y la resolución se ajustan en la configuración de monitores. Si el texto se ve muy pequeño, sube la escala.
6. **Ajustes de Noctalia:** `Super + Z`. La wiki recomienda activar las plantillas de color para las aplicaciones que uses.
7. **Aprende los atajos de la sección 5.3.** Los primeros días te pesarán, pero se interiorizan rápido.

### 5.3 Atajos esenciales

`Super` es la tecla de Windows. Lista según la wiki de CachyOS; revísala en `binds.lua`.

**Aplicaciones y sistema**

| Acción | Atajo |
|---|---|
| Abrir terminal | Super + Return |
| Abrir lanzador de aplicaciones | Super + Space |
| Abrir gestor de archivos | Super + E |
| Abrir navegador | Super + W |
| Abrir editor | Super + T |
| Abrir calculadora | Super + C |
| Ajustes de Noctalia | Super + Z |
| Centro de control (red, volumen, etc.) | Super + X |
| Bloquear pantalla | Super + L |
| Menú de sesión (apagar, cerrar sesión...) | Super + Alt + C |
| Monitor del sistema (btop) | Ctrl + Shift + Esc |

**Ventanas**

| Acción | Atajo |
|---|---|
| Cerrar ventana | Super + Q |
| Forzar cierre (mantén y haz clic en la ventana) | Super + Esc |
| Cambiar entre flotante y mosaico | Super + Alt + Space |
| Pantalla completa | Super + F |
| Maximizar | Super + D |
| Cambiar dirección de división | Super + J |
| Mover el foco entre ventanas | Super + flechas |
| Mover la ventana | Super + Shift + flechas |
| Cambiar de ventana | Alt + Tab |
| Selector de ventanas | Super + Tab |
| Mover ventana con el ratón | Super + clic izquierdo y arrastrar |
| Redimensionar con el ratón | Super + clic derecho y arrastrar |

**Espacios de trabajo**

En esta configuración los espacios de trabajo se organizan **por monitor** (por defecto, 3 por monitor).

| Acción | Atajo |
|---|---|
| Ir a un espacio de trabajo (relativo al monitor actual) | Super + Ctrl + número |
| Siguiente o anterior espacio de trabajo | Super + Ctrl + flecha derecha o izquierda |
| Mover la ventana a un espacio de trabajo | Super + Shift + Ctrl + número |
| Espacio especial (bloc de notas / scratchpad) | Super + S |
| Mover la ventana al espacio especial | Super + Shift + S |
| Ir a un monitor | Super + número |

Ojo: en esta configuración `Super + número` cambia de **monitor**, no de espacio de trabajo. Con un solo monitor, como en un portátil sin pantalla externa, usa `Super + Ctrl + número`.

**Utilidades**

| Acción | Atajo |
|---|---|
| Captura de pantalla con anotación | Print |
| Historial del portapapeles | Super + V |
| Historial de notificaciones | Super + A |
| Menú de fondos de pantalla | Super + Shift + W |
| Selector de color | Super + P |
| Aumentar o reducir zoom | Super + más / Super + menos |

### 5.4 Dónde está la configuración

Todo son archivos de texto, lo que permite versionarlos con Git y llevarlos a otro equipo.

| Ubicación | Qué contiene |
|---|---|
| `~/.config/hypr/config/monitors.lua` | Configuración de monitores (resolución, frecuencia, escala). |
| `~/.config/hypr/config/variables.lua` | Variables como los monitores asignados y el número de espacios de trabajo por monitor (máximo 10). |
| Archivo de entrada (`input.lua` o `inputs.lua`, el nombre cambia según la versión) | Teclado, touchpad y sensibilidad. |
| `~/.config/hypr/config/binds.lua` | **Todos los atajos.** Aquí puedes cambiar la tecla Super. |
| `~/.config/hypr/config/windowrules.lua` | Reglas de comportamiento de ventanas concretas. |
| `~/.config/hypr/config/workspaces.lua` | Ajustes de espacios de trabajo. |
| `~/.config/hypr/config/environment.lua` | Variables de entorno de Hyprland. |
| `~/.config/hypr/config/autostart.lua` | Programas que arrancan con la sesión. |
| `~/.config/uwsm/env` | Variables de entorno globales de tu usuario (tema del cursor, Qt, etc.). Es el sitio preferido si usas UWSM. |
| `~/.config/noctalia/config.toml` | Valores por defecto de la interfaz de CachyOS; la wiki indica que normalmente no hace falta tocarlo. |

**Consejos:** haz una copia antes de editar un archivo, cambia una cosa cada vez y, si usaste Btrfs al instalar, aprovecha las instantáneas (la wiki tiene una página sobre ello). La wiki de Hyprland (`wiki.hypr.land`) explica todas las opciones.

### 5.5 Gestión de software y actualizaciones

- **pacman** es el gestor de paquetes de Arch y CachyOS.
  - Actualizar todo el sistema: `sudo pacman -Syu`.
  - Buscar un paquete: `pacman -Ss nombre`.
  - Instalar: `sudo pacman -S nombre`.
  - Desinstalar con sus dependencias huérfanas: `sudo pacman -Rns nombre`.
- **AUR** es el repositorio de la comunidad con paquetes que no están en los repositorios oficiales. CachyOS incluye el cliente **yay** (lo indica el repositorio de configuración de Hyprland). Los paquetes del AUR los sube cualquier persona, así que **revisa qué instalas**.
- **Flatpak** es otra opción para aplicaciones de escritorio aisladas del sistema, si prefieres no usar el AUR.
- **Regla de oro del rolling release:** actualiza con regularidad (por ejemplo, una vez por semana) y **no hagas actualizaciones parciales**: no sincronices la lista de paquetes sin actualizar el sistema entero antes de instalar algo. Antes de una actualización grande, lee las noticias de Arch Linux y de CachyOS por si requieren algún paso manual.
- **Después de actualizar** la configuración de CachyOS para Hyprland, la wiki indica comparar tus archivos con los nuevos con una herramienta de fusión (meld), para no perder tus cambios.

### 5.6 La shell

CachyOS suele traer **fish** por defecto (la wiki lo usa en sus ejemplos y menciona zsh como alternativa). Es más cómoda que bash (autocompletado y sugerencias), pero **no es compatible con la sintaxis de bash**: si copias comandos de internet con variables o bucles, pueden fallar. En ese caso, ejecútalos con bash. Con uv no tendrás que activar entornos virtuales a mano, lo que evita el problema más habitual.

### 5.7 Archivos y discos

- Tu carpeta personal es `/home/tu-usuario` (también escrita `~`). No hay letras de unidad: los discos adicionales se "montan" en una carpeta.
- Para montar discos de forma automática al arrancar, la wiki tiene una guía ("Automounting Additional Drives").
- Los nombres de archivos distinguen mayúsculas y minúsculas.

### 5.8 Preparar el entorno de desarrollo en el portátil

1. **Actualiza el sistema** (5.5).
2. **Instala** desde los repositorios (comprueba nombres con `pacman -Ss`): git, ffmpeg, uv, nodejs y un gestor de paquetes de Node, y el ejecutor de tareas que elijas. Las herramientas de compilación (`base-devel`) suelen venir ya instaladas.
3. **Configura Git:** tu nombre, tu correo y una clave SSH para el repositorio remoto.
4. **Elige un editor.** En los repositorios oficiales tienes Code - OSS; también hay editores ligeros o de terminal. Si algún programa se ve borroso bajo Wayland, es un problema conocido de escalado y tiene arreglos específicos por aplicación.
5. **Clona el proyecto** en una carpeta sin sincronización en la nube y sigue `docs/instalacion-cachyos.md`.
6. **Navegador:** abre la dirección local de la app (por ejemplo, la del servidor de Vite durante el desarrollo).

### 5.9 Problemas típicos

| Problema | Qué probar |
|---|---|
| Un atajo no funciona | Confirmar en `binds.lua` y comprobar la distribución del teclado. |
| La interfaz (barra, lanzador) no carga tras actualizar | Reiniciar una vez más; la wiki lo indica como solución habitual. |
| El historial del portapapeles no se conserva al reiniciar | Necesita un almacén de secretos (la wiki explica cómo configurar KWallet). |
| Tras cada captura se abre el editor de anotaciones | Guardar con Ctrl + S o copiar con Ctrl + C; en los ajustes de Noctalia puedes elegir copiar o guardar sin abrirlo. |
| Cambiar el navegador por defecto | Se hace con `xdg-settings` indicando el archivo `.desktop` del navegador. |
| Aplicaciones de Qt con aspecto distinto | La wiki propone un paquete alternativo del AUR para el tema. |
| Algo se rompió tras tocar la configuración | Restaurar la copia o la instantánea, o comparar con los archivos originales de `/etc/skel/.config/hypr`. |

**Dónde pedir ayuda:** la wiki de CachyOS, su foro y su Discord, y la wiki de Hyprland. Al preguntar, indica tu versión de la configuración (v4 o v5 de Noctalia) y qué cambiaste.

### 5.10 Plan de aprendizaje para la primera semana

| Día | Objetivo |
|---|---|
| 1 | Actualizar, configurar teclado y touchpad, y aprender abrir/cerrar aplicaciones y ventanas. |
| 2 | Practicar mosaico, modo flotante y mover ventanas con el teclado y con el ratón. |
| 3 | Espacios de trabajo y espacio especial. Organizar "un espacio para el editor, otro para el navegador, otro para la terminal". |
| 4 | Instalar software con pacman y probar una vez el AUR. |
| 5 | Leer `binds.lua` y `variables.lua` sin cambiar nada; después, hacer un cambio pequeño y reversible. |
| 6 | Instalar el entorno de desarrollo y clonar el proyecto. |
| 7 | Repasar problemas, hacer una copia de la configuración en un repositorio personal. |

---
## 6. Lo que necesitas aprender (en este orden)

Pensado para quien no domina ninguna de las dos tecnologías.

**Terminal y Linux (nuevo con dos sistemas):**
- Moverte por carpetas, copiar, mover y borrar archivos desde la terminal, y leer rutas de Linux.
- Qué son los permisos de archivos y para qué sirve `sudo`.
- Instalar y actualizar software con pacman.

**Git (imprescindible con dos equipos):**
- Clonar, commit, push y pull; ramas y resolución de conflictos.
- Qué va y qué no va al repositorio (`.gitignore`, `.gitattributes`).

**Python (lo mínimo para empezar):**
- Entornos virtuales y dependencias con uv.
- Tipos (type hints), clases de datos y módulos.
- **async/await**: es el concepto más importante, porque el backend espera mucho a la red y no debe bloquearse.
- Manejo de excepciones y registro de eventos (logging).
- Manejo de rutas con pathlib.

**Web y APIs:**
- Qué es una petición HTTP, códigos de estado y JSON.
- Diferencia entre REST y GraphQL (AniList usa GraphQL; AnimeThemes usa REST).
- Qué es un límite de peticiones y cómo se respeta.

**Bases de datos:**
- SQL básico, claves primarias y foráneas, relaciones uno a muchos y muchos a muchos.
- Qué es una migración.

**JavaScript/TypeScript y React:**
- Fundamentos de JavaScript moderno (funciones flecha, módulos, promesas).
- Tipos de TypeScript: interfaces, uniones y genéricos básicos.
- React: componentes, props, **estado** (useState) y **efectos** (useEffect). Con TanStack Query, necesitarás useEffect mucho menos de lo habitual.

**Audio y archivos:**
- Qué es un formato con pérdida, la tasa de bits y el volumen percibido (LUFS).
- Etiquetas ID3 y portadas.
- Uso básico de FFmpeg y de la terminal para entender qué hace la aplicación por debajo.
- Codificaciones de texto (UTF-8 y Windows-1252) y formatos CSV y Excel.

**Orden sugerido:** terminal y Git → Python y async → HTTP/APIs → SQL → FastAPI → TypeScript → React → conectar ambos.

---

## 7. Arquitectura

### 7.1 Visión general

Una **arquitectura hexagonal** (puertos y adaptadores) en el backend, y una estructura por funcionalidades en el frontend. La idea: la lógica del negocio no depende de ninguna API, de la interfaz ni del sistema operativo, así que cambiar AniList, la base de datos, el frontend o el sistema donde corre no obliga a reescribirla.

### 7.2 Capas del backend

1. **Dominio:** las entidades y reglas del problema (usuario, anime, entrada de lista, tema, canción, lista de YouTube). No importa ninguna librería externa.
2. **Casos de uso (servicios de aplicación):** una acción por caso. Por ejemplo: sincronizar perfil, filtrar lista, obtener canciones de un conjunto de anime, descargar lista de YouTube, refrescar datos.
3. **Puertos:** interfaces que describen lo que el núcleo necesita (proveedor de listas, proveedor de canciones, descargador, repositorio, **acceso al sistema de archivos del equipo**).
4. **Adaptadores:**
   - Cliente de AniList.
   - Lector de MyAnimeList (archivo de exportación y, opcional, cliente por usuario).
   - Lectores de CSV y Excel, con su asistente de mapeo de columnas.
   - Cliente de AnimeThemes.
   - Adaptador de yt-dlp.
   - Procesador de audio con FFmpeg (recorte y normalización) y escritor de etiquetas ID3.
   - Planificador de sincronizaciones.
   - Escáner de la biblioteca local.
   - Repositorio SQLite.
   - **Adaptador de plataforma:** carpetas de datos, limpieza de nombres de archivo, detección de FFmpeg. Es el único sitio donde se tienen en cuenta las diferencias entre Windows y Linux.
5. **Entrada (API HTTP):** los endpoints de FastAPI. Solo traducen peticiones a casos de uso.
6. **Transversal:** configuración, logs, gestor de tareas en segundo plano y publicación de eventos de progreso.

### 7.3 Estructura del repositorio

La estructura completa de carpetas, con la responsabilidad de cada una y las reglas de dependencia, está en la **sección 24**.

### 7.4 Comunicación entre frontend y backend

- **Peticiones normales (REST/JSON)** para leer y modificar datos.
- **Tareas largas** (sincronizar, descargar): el frontend pide iniciar la tarea y recibe un identificador. Después consulta el estado o recibe el progreso en directo mediante **Server-Sent Events** o WebSocket. Para empezar, consultar el estado cada pocos segundos es suficiente y mucho más simple.
- **Contrato único:** el backend publica su esquema OpenAPI y el frontend genera sus tipos a partir de él.

### 7.5 Flujo de datos de una sincronización

1. El usuario pega el enlace del perfil.
2. El backend extrae el nombre de usuario y lo valida.
3. Pide a AniList la lista completa del usuario.
4. **Reconcilia** con la base de datos: inserta lo nuevo, actualiza lo cambiado y marca como eliminado lo que ya no está.
5. Registra la sincronización (fecha, resultado, cambios).
6. El frontend muestra la lista leyendo siempre de la base de datos, no de AniList.

La base de datos es la fuente de verdad local. "Refrescar" nunca borra y vuelve a crear: reconcilia.

---

## 8. Integraciones externas

Los detalles concretos de cada API (nombres de campos, límites, filtros) pueden cambiar. Antes de implementar, revisa la documentación oficial de AniList (docs.anilist.co) y la de AnimeThemes (api-docs.animethemes.moe). Las importaciones desde MyAnimeList, Excel y CSV se detallan en la sección 17 y los datos de canciones que conviene guardar en la sección 18.

### 8.1 AniList

- Es una API **GraphQL**: tú describes qué campos quieres y la respuesta trae solo eso.
- **Entrada:** el enlace del perfil. Hay que extraer el nombre de usuario y manejar variantes (con o sin barra final, con o sin parámetros, mayúsculas).
- **Estados de la lista:** viendo, planeado, completado, abandonado, en pausa y repitiendo. Los filtros de la interfaz deben cubrirlos todos.
- **Datos útiles a guardar:** identificador de AniList, títulos (romaji, inglés, nativo), formato, año y temporada, estado en la lista del usuario, puntuación y progreso.
- **Puntos delicados:** límite de peticiones, perfiles privados o inexistentes, listas muy grandes.

### 8.2 AnimeThemes

- Es una API **REST**. Las canciones cuelgan de los anime a través de "temas" (openings, endings), y cada canción puede tener artistas.
- **Emparejar con AniList por identificador, no por nombre.** AnimeThemes guarda enlaces a recursos externos de cada anime, incluido AniList. Emparejar por título falla a menudo por diferencias de escritura.
- **Campos que necesitas:** nombre de la canción, grupo/artista y anime. Si no hay artista, el grupo se guarda como "Unknown".
- **Casos a prever:** anime sin entrada en AnimeThemes, anime sin temas, canciones con varios artistas, el mismo tema repetido en varias temporadas, y límite de peticiones.
- **Estrategia:** pedir por lotes siempre que la API lo permita, y guardar en la base de datos los resultados (incluidos los "no encontrado") para no repetir consultas.

### 8.3 YouTube

- yt-dlp extrae los vídeos de una lista, descarga el audio y, junto con FFmpeg, lo convierte a mp3 y añade metadatos.
- **Qué guardar:** la lista (enlace, título), cada vídeo (identificador, título, estado de descarga, ruta del archivo) y errores por vídeo.
- **Casos a prever:** vídeos privados, eliminados o bloqueados por país; listas muy largas; interrupciones a mitad; archivos ya descargados (no repetirlos); títulos con caracteres no válidos en Windows.
- **Mantenimiento:** YouTube cambia a menudo y yt-dlp se actualiza con frecuencia. Planifica una forma sencilla de actualizar esa dependencia en ambos equipos.
- **Aviso legal:** descargar contenido de YouTube puede incumplir sus condiciones de uso y los derechos de autor según el uso. Es tu responsabilidad evaluarlo. Lo mismo aplica a los archivos de audio y vídeo de AnimeThemes, que están sujetos a derechos de autor.

---

## 9. Modelo de datos propuesto

Todo en SQLite. Se separan tres categorías: datos **remotos** (vienen de las fuentes y se pueden regenerar), datos **locales** (decisiones tuyas que no deben perderse al refrescar y que se exportan) y datos **propios de cada equipo** (rutas, credenciales, programación).

### 9.1 Listas y anime

| Tabla | Contenido principal | Tipo |
|---|---|---|
| **fuente_lista** | Tipo (AniList, MyAnimeList, CSV, Excel), identificador (usuario o nombre de archivo), enlace, fecha de última sincronización, si está programada | Remoto + local |
| **anime** | Identificador de AniList y de MyAnimeList (ambos opcionales), títulos (romaji, inglés, nativo, sinónimos), formato, año, temporada, géneros, imagen | Remoto |
| **entrada_lista** | Fuente, anime, estado normalizado, puntuación, progreso, fecha de modificación remota, marca de eliminado | Remoto |
| **importacion** | Fuente, archivo, fecha, mapeo de columnas usado, resumen | Registro |
| **coincidencia_pendiente** | Fila de origen, candidatos, decisión del usuario | Local |

### 9.2 Temas y canciones

| Tabla | Contenido principal | Tipo |
|---|---|---|
| **tema** | Anime, identificador de AnimeThemes, tipo (OP/ED/inserto), número de secuencia, código (OP16), marca de retirado, fecha de última consulta | Remoto |
| **version_tema** | Tema, versión, episodios en que suena, spoiler, NSFW | Remoto |
| **video_tema** | Versión, resolución, sin créditos, subtitulado, con letra, sin censura, origen, enlace, enlace de audio y tamaño | Remoto |
| **cancion** | Identificador de AnimeThemes, título | Remoto |
| **artista** | Identificador de AnimeThemes, nombre | Remoto |
| **cancion_artista** | Canción, artista, alias con el que canta (si lo hay) | Remoto |

El tema enlaza con la canción. Una canción puede aparecer en varios temas.

### 9.3 Estado local, etiquetas y archivos

| Tabla | Contenido principal | Tipo |
|---|---|---|
| **tema_local** | Tema, estado, motivo (en errores y "no encontrada"), notas, archivo asociado, fecha del último cambio | Local (exportable) |
| **archivo_local** | Ruta **relativa**, tamaño, huella, duración, origen (AnimeThemes, YouTube, manual, escaneo), perfil aplicado, fecha | Local (exportable, sin rutas absolutas) |
| **etiqueta** | Nombre, color | Local (exportable) |
| **etiqueta_tema** y **etiqueta_anime** | Relaciones muchos a muchos | Local (exportable) |
| **anime_excluido** | Anime que no se quiere incluir en descargas masivas | Local (exportable) |

Varios temas pueden apuntar al mismo archivo (canciones repetidas).

### 9.4 Descargas, YouTube y perfiles

| Tabla | Contenido principal | Tipo |
|---|---|---|
| **perfil_descarga** | Calidad del mp3, normalización, recorte, etiquetas, plantillas de nombre y carpeta, política de colisión, conservar original | Local (exportable) |
| **lista_youtube** y **video_youtube** | Enlace, título, estado (con los mismos estados que las canciones), archivo asociado, error | Local (exportable) |
| **vista_guardada** | Nombre, pantalla, filtros y orden | Local (exportable) |

### 9.5 Historial, tareas y registro

| Tabla | Contenido principal | Tipo |
|---|---|---|
| **sincronizacion** | Fuente, tipo, inicio, fin, resultado, disparador (manual o programada), resumen | Registro |
| **cambio** | Sincronización, entidad, campo, valor anterior, valor nuevo, tipo (alta, baja, modificación) | Registro |
| **tarea** | Tipo, estado, progreso, parámetros, error, fechas | Registro |
| **evento_error** | Fecha, nivel, origen, tarea, elemento, mensaje, detalle técnico, acción sugerida | Registro |
| **programacion** | Fuente, frecuencia, franja horaria, qué incluye, última y próxima ejecución, activa | **Por equipo** |

### 9.6 Ajustes

| Dónde | Contenido | Tipo |
|---|---|---|
| Archivo de configuración del equipo | Carpeta de descargas, carpeta de la biblioteca, ruta de FFmpeg, credenciales | **Por equipo** |
| Tabla de ajustes de la aplicación | Idioma de títulos, formato del código OP/ED, preferencias de interfaz | Local (exportable) |

### 9.7 Reglas clave

- Los datos locales **nunca se sobrescriben** al refrescar.
- Lo que desaparece de la fuente remota se marca (eliminado o retirado), no se borra, para conservar tus estados y etiquetas.
- El campo "grupo" se calcula: el artista, o "Unknown" si no hay ninguno.
- **El estado vive en el tema**, no en la canción; el archivo se comparte si la canción se repite.
- Las rutas se guardan **relativas** a la carpeta configurada en cada equipo.
- La etiqueta "OP16" **no se guarda**: se construye con tipo y número al mostrar.
- Toda referencia exportable usa **identificadores externos**, no los internos.
- Cada cambio de esquema se hace con una migración, con copia de seguridad previa.

---

## 10. Persistencia y refresco

- **Primera sincronización:** carga completa.
- **Refrescos posteriores:** comparación con lo guardado. Se detectan altas, cambios de estado y bajas, y se registran en el historial.
- **Refresco parcial:** poder refrescar solo un anime o solo sus canciones, sin repetir todo.
- **Caducidad:** guardar cuándo se obtuvo cada dato y definir cuánto se considera "fresco".
- **Copias de seguridad:** al ser un único archivo, basta copiarlo. Conviene ofrecer exportar e importar los datos locales en JSON, que además es la forma recomendada de pasar tus marcas de un equipo a otro (sección 4.4).
- **Idempotencia:** ejecutar una sincronización dos veces seguidas debe dejar la misma base de datos.

---

## 11. Tareas en segundo plano

Sincronizar y descargar son operaciones largas. Reglas de diseño:

- Cada tarea tiene un estado (en cola, en curso, completada, fallida, cancelada) y un progreso.
- Se pueden **cancelar** y **reintentar**.
- Cada elemento falla por separado: un vídeo que no se descarga no detiene la lista.
- Las peticiones a APIs externas pasan por un único punto que controla la **velocidad**, los **reintentos con espera creciente** y los errores de límite.
- Al reiniciar la app, las tareas interrumpidas se marcan como tales y se pueden reanudar.

Para empezar, una cola sencilla dentro del propio proceso es suficiente. Un sistema externo de colas (Celery, Redis) sería excesivo para una app local.

---

## 12. Resumen de funcionalidades

Las funcionalidades se detallan en las secciones indicadas.

| Funcionalidad | Prioridad | Dónde |
|---|---|---|
| Importar desde AniList, MyAnimeList, Excel y CSV | Núcleo | 17 |
| Datos de canciones y numeración OP/ED | Núcleo | 18 |
| Estados y etiquetas | Núcleo | 19 |
| Descarga en mp3, normalización y recorte de silencios | Núcleo | 20 |
| Límite de peticiones, reintentos y espera | Alta | 21.1 |
| Caché y actualización incremental | Alta | 21.2 |
| Progreso, cola y cancelación | Alta | 21.3 |
| Exportar e importar datos locales | Alta | 21.4 |
| Limpieza de nombres de archivo | Alta | 21.5 |
| Detección de FFmpeg | Alta | 21.6 |
| Exportación de listas (CSV, Excel, JSON, M3U) | Alta | 21.7 |
| Detección de duplicados | Alta | 21.8 |
| Estado "ya la tengo / me falta" con la biblioteca | Alta | 21.9 |
| Registro de errores visible | Alta | 21.10 |
| Filtros avanzados | Media | 22.1 |
| Plantillas de nombre de archivo | Media | 20.8 |
| Historial de cambios | Media | 22.2 |
| Sincronización programada | Media | 22.3 |
| Varios perfiles de AniList | Media | 17.5 |
| Modo oscuro e internacionalización | Media | 23.6 |
| Comprobación de actualizaciones de yt-dlp desde la interfaz | Media | 8.3 |
| Reproductor de previsualización | Baja | — |
| Preferencia de versión de vídeo y audio | Baja | 18.1 y 20.6 |
| Búsqueda en YouTube cuando AnimeThemes no tenga el archivo | Baja | 20.1 |
| Integración con servidores de música (Navidrome, Plex) | Baja | — |

---

## 13. Hoja de ruta por fases

Cada fase termina con algo que funciona y se puede probar **en ambos sistemas**. El alcance ha crecido bastante, así que se recomienda considerar un **producto mínimo útil** hasta la fase 4.

| Fase | Objetivo | Criterio de terminado |
|---|---|---|
| **0. Preparación** | Repositorio con la estructura de la sección 24, entornos en **ambos equipos**, archivos de versión y bloqueo, editor y carpeta `.vscode`, formato y pruebas, integración continua con matriz Windows + Linux, SQLite con modo WAL, copia previa a migraciones, seguridad del servidor local. | El backend responde a una ruta de comprobación y el frontend la muestra, en Windows y en CachyOS. |
| **1. Lista de AniList** | Fuente de lista, sincronización, limitador de peticiones global y pantalla Listas y Anime con filtros por estado. | Los datos se guardan y sobreviven a reiniciar. |
| **2. Canciones y numeración** | Consultar AnimeThemes, guardar temas y canciones y mostrar OP/ED con su número. | Tabla con anime, OP16, título y grupo (o "Unknown"). |
| **3. Estados, etiquetas y filtros** | Estados, etiquetas, marcas automáticas, filtros avanzados y vistas guardadas, y desplazamiento virtualizado. | Puedes clasificar y filtrar miles de canciones con fluidez. |
| **4. Descarga en mp3** | Cola de tareas, descarga desde AnimeThemes, perfiles, normalización, recorte, ID3, plantillas y detección de FFmpeg. | Las canciones se descargan en mp3, con nombres válidos en ambos sistemas. |
| **5. Refresco, historial y programación** | Reconciliación, historial de cambios, refresco parcial y sincronización programada. | Refrescar no pierde nada local y se ven las novedades. |
| **6. Importaciones** | MyAnimeList, CSV y Excel, con el asistente y la cola de revisión. | Una lista de cada tipo se importa y se empareja. |
| **7. YouTube** | Listas de YouTube con los mismos perfiles y estados. | Los archivos se guardan sin repetirse. |
| **8. Pulido** | Exportación, importación de datos locales, duplicados, biblioteca local y registro de errores completo. | Uso diario cómodo y datos transferibles entre equipos. |
| **9. Empaquetado** | Lanzadores por sistema y, si se desea, ventana de escritorio. | Se abre sin terminal en ambos equipos. |

Empieza por la fase 1 completa, de extremo a extremo, antes de ampliar. Es más importante tener una versión que funcione de punta a punta que una parte perfecta.

---

## 14. Calidad y buenas prácticas (lo que se valora en entrevistas)

- **Git** con commits pequeños y descriptivos, y ramas por funcionalidad.
- **Pruebas** del dominio y de los adaptadores con APIs simuladas, incluidas las específicas de rutas y nombres de archivo.
- **Integración continua** que ejecute formato, tipos y pruebas en cada cambio, en Windows y en Linux.
- **README claro** con qué hace el proyecto, cómo instalarlo en cada sistema y capturas de pantalla.
- **Registro de decisiones** (por qué SQLite, por qué hexagonal, por qué datos por equipo), porque demuestra criterio.
- **Docker** como extra opcional, útil para demostrar conocimiento de despliegue.
- **Manejo de errores y registro de eventos** coherentes.

---

## 15. Riesgos y cómo mitigarlos

| Riesgo | Mitigación |
|---|---|
| Cambios o límites de las APIs | Capa de adaptadores aislada, reintentos, caché y pruebas con respuestas grabadas. |
| Emparejamientos incorrectos entre AniList y AnimeThemes | Emparejar por identificador externo y guardar los casos no resueltos para revisión manual. |
| yt-dlp deja de funcionar tras un cambio de YouTube | Mantenerlo actualizado y aislarlo detrás de un adaptador. |
| Sobrecarga de alcance | Trabajar por fases y fijar un producto mínimo. |
| Curva de aprendizaje de dos tecnologías nuevas **y de un sistema operativo nuevo** | Aprender en el orden de la sección 6, y usar el portátil primero para tareas pequeñas antes de depender de él para el proyecto. |
| **Errores que solo aparecen en un sistema** (rutas, nombres de archivo, mayúsculas) | Una sola función de limpieza de nombres, nombres en minúsculas, y CI con matriz Windows + Linux. |
| **Entornos distintos entre equipos** | Archivos de versión y de bloqueo en Git, y documentos de instalación por sistema. |
| **Datos desincronizados entre equipos** | Datos remotos regenerables, exportar/importar los locales, y no compartir el archivo de base de datos mientras se usa. |
| **Una actualización de CachyOS cambia la configuración de Hyprland** | Copia o instantánea antes de actualizar, y comparar configuraciones con la wiki. |
| **Dependencias sin versión precompilada para tu Python** | Comprobar compatibilidad antes de añadir cada librería. |
| **Alcance muy ampliado** (varias fuentes, procesado de audio, programación) | Fases pequeñas, un producto mínimo útil hasta la fase 4 y revisar el alcance al terminar cada fase. |
| **Audio de baja calidad por recompresión** | Calidad alta de mp3, una sola codificación y conservar el original si lo necesitas. |
| **Recorte o normalización que estropean una canción** | Valores conservadores, vista previa del recorte y posibilidad de reprocesar desde el original. |
| **Emparejamientos erróneos al importar CSV o Excel** | Cola de revisión manual y memoria de decisiones. |
| **Servidor local accesible desde otras páginas web** | Escuchar solo en la dirección local y restringir los orígenes permitidos. |
| Aspectos legales de las descargas | Uso personal, informado y bajo tu responsabilidad. |
| Problemas de empaquetado en la fase final | Dejarlo para el final y usar la ejecución local en navegador mientras tanto. |

---

## 16. Reservado

Esta sección ocupaba antes los siguientes pasos, que ahora están en la sección 27 al final del documento.

---

## 17. Importación de listas: AniList, MyAnimeList, Excel y CSV

### 17.1 Idea central: la "fuente de lista"

En lugar de que el programa dependa de AniList, se introduce el concepto de **fuente de lista**: de dónde viene una lista de anime. Cada fuente tiene un tipo (AniList, MyAnimeList, CSV, Excel), un identificador (nombre de usuario o nombre de archivo) y una fecha de última sincronización. Todas las fuentes se convierten al mismo formato interno, de modo que el resto de la aplicación (canciones, descargas, filtros) no sabe ni le importa de dónde vino el anime.

Esto encaja con la arquitectura hexagonal: cada fuente es un **adaptador** distinto detrás del mismo puerto ("proveedor de listas").

**Datos normalizados de cada entrada:**

| Campo | Obligatorio | Comentario |
|---|---|---|
| Identificador externo (AniList y/o MyAnimeList) | Uno de los dos, o el título | Es lo que permite emparejar con AnimeThemes sin errores. |
| Título | Sí si no hay identificador | Se usa para buscar cuando falta el identificador. |
| Estado en la lista | Sí | Ver tabla de equivalencias. |
| Puntuación | No | Escala unificada. |
| Progreso (episodios vistos) | No | |
| Año | No | Ayuda a desambiguar en importaciones por título. |

**Equivalencia de estados entre plataformas:**

| AniList | MyAnimeList | Estado interno |
|---|---|---|
| Viendo | Watching | Viendo |
| Completado | Completed | Completado |
| En pausa | On-Hold | En pausa |
| Abandonado | Dropped | Abandonado |
| Planeado | Plan to Watch | Planeado |
| Repitiendo | (se marca como "volviendo a ver" sobre otro estado) | Repitiendo |

### 17.2 AniList

Es la fuente que ya conocías: enlace del perfil, extracción del nombre de usuario, listas públicas sin necesidad de cuenta. Las listas privadas requerirían autenticación y quedan fuera del alcance inicial.

### 17.3 MyAnimeList

Hay tres vías; se recomienda empezar por la primera.

| Vía | Cómo funciona | Ventajas | Inconvenientes |
|---|---|---|---|
| **A. Archivo de exportación de MyAnimeList** (recomendada) | MyAnimeList permite exportar tu lista como un archivo XML, normalmente comprimido (`.xml.gz`). La app acepta el archivo comprimido o descomprimido. | No necesita claves ni cuenta, funciona sin conexión, es estable y trae el identificador de cada anime. | Hay que exportarlo a mano cada vez; no se "refresca" solo. |
| **B. Por nombre de usuario con la API oficial de MyAnimeList** | Exige registrar una aplicación en MyAnimeList para obtener un identificador de cliente. | Datos oficiales y refresco automático. | Registro previo, guardar el identificador de cliente (mejor en el almacén de credenciales del sistema) y posibles cambios en sus condiciones. |
| **C. Por nombre de usuario con Jikan** (API no oficial) | Un servicio de terceros que consulta MyAnimeList. | Sin registro. | No oficial, con límites estrictos y riesgo de cambios o cortes. Verifica que siga ofreciendo la lista de un usuario. |

**Emparejar con el resto del sistema.** Los identificadores de MyAnimeList y de AniList son distintos. Hay tres formas de relacionarlos, de más a menos fiable:
1. AniList guarda el identificador de MyAnimeList de cada anime, así que se puede consultar por lotes.
2. AnimeThemes guarda los enlaces a ambos sitios, así que se puede buscar las canciones directamente con el identificador que tengas.
3. Existen conjuntos de datos públicos que mapean identificadores entre plataformas y se pueden usar sin conexión.

Por eso el modelo guarda **varios identificadores externos por anime** (AniList y MyAnimeList, ambos opcionales).

### 17.4 Excel y CSV: el asistente de importación

Los archivos de usuario no tienen un formato fijo, así que hace falta un **asistente de importación** de varios pasos:

1. **Elegir archivo** (`.csv` o `.xlsx`). Se ofrece también una plantilla descargable con las columnas recomendadas.
2. **Detección automática del formato:**
   - Separador de columnas: en CSV españoles suele ser `;` en lugar de `,`, y puede ser tabulador.
   - Codificación: UTF-8 (con o sin marca BOM) o Windows-1252, típica de Excel. Una detección errónea rompe las tildes y la ñ.
   - En Excel: hoja a leer y fila de encabezados.
3. **Asignar columnas:** el usuario indica qué columna es el título, cuál el estado, etc. Si trae identificadores de AniList o MyAnimeList, se usan con prioridad. El mapeo se guarda para reutilizarlo en el mismo archivo.
4. **Equivalencia de estados:** si el archivo usa palabras propias ("Visto", "Pendiente", "Lo dejé"), el usuario las asocia con los estados internos.
5. **Emparejamiento** con AniList (ver abajo).
6. **Revisión y confirmación:** resumen con coincidencias seguras, dudosas y no encontradas, antes de guardar nada.

**Estrategia de emparejamiento por título**, en este orden:
1. Identificador, si existe.
2. Título idéntico tras normalizar (minúsculas, sin tildes ni signos), comparado con los títulos romaji, inglés, nativo y sinónimos.
3. Coincidencia aproximada, ayudada por el año y el formato.
4. Si queda duda, la fila pasa a una **cola de revisión manual**: el usuario elige entre los candidatos y esa decisión se guarda para no repetirla.

**Casos delicados:** filas vacías, números guardados como texto, espacios sobrantes, decimales con coma, secuelas con nombres casi iguales ("Season 2", "2nd Season"), fórmulas en Excel (se leen los valores calculados), archivos protegidos o muy grandes y filas duplicadas.

### 17.5 "Refrescar" según el tipo de fuente

| Tipo de fuente | Qué significa refrescar |
|---|---|
| AniList (usuario) | Se vuelve a consultar y se reconcilia (altas, cambios, bajas). Se puede programar. |
| MyAnimeList por usuario (vías B y C) | Igual que AniList. |
| MyAnimeList por archivo, CSV y Excel | No hay nada que consultar: se **reimporta el archivo** y se reconcilia con lo que ya había. |

Varias fuentes pueden coexistir. Por defecto cada una es una **lista independiente**, con una vista combinada opcional. Si el mismo anime aparece en dos fuentes con estados distintos, se muestra un aviso y no se fusiona automáticamente.

### 17.6 Impacto en el resto del proyecto

- El modelo de datos sustituye "perfil" por "fuente de lista" y añade identificadores múltiples, importaciones y coincidencias pendientes (sección 9).
- Hay dos pantallas nuevas: el asistente de importación y la cola de revisión de coincidencias (sección 23).
- Aparecen librerías nuevas: lectura de Excel, detección de codificación y comparación aproximada de textos (sección 3.1).

---

## 18. Datos de canciones de AnimeThemes y numeración OP/ED

### 18.1 ¿Conviene guardar más datos de las canciones?

**Sí.** Con solo "nombre, grupo y anime" no puedes mostrar el número de opening, evitar duplicados, saber qué versión descargar ni detectar cambios en el refresco. Estos son los datos recomendados, aunque solo muestres algunos en pantalla:

| Dato | Para qué sirve | Prioridad |
|---|---|---|
| **Tipo** del tema (opening, ending o inserto) | Etiqueta OP/ED y filtros. | Imprescindible |
| **Número de secuencia** y el **código completo** (por ejemplo, OP16) | Mostrar "OP16" y ordenar correctamente. | Imprescindible |
| Título de la canción | Es uno de tus tres datos originales. | Imprescindible |
| Artistas (y su alias, si cantan "como" un personaje) | El "grupo". Si no hay ninguno: "Unknown". | Imprescindible |
| Identificadores de AnimeThemes (tema, canción, artista) | Refrescar sin duplicar, detectar canciones repetidas y emparejar. | Imprescindible |
| Estado remoto (existe o ha sido retirado) | No perder lo que marcaste si desaparece de AnimeThemes. | Imprescindible |
| Fecha de la última consulta | Saber cuándo refrescar. | Imprescindible |
| **Versiones** del tema y **episodios** en los que suena | Distinguir versiones y mostrar "eps 1-13". | Recomendado |
| Marcas de **spoiler** y **NSFW** | Filtrar y avisar. | Recomendado |
| **Vídeos disponibles** y sus propiedades (resolución, sin créditos, subtitulado, con letra, sin censura, origen, solapamiento) | Elegir el mejor archivo para descargar. | Recomendado |
| **Audio disponible** (enlace y tamaño) | Fuente directa para el mp3 (sección 20). | Recomendado |
| Datos del anime (año, temporada, formato, imagen) | Filtros avanzados y carátula del mp3. Vienen de la lista de AniList. | Recomendado |
| Duración | Detectar archivos incompletos. Solo si la API la ofrece. | Opcional |

Los nombres exactos de los campos y de los recursos relacionados deben comprobarse en la documentación de AnimeThemes antes de implementar.

### 18.2 Cómo se muestra la numeración

La etiqueta se **construye al mostrar**, a partir de tipo y número, y no se guarda como texto. Ejemplo de la tabla de canciones:

| Anime | Tema | Título | Grupo |
|---|---|---|---|
| Naruto Shippuden | **OP16** | Silhouette | KANA-BOON |
| Naruto Shippuden | **ED1** | (título del ending) | (grupo) |
| (anime sin artista registrado) | **OP1** | (título) | Unknown |

Reglas:
- **Ordenar por número, no por texto.** Si se ordena como texto, "OP10" queda antes que "OP2".
- **El número es el de cada ficha de anime**, no el de una franquicia. Cada entrada de AniList es un anime distinto, y la numeración empieza de nuevo en cada una. El nombre mostrado es el de la entrada: "Naruto" y "Naruto Shippuden" son fichas separadas, cada una con su propia cuenta.
- **Un único opening** puede aparecer sin número; se muestra como "OP" o como "OP1" según una opción de formato.
- **Formato configurable:** "OP16", "OP 16", "Opening 16" y relleno con ceros ("OP01") para que el orden alfabético de los archivos coincida con el real.
- **Los inserts** (canciones dentro de un episodio) se tratan como un tipo más, si AnimeThemes los ofrece.
- Una misma canción puede ser el tema de **varios anime o varios números** (repeticiones, resúmenes); por eso el tema y la canción son entidades separadas (sección 9).

### 18.3 Casos a prever

- Tema sin canción asociada en AnimeThemes.
- Varios artistas para una misma canción: se muestran todos, separados por comas.
- Mismo título con artistas distintos (versiones, covers) y mismo artista con títulos distintos.
- Títulos en japonés, romaji y caracteres especiales: guardar siempre en Unicode.
- Anime sin entrada en AnimeThemes: se guarda como "sin datos" con fecha, para no volver a consultarlo a cada paso.

---

## 19. Estados y etiquetas de las canciones

### 19.1 Tres conceptos distintos

| Concepto | Qué es | Quién lo decide | Ejemplo |
|---|---|---|---|
| **Estado** | Situación de una canción. Solo puede haber **uno** a la vez. | El usuario y el sistema | Descargada, Ignorada |
| **Etiqueta** | Marca libre. Puede haber **varias** por canción (o por anime). | El usuario | Favorita, Revisar |
| **Marca automática** | Distintivo de solo lectura calculado por el sistema. | El sistema | Nueva, Duplicada |

Separarlos evita mezclar lo que "es" una canción (su situación) con cómo quieres clasificarla.

### 19.2 Estados

| Estado | Significado | Lo asigna |
|---|---|---|
| **Pendiente** | Aún no se ha hecho nada. Es el estado inicial. | Sistema |
| **En cola** | Se ha pedido su descarga y espera turno. | Sistema |
| **Descargando** / **Procesando** | En marcha (descarga o procesado de audio). | Sistema |
| **Descargada** | El archivo existe y está registrado. | Sistema |
| **Ya la tengo** | Ya existía en tu biblioteca (detectada o marcada a mano). | Usuario o sistema (con confirmación) |
| **No encontrada** | No hay audio o vídeo disponible en las fuentes consultadas. Guarda dónde se buscó y cuándo, y permite reintentar o buscar a mano. | Sistema |
| **Error** | Falló por un motivo recuperable (red, límite, archivo dañado). Permite reintentar. | Sistema |
| **Ignorada** | "No quiero descargarla." Se respeta en refrescos y en descargas masivas. | **Solo el usuario** |
| **Archivo perdido** | Constaba como descargada, pero el archivo ya no está en disco. | Sistema (al revisar la biblioteca) |
| **Retirada** | La canción desapareció de AnimeThemes tras un refresco. Conserva tus marcas. | Sistema |

**Reglas importantes:**
- **El sistema nunca pisa una decisión del usuario.** "Ignorada" solo se quita a mano, aunque el refresco o una descarga masiva la afecten.
- El refresco **no cambia estados locales**; solo puede añadir marcas remotas como "Retirada".
- Cada cambio de estado guarda fecha y, en los errores, el motivo.

### 19.3 Etiquetas libres

- Tienen nombre y color, y se crean y borran desde la propia interfaz.
- Pueden aplicarse a **canciones** y a **anime** (por ejemplo, "Favorito" en un anime).
- Se filtran con "tiene todas", "tiene alguna" y "no tiene".
- Se asignan en bloque a varias canciones seleccionadas.
- Sugerencias iniciales: *Favorita*, *Revisar*, *Versión alternativa*, *Buscar a mano*.

### 19.4 Marcas automáticas

*Nueva* (desde la última sincronización), *Duplicada*, *Spoiler*, *NSFW*, *Sin artista* (el grupo es "Unknown") y *Retirada*.

### 19.5 Nivel de anime

Se puede **excluir un anime completo** ("no quiero canciones de este anime"). Esto se implementa como una marca del anime que las descargas masivas respetan, y no cambiando el estado de cada canción. Así, si cambias de idea, un solo cambio lo revierte.

### 19.6 Persistencia y exportación

Estados y etiquetas son **datos locales**: no se sobrescriben al refrescar y se incluyen en la exportación e importación entre equipos (sección 21.4). Se enlazan a las canciones por sus identificadores externos, no por los internos de la base de datos.

### 19.7 Impacto en el diseño

Insignias de estado en cada fila, menú rápido para cambiarlo, barra de acciones en bloque, filtros con contadores (por ejemplo, "Pendientes (128)") y leyenda de colores. **El color nunca es el único indicador**: cada estado lleva también un icono o texto, por accesibilidad.

---

## 20. Descarga en mp3 y procesamiento de audio

### 20.1 De dónde sale el audio (decisión pendiente)

Hay dos orígenes posibles, y conviene decidir cuál es el principal:

| Origen | Cómo | Ventajas | Inconvenientes |
|---|---|---|---|
| **AnimeThemes** | Se descarga el archivo asociado al tema (vídeo o audio) y se extrae o convierte a mp3. | Es exactamente la canción del tema, está enlazada a los identificadores y no hay que buscar. | No todos los temas tienen archivo; revisa sus condiciones de uso respecto a descargas. |
| **YouTube** | Con yt-dlp, por lista (tu sección de YouTube) o buscando la canción cuando AnimeThemes no la tenga. | Cubre lo que falta. | La búsqueda puede dar la versión equivocada, y valen las advertencias legales ya dadas. |

**Recomendación:** AnimeThemes como origen principal para las canciones de tu lista, y YouTube para las listas que pegues tú y como alternativa cuando una canción quede en "No encontrada".

### 20.2 Calidad: lo que debes saber del mp3

- Las fuentes (vídeos web, audio de YouTube) ya están comprimidas con pérdida. Convertirlas a mp3 es una **segunda compresión con pérdida**: no mejora la calidad, y una tasa baja la empeora.
- Por eso conviene un ajuste alto y **una sola codificación** en todo el proceso (el procesado completo se hace antes de codificar).

| Modo | Tamaño aproximado | Calidad | Cuándo |
|---|---|---|---|
| Velocidad constante de 320 kbps | Grande | Máxima del formato | Si el espacio no importa |
| Velocidad variable de máxima calidad (V0) | Medio-grande | Prácticamente igual a 320 | **Recomendado por defecto** |
| Velocidad variable V2 | Medio | Muy buena | Si quieres ahorrar espacio |
| 192 kbps constante | Pequeño | Aceptable | Dispositivos con poco almacenamiento |

### 20.3 El proceso completo, paso a paso

1. Resolver la fuente (AnimeThemes o YouTube).
2. Descargar a una carpeta **temporal**, con capacidad de reanudar.
3. *(Opcional)* Analizar el audio: detectar silencios y medir el volumen.
4. *(Opcional)* **Recortar** silencios del principio y del final.
5. *(Opcional)* **Normalizar** el volumen.
6. **Codificar a mp3** en una única pasada.
7. Escribir las **etiquetas ID3** y la portada.
8. Nombrar según la **plantilla** y mover a la carpeta final.
9. Registrar en la base de datos (ruta relativa, huella del archivo, perfil aplicado).
10. Limpiar los temporales.

### 20.4 Normalización del volumen

Hay tres opciones, que el usuario elige en el perfil de descarga:

| Opción | Qué hace | Ventajas | Inconvenientes |
|---|---|---|---|
| **Desactivada** | No toca el volumen. | Audio fiel a la fuente. | Canciones con volúmenes muy distintos. |
| **Normalización de sonoridad** | Ajusta cada canción a un volumen medio objetivo, medido en LUFS. | Escuchas todas a un nivel parecido. | Modifica el archivo; en canciones muy fuertes puede limitar picos. |
| **Etiquetas ReplayGain** | No modifica el audio; guarda cuánto subir o bajar y lo aplica el reproductor. | No destructiva. | Solo funciona si tu reproductor lo soporta. |

Notas:
- **LUFS** es la unidad con la que se mide el volumen percibido. Para música de escucha son habituales valores entre -14 y -16 LUFS; los -23 son de radiodifusión y suenan bajos.
- Se recomienda fijar también un **límite de pico** (por ejemplo, -1 dB) para evitar distorsión.
- Para mayor precisión se mide primero y se aplica después (dos pasadas). Es más lento, pero más fiel que la corrección en una sola pasada.

### 20.5 Recorte de silencios

| Parámetro | Qué controla |
|---|---|
| Umbral | Por debajo de qué nivel (en dB) se considera silencio. |
| Duración mínima | Cuánto tiene que durar para contarse como silencio. |
| Margen conservado | Un pequeño colchón de silencio que se mantiene (por ejemplo, décimas de segundo) para que el corte no suene brusco. |
| Dónde aplicar | Solo al inicio, solo al final o ambos. |
| Límite máximo de recorte | Tope de seguridad (no recortar más de X segundos). |

**Riesgos:**
- Introducciones muy suaves pueden confundirse con silencio.
- El final con desvanecimiento (*fade out*) puede cortarse antes de tiempo si el umbral es muy alto.
- Un ruido de fondo constante impide detectar el silencio.

**Recomendaciones:** valores conservadores por defecto; no tocar los silencios del interior de la canción; ofrecer una **vista previa de lo que se recortaría** sin aplicarlo; y aplicar el recorte **antes** de normalizar, para que el silencio no influya en la medición.

### 20.6 Perfiles de descarga

Todas las opciones se agrupan en **perfiles** que se guardan con nombre ("Mi biblioteca", "Para el móvil") y se eligen en cada descarga.

| Grupo | Campos |
|---|---|
| Formato | Modo y calidad del mp3. |
| Normalización | Desactivada, sonoridad (con objetivo y límite de pico) o ReplayGain. |
| Recorte | Activado, umbral, duración mínima, margen, límite máximo. |
| Etiquetas | Escribir ID3, incluir portada, qué campos. |
| Nombre y carpetas | Plantilla de archivo, plantilla de carpeta, qué hacer si ya existe. |
| Conservación | Guardar o no el archivo original descargado. |

### 20.7 Etiquetas ID3 y portada

| Campo | Valor sugerido |
|---|---|
| Título | Título de la canción. |
| Artista | El grupo (o "Unknown"). |
| Álbum | El anime. |
| Año | Año del anime. |
| Género | "Anime" (configurable). |
| Comentario o agrupación | El código del tema (por ejemplo, OP16). |
| Portada | Imagen del anime, tomada de la lista. |

Compatibilidad: la versión ID3v2.3 con texto en UTF-16 se muestra bien en la mayoría de reproductores y en el Explorador de Windows; ID3v2.4 con UTF-8 es más moderna pero algunos programas antiguos la leen mal. Se recomienda v2.3 por defecto, con opción de cambiarla.

### 20.8 Plantillas de nombre de archivo

El nombre y la carpeta se definen con una plantilla de texto con **variables**, sin ejecutar código.

| Variable | Contenido | Ejemplo |
|---|---|---|
| anime | Título del anime (idioma elegido) | Naruto Shippuden |
| tipo | OP, ED o IN | OP |
| numero | Número del tema | 16 |
| codigo | Tipo y número juntos | OP16 |
| titulo | Título de la canción | Silhouette |
| grupo | Artista o "Unknown" | KANA-BOON |
| anio | Año del anime | 2014 |
| temporada | Temporada del anime | Otoño |
| version | Versión del tema | v2 |
| id_anilist | Identificador | 1735 |

Resultados posibles:
- `Naruto Shippuden OP16 - Silhouette.mp3`
- `KANA-BOON - Silhouette (Naruto Shippuden OP16).mp3`
- con carpetas: `Naruto Shippuden/OP16 - Silhouette.mp3`

**Reglas:**
- **Vista previa en vivo** con una canción de ejemplo mientras editas la plantilla.
- Todo se pasa por la **función de limpieza de nombres** (sección 21.5).
- Longitud máxima de cada nombre y de la ruta completa (cuidado con Windows).
- **Política si el archivo ya existe:** omitir, añadir un sufijo o sobrescribir (con confirmación).
- Opciones de formato: relleno con ceros, mayúsculas/minúsculas, omitir el grupo si es "Unknown".
- **Renombrado en bloque:** al cambiar la plantilla, ofrecer renombrar los archivos ya descargados, mostrando antes qué cambiaría.
- Si en la plantilla faltan datos (una canción sin año), la parte afectada se omite sin dejar separadores huérfanos.

### 20.9 Recursos y cancelación

- Límite de **descargas simultáneas** y de **procesados simultáneos** (el procesado consume CPU), configurable.
- Comprobar el **espacio libre** antes de empezar.
- Al cancelar, terminar también el proceso de audio en marcha y borrar los temporales (el modo de terminar un proceso difiere entre Windows y Linux, y debe probarse en ambos).
- Cada descarga registra qué perfil se aplicó. Si cambias el perfil después, los archivos existentes **no se modifican**; se ofrece "reprocesar" a partir del original, si lo conservaste, o volviendo a descargar.

### 20.10 Pruebas

Se necesitan **archivos de audio de prueba muy pequeños** (con silencio al principio, al final y ambos, y con volúmenes distintos) para comprobar el recorte y la normalización de forma automática. Las pruebas de integración continua en Windows y Linux deben instalar FFmpeg.

---

## 21. Funcionalidades de prioridad alta (en detalle)

### 21.1 Límite de peticiones, reintentos y espera

- **Un único punto de salida** para todas las llamadas a APIs externas, compartido por sincronizaciones, importaciones, descargas y tareas programadas. Así el límite se respeta aunque haya varias tareas a la vez.
- **Presupuesto por servicio** (peticiones por minuto) configurable. Consulta los límites vigentes en la documentación de cada API, porque pueden cambiar.
- Respetar el código de "demasiadas peticiones" y la indicación de cuánto esperar, si el servidor la da.
- **Reintentos con espera creciente y algo de azar**, con un máximo de intentos. Los errores permanentes (perfil inexistente) no se reintentan.
- Límite de **peticiones simultáneas** y **tiempos máximos** de espera.
- Identificar la aplicación en las cabeceras de las peticiones.
- Mostrar en la interfaz cuándo una tarea está **esperando por el límite**, para que no parezca bloqueada.
- Pruebas con un reloj simulado, para no esperar de verdad.

### 21.2 Caché y actualización incremental

- Cada dato guarda **cuándo se obtuvo**. Cada tipo tiene su propia caducidad: la lista del usuario, corta; las canciones de un anime, larga (semanas); un "no encontrado", intermedia para reintentar de vez en cuando.
- **Lista de anime:** se descarga completa (es una sola consulta) y se **compara en local**; las entradas traen fecha de modificación que ayuda a detectar cambios.
- **Canciones:** solo se consultan los anime **nuevos o con datos caducados**, no todos en cada refresco.
- Siempre hay un botón de "forzar refresco" para ignorar la caducidad.
- La caché vive en la base de datos, no en memoria, para sobrevivir a reinicios.

### 21.3 Progreso, cola y cancelación

- Todo trabajo largo es una **tarea** con tipo (sincronizar, consultar canciones, descargar, procesar, escanear, exportar, importar), estado y progreso.
- Estados: en cola, en curso, pausada, completada, fallida y cancelada.
- La cola se **guarda en la base de datos**: tras cerrar o reiniciar, lo pendiente se puede reanudar y lo interrumpido se marca como tal.
- Prioridades (lo que el usuario pide ahora, antes que lo programado) y límites de concurrencia por tipo.
- **Pausar, reanudar, cancelar y reintentar**, por tarea y en bloque. Cancelar es cooperativo y, si hay un proceso externo (FFmpeg, yt-dlp), también se termina.
- El progreso llega a la interfaz por eventos o consultas periódicas (sección 7.4) y se muestra en un **panel de tareas** accesible desde cualquier pantalla.

### 21.4 Exportar e importar los datos locales

Es la forma recomendada de pasar tu trabajo entre el PC de Windows y el portátil.

- **Contenido exportado:** estados, etiquetas, anime excluidos, perfiles de descarga, plantillas, vistas guardadas, listas de YouTube y ajustes de la aplicación. **No** los datos remotos (se regeneran) ni los ajustes de cada máquina (rutas).
- Formato JSON con **número de versión del esquema** y fecha.
- Las referencias a canciones y anime van por **identificadores externos**, no por los internos de la base de datos, que son distintos en cada equipo.
- **Importación:** muestra primero un resumen ("se añadirán 40 etiquetas, se actualizarán 120 estados"). Dos modos: **fusionar** (por defecto) o **reemplazar**.
- Regla de conflicto en la fusión: gana el cambio **más reciente** (cada estado guarda su fecha), o preguntar si hay muchas diferencias.
- **Copia de seguridad automática** antes de importar.
- Si el archivo viene de una versión anterior, se **migra** antes de aplicarlo.

### 21.5 Limpieza de nombres de archivo válida en ambos sistemas

Una función única, usada por las plantillas y por todos los lugares donde se crea un archivo. Debe ser **determinista**: el mismo título produce el mismo nombre en Windows y en Linux.

| Problema | Tratamiento |
|---|---|
| Caracteres prohibidos en Windows (`< > : " / \ \| ? *`) | Sustituir por un carácter seguro o eliminar, de forma coherente. |
| Nombres reservados de Windows (CON, NUL...) | Añadir un sufijo. |
| Punto o espacio al final | Eliminarlos. |
| Caracteres de control | Eliminarlos. |
| Unicode | Normalizar a una forma única, para evitar que dos nombres "iguales" difieran. |
| Longitud excesiva | Recortar cada nombre y vigilar la ruta total (el límite clásico de Windows es de 260 caracteres). |
| Coincidencias que solo difieren en mayúsculas | Tratar como iguales en ambos sistemas. |

Con pruebas automáticas que incluyan títulos reales con `:` `?` `/` y caracteres japoneses.

### 21.6 Detección de FFmpeg

- **Orden de búsqueda:** ruta indicada en los ajustes del equipo, luego la variable PATH del sistema y luego ubicaciones habituales.
- **Validación:** ejecutar FFmpeg para comprobar la versión y que dispone del codificador de mp3 y de los filtros de recorte y normalización.
- **Mensaje claro** si falta o es incompleto, con instrucciones de instalación para el sistema detectado.
- Estado visible en Ajustes y comprobación antes de cualquier descarga o procesado.
- Recomendación: **exigir la instalación de FFmpeg** en lugar de incluirlo en tu programa; incluirlo implica obligaciones de licencia.

### 21.7 Exportación de listas

| Formato | Detalles |
|---|---|
| **CSV** | UTF-8 con marca BOM para que Excel en español muestre bien las tildes; separador configurable. |
| **Excel (.xlsx)** | Encabezados fijos, filtros en las columnas, anchos razonables. |
| **JSON** | Estructura completa, para otros programas. |
| **M3U / M3U8** | Lista de reproducción con **rutas relativas** y solo de canciones descargadas. |

Se puede exportar **la vista filtrada actual** o todo, y elegir columnas. Un caso de uso directo: exportar "las canciones que me faltan", la lista de canciones en estado Pendiente o No encontrada de tus anime completados.

### 21.8 Detección de duplicados

Tres niveles, de más a menos seguro:
1. **Misma canción** (mismo identificador de AnimeThemes) usada en varios temas.
2. **Mismo título y artista** tras normalizar, con identificadores distintos.
3. **Mismo archivo** (misma huella) en la biblioteca.

- Las **versiones distintas** (versión TV y completa) **no** son duplicados.
- Pantalla de revisión por grupos. Acciones: compartir un único archivo entre los temas, marcar como duplicada, ignorar o confirmar que son distintas.
- **Nunca borra archivos automáticamente.**
- Opción de configuración: un archivo por canción, o un archivo por tema (si quieres que el nombre lleve cada anime y OP).

### 21.9 Estado "ya la tengo / me falta" con tu biblioteca

Escanea la carpeta (o carpetas) de música configurada en el equipo.

1. Recorre los archivos y lee sus etiquetas ID3 y nombres.
2. Empareja con las canciones, de más a menos fiable: por ruta o huella ya registrada, por la plantilla de nombres, por título y artista de las etiquetas y, por último, de forma aproximada.
3. Las coincidencias seguras se aplican; las dudosas quedan en una lista para **confirmar**; los archivos sin pareja se listan aparte.
4. Detecta los **archivos que han desaparecido** (estado "Archivo perdido").
5. **Incremental:** vuelve a leer solo lo que cambió de tamaño o fecha.

El escáner es de **solo lectura**: nunca modifica ni borra tus archivos. Debe rendir bien con miles de ficheros y no bloquear la interfaz.

### 21.10 Registro de errores visible

- Cada error es un **evento estructurado**: fecha, nivel, origen, tarea, elemento afectado, mensaje comprensible, detalle técnico y acción sugerida.
- Pantalla de registro con **filtros** y búsqueda.
- Enlace desde la canción o la tarea que falló hasta su error, y al revés.
- Botón para **copiar o exportar un informe de diagnóstico** (versiones, sistema operativo y errores recientes), sin credenciales.
- Aviso visible solo para lo grave; el resto no interrumpe.
- Archivo de registro con **rotación** en la carpeta de registros del sistema (sección 24.4).

---

## 22. Funcionalidades de prioridad media (en detalle)

Las plantillas de nombre y la descarga en mp3 están en la sección 20.

### 22.1 Filtros avanzados

**Dos niveles de filtrado**, que responden a tu requisito original ("canciones de los anime con los filtros seleccionados"):
1. **Alcance de anime:** qué anime entran, por su estado en la lista (viendo, completado...). Determina de qué anime se consultan las canciones.
2. **Filtro de canciones:** una vez cargadas, se afinan con todos los criterios siguientes.

**Criterios disponibles:**

| Grupo | Campos |
|---|---|
| Anime | Estado en la lista, título (romaji, inglés, nativo y sinónimos), año o rango de años, temporada, formato (serie, película, OVA...), puntuación, géneros, etiquetas del anime, fuente de la lista, excluido o no. |
| Tema y canción | Tipo (OP/ED/inserto), número o rango, título, artista o grupo, sin artista (Unknown), spoiler, NSFW, con o sin vídeo o audio disponible, versión. |
| Local | Estado, etiquetas, duplicada, nueva desde la última sincronización, archivo existente, perfil aplicado, fecha de descarga. |

**Cómo funciona:**
- **Grupos con Y / O.** Se pueden combinar condiciones, por ejemplo: "completados Y (OP O ED) Y estado Pendiente".
- **Operadores** según el tipo de campo: igual, distinto, contiene, empieza por, entre, mayor o menor, está o no está en la lista.
- **Búsqueda de texto** que ignora mayúsculas y tildes y mira en varios campos a la vez.
- **Vistas guardadas** con nombre (por ejemplo, "Faltantes de completados").
- Los filtros **se reflejan en la dirección de la página**, de modo que al recargar o compartir el enlace se conservan.
- **Contador de resultados** antes de aplicar y acciones en bloque sobre el resultado.
- **El filtrado se hace en el backend**, sobre la base de datos con índices; en la interfaz, paginación o desplazamiento virtualizado para listas de miles de filas.
- Los filtros se pueden **exportar** junto con los resultados (sección 21.7).

### 22.2 Historial de cambios

Registra qué cambió en cada sincronización o importación.

| Qué se anota | Ejemplos |
|---|---|
| Anime | Añadido a la lista, quitado, cambio de estado, cambio de puntuación o progreso. |
| Temas y canciones | Tema nuevo en AnimeThemes, tema retirado, cambio de título o de artista. |
| Fuente | Resultado de la sincronización (correcta, parcial, fallida), duración y disparador (manual o programada). |

**Modelo:** cada sincronización es una entrada, y cada cambio dentro de ella guarda qué elemento, qué campo, el valor anterior y el nuevo.

**Control del ruido.** El progreso de episodios cambia constantemente y llenaría el historial. Por defecto se **agrupa** o se **ignora** el cambio de solo progreso, con opción de mostrarlo.

**Pantalla:** línea de tiempo por sincronización, con un resumen (por ejemplo, "+3 anime, 2 cambios de estado, 12 temas nuevos"), detalle desplegable, filtros por tipo de cambio y una insignia de "novedades" en el menú.

**Mantenimiento:** política de retención (por ejemplo, conservar los últimos meses o las últimas N sincronizaciones) con un resumen de lo antiguo. No incluye deshacer cambios: es un registro, no una copia de versiones. Opcionalmente puede registrar también tus acciones locales (cambios de estado), útil para auditar.

### 22.3 Sincronización programada

Una aplicación local solo puede sincronizar mientras esté en marcha, a menos que se apoye en el sistema operativo.

| Opción | Cómo funciona | Ventajas | Inconvenientes |
|---|---|---|---|
| **A. Planificador dentro de la aplicación** | El backend lanza la sincronización a las horas indicadas mientras está abierto. | Igual en Windows y Linux, y sencillo. | Solo funciona con la app abierta. |
| **B. Planificador del sistema** | El Programador de tareas de Windows o un temporizador de usuario de systemd en Linux ejecutan una orden del backend sin interfaz. | Funciona con la app cerrada. | Se configura distinto en cada sistema y exige una orden sin interfaz. |

**Recomendación:** empezar con la **opción A más "ponerse al día" al arrancar** (si se pasó la hora mientras estaba cerrada, sincroniza al abrir). Añadir la B solo si la necesitas.

**Ajustes:**
- Por fuente de lista: frecuencia (manual, cada N horas, diaria, semanal) y franja horaria.
- **Qué incluye:** solo la lista, la lista más las canciones nuevas, o también descargas. Las descargas automáticas deben estar **desactivadas por defecto**.
- Si la sincronización anterior sigue en marcha, **se omite** la nueva.
- Fallos de red: reintentos con espera y, al agotarlos, un aviso en el registro de errores.
- Aviso al terminar (dentro de la aplicación y, si quieres, del sistema).
- Visible en pantalla: **última y próxima ejecución**.
- Las tareas programadas **usan la misma cola** y los mismos límites de peticiones que las manuales, con menor prioridad.
- **Es un ajuste por equipo**: no se exporta ni se comparte entre el PC y el portátil.
- En un portátil conviene evitar sincronizar con batería baja, como opción.

---

## 23. Diseño de ventanas (interfaz)

Las nuevas funcionalidades cambian bastante la interfaz. Esta sección propone una estructura; los diseños finales se hacen en la fase correspondiente.

### 23.1 Principios

- **Escritorio primero.** Pantalla de ordenador, con tablas densas; el portátil es la medida mínima a considerar.
- **El panel de tareas siempre disponible**, porque casi todo trabaja en segundo plano.
- Una tabla de canciones **potente pero legible**: es la pantalla en la que pasarás más tiempo.
- Todo lo que sea importación o configuración compleja va en **asistentes de varios pasos** o paneles laterales, no en ventanas apiladas.
- Acciones destructivas siempre con confirmación y con explicación de lo que ocurrirá.

### 23.2 Mapa de navegación

Menú lateral fijo, con una insignia de aviso donde proceda:

- **Panel** (resumen)
- **Listas** (fuentes) → asistente de importación y cola de revisión
- **Anime**
- **Canciones** → panel de detalle, duplicados y biblioteca local
- **Descargas** (cola) y **YouTube**
- **Historial**
- **Registro de errores**
- **Ajustes** → perfiles de descarga, plantillas, programación, rutas del equipo, FFmpeg, exportar e importar datos

### 23.3 Pantallas

| Pantalla | Para qué | Elementos principales |
|---|---|---|
| **Panel** | Visión general al abrir. | Número de anime y canciones, porcentaje descargado, últimas sincronizaciones, tareas en curso, avisos (FFmpeg ausente, errores recientes). |
| **Listas** | Gestionar las fuentes. | Tarjetas por fuente con estado y última sincronización, botón de refrescar, indicador de programación, "Añadir fuente". |
| **Asistente de importación** | Pegar un enlace o cargar un archivo. | Pasos de la sección 17.4, vista previa y resumen final. |
| **Revisión de coincidencias** | Resolver filas dudosas de CSV y Excel. | Fila original a la izquierda, candidatos a la derecha, botones de aceptar o descartar. |
| **Anime** | Ver los anime de la lista. | Filtros por estado con contadores, búsqueda, tabla o cuadrícula con carátula, selección múltiple, "ver canciones", "excluir". |
| **Canciones** | La pantalla principal. | Ver 23.4. |
| **Detalle de canción** | Todo sobre una canción. | Panel lateral: versiones, vídeos y audio disponibles, episodios, archivo local, estado, etiquetas, notas y historial. |
| **Duplicados** | Revisar grupos. | Grupos con los miembros, acciones por grupo. |
| **Biblioteca local** | Resultados del escaneo. | Coincidencias confirmadas, pendientes de confirmar, archivos sin pareja, archivos perdidos. |
| **Descargas** | Cola de tareas. | Filas con progreso, perfil usado, pausa, cancelar, reintentar y el registro de cada tarea. |
| **YouTube** | Descargar listas. | Campo para pegar el enlace, lista de vídeos con casillas y estado, selector de perfil. |
| **Historial** | Cambios entre sincronizaciones. | Línea de tiempo, resumen y filtros. |
| **Registro de errores** | Diagnóstico. | Tabla filtrable, detalle técnico, copiar diagnóstico. |
| **Ajustes** | Configuración. | Pestañas: rutas del equipo, perfiles de descarga, plantillas con vista previa, programación, API y límites, datos (exportar e importar), apariencia e idioma. |

### 23.4 Pantalla de canciones (esbozo)

```
+--------------------------------------------------------------------------+
| Canciones     [Buscar...........]  [Vista guardada v]  [Filtros (3)]     |
| Estado: Pendiente(128) Descargada(412) No encontrada(9) Ignorada(31) ... |
+--------------------------------------------------------------------------+
| [ ] Anime              Tema   Título        Grupo      Estado   Etiquetas|
| [ ] Naruto Shippuden   OP16   Silhouette    KANA-BOON  Descarg. Favorita |
| [ ] Naruto Shippuden   ED1    (título)      (grupo)    Pendiente         |
| [ ] (otro anime)       OP1    (título)      Unknown    No encon. Revisar |
+--------------------------------------------------------------------------+
| 3 seleccionadas:  [Descargar v] [Cambiar estado v] [Etiquetar v] [Ignorar]|
+--------------------------------------------------------------------------+
```

- **Columnas:** anime, tema (OP16), título, grupo, estado, etiquetas, indicador de archivo, marcas (spoiler, NSFW, duplicada, nueva) y acciones. El usuario elige qué columnas ver y su orden.
- **Agrupar por anime** como opción.
- **Panel de filtros avanzados** desplegable, con los grupos Y / O de la sección 22.1.
- **Barra de acciones en bloque** que aparece al seleccionar filas.
- Al pulsar una fila se abre el **detalle** en un panel lateral, sin salir de la tabla.

### 23.5 Componentes que se reutilizan

Tabla de datos con selección y columnas configurables, insignia de estado, selector de etiquetas, constructor de filtros, selector de perfil de descarga, panel de tareas, asistente por pasos y panel de detalle.

### 23.6 Estados de pantalla y accesibilidad

- **Vacía** (sin datos aún: explica qué hacer), **cargando** (esqueletos), **error** (mensaje claro y reintento) y **sin resultados** (con botón de limpiar filtros).
- Navegable con teclado y con etiquetas descriptivas; contraste suficiente; color acompañado de icono o texto.
- Modo claro y oscuro, e idioma de la interfaz (los títulos de anime con elección entre romaji, inglés y nativo).

### 23.7 Flujos clave

1. **Primer uso:** Listas → añadir fuente → sincronizar → Anime → elegir alcance → obtener canciones → Canciones.
2. **Revisión semanal:** abrir Panel → ver avisos e Historial → filtrar por "Nueva" → descargar.
3. **Descarga por lotes:** Canciones → filtrar → seleccionar → elegir perfil → Descargas → seguimiento.

---

## 24. Estructura de carpetas

### 24.1 Repositorio completo

Nombre provisional del paquete: `animusic` (cámbialo cuando elijas el nombre del proyecto). Todos los nombres de archivos y carpetas van en **minúsculas**, con guiones en el frontend y guiones bajos en Python.

```
animusic/
├── README.md
├── justfile                      # comandos comunes (arrancar, probar, formatear...)
├── .gitignore  .gitattributes  .editorconfig
├── .python-version  .nvmrc
├── .vscode/
│   ├── extensions.json           # extensiones recomendadas
│   └── settings.json             # ajustes compartidos del editor
├── .github/
│   └── workflows/
│       └── ci.yml                # pruebas en Windows y Linux
├── docs/
│   ├── guia-proyecto.md          # este documento
│   ├── instalacion-windows.md
│   ├── instalacion-cachyos.md
│   ├── arquitectura.md
│   ├── decisiones/               # registro de decisiones (una por archivo)
│   └── disenos/                  # bocetos de pantallas
├── backend/
│   ├── pyproject.toml            # dependencias y herramientas
│   ├── uv.lock                   # versiones exactas (se sube a Git)
│   ├── alembic.ini
│   ├── migrations/
│   │   ├── env.py
│   │   └── versions/             # una migración por cambio de esquema
│   ├── src/
│   │   └── animusic/
│   │       ├── __main__.py       # punto de arranque
│   │       ├── config/           # ajustes y rutas por sistema operativo
│   │       ├── domain/           # entidades y reglas (sin librerías externas)
│   │       │   ├── entities/     # anime, entrada_lista, tema, cancion, artista, etiqueta...
│   │       │   ├── values/       # estados, codigo_tema, plantilla_nombre
│   │       │   └── services/     # numeración de temas, detección de duplicados
│   │       ├── application/
│   │       │   ├── use_cases/    # sincronizar_fuente, importar_archivo, descargar_canciones...
│   │       │   └── ports/        # interfaces: proveedor_listas, proveedor_temas, descargador,
│   │       │                     #   procesador_audio, repositorios, escaner_biblioteca
│   │       ├── adapters/
│   │       │   ├── anilist/      # cliente, consultas y conversión de datos
│   │       │   ├── myanimelist/  # lector del XML y, opcional, cliente por usuario
│   │       │   ├── files/        # lectores de csv y xlsx y mapeo de columnas
│   │       │   ├── animethemes/  # cliente y conversión de datos
│   │       │   ├── youtube/      # adaptador de yt-dlp
│   │       │   ├── audio/        # ffmpeg (recorte y normalización), etiquetas ID3
│   │       │   ├── persistence/  # modelos, repositorios, sesión de base de datos
│   │       │   ├── platform/     # carpetas por sistema, limpieza de nombres, búsqueda de ffmpeg
│   │       │   └── scheduling/   # planificador de sincronizaciones
│   │       ├── api/
│   │       │   ├── main.py       # creación de la aplicación
│   │       │   ├── security.py   # control de orígenes y acceso local
│   │       │   ├── routers/      # un archivo por área: fuentes, anime, canciones, etiquetas,
│   │       │   │                 #   descargas, youtube, importaciones, historial, ajustes...
│   │       │   └── schemas/      # formas de las peticiones y respuestas
│   │       ├── tasks/            # cola, trabajadores y limitador de peticiones
│   │       └── static/           # frontend compilado (no se sube a Git)
│   └── tests/
│       ├── unit/
│       ├── integration/
│       └── fixtures/             # respuestas grabadas de APIs, audios de prueba, csv y xlsx de ejemplo
├── frontend/
│   ├── package.json  package-lock.json
│   ├── vite.config.ts  tsconfig.json  eslint.config.js  index.html
│   ├── public/
│   ├── e2e/                      # pruebas de extremo a extremo (Playwright)
│   └── src/
│       ├── main.tsx
│       ├── app/                  # rutas, proveedores y estructura general de la ventana
│       ├── api/                  # tipos generados del contrato y cliente
│       ├── features/             # una carpeta por área
│       │   ├── dashboard/  sources/  import-wizard/  match-review/
│       │   ├── anime/  songs/  tags/  duplicates/  library/
│       │   ├── downloads/  youtube/  history/  errors/  settings/
│       ├── components/
│       │   ├── ui/               # componentes de base
│       │   ├── data-table/  task-drawer/  status-badge/  filter-builder/
│       ├── hooks/  lib/  stores/  i18n/  styles/  test/
└── scripts/                      # solo si hiciera falta algo que just no cubra
```

Cada carpeta de `features` contiene sus propios componentes, consultas al backend, tipos y pruebas, para que un área se pueda entender, cambiar o borrar sin tocar las demás.

### 24.2 Qué hace cada parte del backend

| Carpeta | Responsabilidad | Puede depender de |
|---|---|---|
| `domain` | Entidades y reglas puras: qué es un tema, cómo se construye el código OP16, cuándo dos canciones son duplicadas. | Nada |
| `application` | Casos de uso y la definición (puertos) de lo que necesita del exterior. | `domain` |
| `adapters` | Implementaciones concretas de esos puertos: AniList, MyAnimeList, archivos, AnimeThemes, yt-dlp, FFmpeg, SQLite, sistema operativo. | `application` y `domain` |
| `api` | Traduce las peticiones HTTP a casos de uso. | `application` |
| `tasks` | Cola de trabajos, ejecución en segundo plano y control de velocidad. | `application` |
| `config` | Ajustes y rutas. | Nada del resto |

### 24.3 Regla de dependencias

Las flechas solo van hacia dentro: **adaptadores y API conocen la aplicación; la aplicación conoce el dominio; el dominio no conoce a nadie**. Para que no se rompa sin darte cuenta, se puede comprobar automáticamente en la integración continua con una herramienta de análisis de importaciones (como import-linter).

### 24.4 Dónde guarda cada sistema los datos en ejecución

Fuera del repositorio, y calculado con platformdirs. Valores habituales:

| Qué | Windows | CachyOS (Linux) |
|---|---|---|
| Base de datos y datos persistentes | Dentro de AppData, en una carpeta de la aplicación | `~/.local/share/animusic/` |
| Configuración del equipo (rutas, credenciales) | Dentro de AppData, en una carpeta de la aplicación | `~/.config/animusic/` |
| Caché y archivos temporales de descarga | Carpeta de caché del usuario | `~/.cache/animusic/` |
| Registros | Dentro de AppData | `~/.local/state/animusic/` |
| Descargas finales y biblioteca de mp3 | La que elijas en Ajustes | La que elijas en Ajustes |

### 24.5 Convenciones

- Python: nombres de archivos y módulos en minúsculas con guiones bajos.
- Frontend: nombres de archivos en minúsculas con guiones, incluso los de componentes (una convención común y a prueba de errores de mayúsculas entre sistemas).
- Pruebas junto a lo que prueban en el frontend, y en una carpeta aparte en el backend.
- Una decisión de arquitectura importante = un archivo breve en `docs/decisiones`.

---

## 25. Instalación y uso del stack paso a paso

> Esta sección sí contiene **comandos**, porque pediste detalles de instalación y uso. Son comandos de las herramientas, no código del proyecto. Los identificadores de paquetes pueden cambiar; si alguno falla, búscalo con la herramienta (`winget search`, `pacman -Ss`).

### 25.1 Qué se instala

| Herramienta | Para qué | Windows | CachyOS |
|---|---|---|---|
| Git | Control de versiones | winget | pacman |
| uv | Python, entornos y dependencias | winget | pacman |
| Node.js (LTS) y npm | Frontend | winget | pacman |
| FFmpeg | Audio | winget | pacman |
| just | Comandos comunes (opcional) | winget | pacman |
| VS Code | Editor | winget | AUR |

Python no se instala por separado: uv lo descarga con la versión que fije el proyecto.

### 25.2 Instalación en Windows (PowerShell)

```
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Gyan.FFmpeg -e
winget install --id Casey.Just -e
winget install --id Microsoft.VisualStudioCode -e
```

Cierra y abre la terminal después, para que se actualice la variable PATH.

### 25.3 Instalación en CachyOS

```
sudo pacman -Syu
sudo pacman -S git ffmpeg uv nodejs npm just
yay -S visual-studio-code-bin
```

Comprueba los nombres de los paquetes con `pacman -Ss nombre` si alguno no se encuentra. Los paquetes del AUR los mantiene la comunidad; revisa lo que instalas.

### 25.4 Comprobar que todo funciona

En ambos sistemas deberían responder con una versión:

```
git --version
uv --version
node --version
npm --version
ffmpeg -version
```

Con FFmpeg conviene comprobar además que incluye el codificador de mp3 (la propia aplicación lo comprobará, sección 21.6).

### 25.5 Configurar Git

```
git config --global user.name "Tu nombre"
git config --global user.email "tu@correo"
git config --global init.defaultBranch main
ssh-keygen -t ed25519 -C "tu@correo"
```

Después añade la clave pública (el archivo que termina en `.pub`) a tu cuenta de GitHub o GitLab. Los saltos de línea los controla `.gitattributes` en el proyecto, así que no hace falta tocar nada más.

### 25.6 Crear el proyecto

1. Crea el repositorio en GitHub y clónalo en una carpeta **sin sincronización en la nube**.
2. Backend: `uv init backend` crea la estructura; en esa carpeta `uv python pin 3.14` fija la versión de Python (usa la misma en ambos equipos) y `uv add` añade librerías.
3. Frontend: `npm create vite@latest frontend -- --template react-ts` crea el proyecto; en esa carpeta `npm install` instala las dependencias.
4. Añade los archivos de raíz (`.gitignore`, `.gitattributes`, `.editorconfig`, `justfile`, `.vscode`).
5. Primer commit y `git push`.

### 25.7 Cómo se usa cada herramienta

**uv (Python)**

| Orden | Qué hace |
|---|---|
| `uv python pin 3.14` | Fija la versión de Python del proyecto (crea `.python-version`). |
| `uv add paquete` | Añade una dependencia al proyecto y la instala. |
| `uv add --dev paquete` | Añade una dependencia solo de desarrollo (pruebas, formato). |
| `uv sync` | Instala exactamente lo que dice el archivo de bloqueo. Es lo que haces al clonar el proyecto en el otro equipo. |
| `uv run comando` | Ejecuta un comando dentro del entorno del proyecto, sin activar nada a mano. |

Librerías previstas para el backend: FastAPI (con su servidor), httpx, SQLModel, Alembic, platformdirs, yt-dlp, mutagen (etiquetas ID3), rapidfuzz (comparación aproximada), openpyxl (Excel), un detector de codificación, un planificador y, de desarrollo, pytest, respx, Ruff y un comprobador de tipos.

**Arrancar el backend en desarrollo**

`uv run uvicorn animusic.api.main:app --reload` lo inicia en el puerto 8000 con recarga automática al guardar. FastAPI ofrece además documentación interactiva en el navegador, en la ruta `/docs`, y el contrato en `/openapi.json`.

**Alembic (migraciones de la base de datos)**

| Orden | Qué hace |
|---|---|
| `uv run alembic revision --autogenerate -m "descripcion"` | Compara los modelos con la base de datos y genera una migración. **Revísala siempre antes de aplicarla.** |
| `uv run alembic upgrade head` | Aplica las migraciones pendientes. |
| `uv run alembic downgrade -1` | Deshace la última (solo en desarrollo). |

**npm y Vite (frontend)**

| Orden | Qué hace |
|---|---|
| `npm install` | Instala las dependencias del archivo de bloqueo. |
| `npm install paquete` | Añade una dependencia. |
| `npm run dev` | Servidor de desarrollo en el puerto 5173, con recarga instantánea. |
| `npm run build` | Genera la versión de producción en la carpeta de salida. |
| `npm run lint` | Ejecuta ESLint. |

Paquetes previstos: TanStack Query, TanStack Table y TanStack Virtual, React Router, Zustand, React Hook Form y Zod, Tailwind CSS y la librería de componentes elegida. Para Tailwind y shadcn/ui, sigue las instrucciones oficiales actuales, porque cambian con frecuencia.

**Tipos generados del contrato**

Con el backend en marcha, `npx openapi-typescript http://localhost:8000/openapi.json -o src/api/schema.d.ts` genera los tipos del frontend. Se repite cada vez que cambia la API; conviene dejarlo como un comando de `just`.

**Pruebas y calidad**

| Orden | Qué hace |
|---|---|
| `uv run pytest` | Pruebas del backend. |
| `uv run ruff check` y `uv run ruff format` | Revisa y formatea el código Python. |
| `npx vitest` | Pruebas unitarias del frontend. |
| `npm init playwright@latest` y `npx playwright test` | Instala y ejecuta las pruebas de extremo a extremo. |

**just**

Defines una vez los comandos y los ejecutas igual en ambos sistemas. Recetas recomendadas (solo nombres): `instalar`, `backend`, `frontend`, `probar`, `formatear`, `generar-api`, `compilar`.

### 25.8 Cómo se comunican las dos partes en desarrollo

- El backend escucha en el puerto 8000 y el servidor de Vite en el 5173.
- En la configuración de Vite se indica que las rutas que empiezan por `/api` se **reenvían** al backend. Así el navegador cree que habla con un único servidor y no hay problemas de CORS.
- En modo "uso diario" no se necesita Vite: se ejecuta `npm run build`, el resultado se copia a la carpeta `static` del backend y este lo sirve entero. Basta abrir la dirección local en el navegador.

### 25.9 Flujo diario de trabajo

1. `git pull` para traer lo último.
2. `uv sync` y `npm install`, si cambiaron las dependencias.
3. Arrancar backend y frontend (dos terminales o `just`).
4. Cambiar, probar en el navegador y escribir o ejecutar pruebas.
5. `just formatear` y `just probar`.
6. Commit pequeño y descriptivo, y `git push`.

### 25.10 Problemas típicos de instalación

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `winget` instala pero el comando no existe | La terminal no ha recargado el PATH | Cerrar y abrir la terminal. |
| Una librería de Python no instala (Windows) | No hay versión precompilada para tu Python | Comprobar su compatibilidad con tu versión; probar una versión anterior de la librería. |
| `pip` se queja de "entorno gestionado externamente" (CachyOS) | Arch impide instalar en el Python del sistema | Usar siempre uv; no usar pip global. |
| "FFmpeg no encontrado" | No está en el PATH | Instalarlo o indicar su ruta en Ajustes. |
| "Puerto ya en uso" | Otro proceso ocupa el 8000 o el 5173 | Cerrarlo o cambiar el puerto. |
| El frontend no encuentra la API | Falta el reenvío de `/api` o el backend no está en marcha | Revisar la configuración de Vite y arrancar el backend. |
| Errores al instalar paquetes de Node | Versión de Node distinta | Usar la misma que indica `.nvmrc`. |
| Texto con caracteres raros al importar CSV | Codificación mal detectada | Elegirla a mano en el asistente. |

---

## 26. Impactos y decisiones pendientes

Estos son los puntos que los cambios nuevos afectan y que conviene decidir o vigilar.

| # | Tema | Por qué importa | Recomendación | Decidir antes de |
|---|---|---|---|---|
| 1 | **Origen del audio** (AnimeThemes o YouTube) | Cambia la calidad, la fiabilidad y las condiciones de uso. | AnimeThemes como principal y YouTube como alternativa; revisar las condiciones de uso de AnimeThemes. | Fase 4 |
| 2 | **Calidad del mp3** | Es recompresión con pérdida: no mejora la fuente. | V0 por defecto, una sola codificación. | Fase 4 |
| 3 | **Un archivo por canción o por tema** | Afecta a duplicados, nombres y biblioteca. | Un archivo por tema por defecto, con opción de compartir. | Fase 3 |
| 4 | **Estado en el tema, no en la canción** | Una canción repetida en varios temas no debe cambiar de estado por sí sola. | Estado por tema, enlazado a un archivo compartido si procede. | Fase 3 |
| 5 | **Varias fuentes de lista y varios identificadores** | El anime puede venir con identificador de AniList, de MyAnimeList o ninguno. | Guardar ambos identificadores, opcionales. | Fase 1 |
| 6 | **Coincidencias por título en CSV y Excel** | Son imprecisas y pueden ser erróneas. | Cola de revisión manual y memoria de las decisiones. | Fase 6 |
| 7 | **Concurrencia en SQLite** | Sincronización, descargas y escaneo escriben a la vez. | Modo de registro previo (WAL), transacciones cortas y un único escritor. | Fase 0 |
| 8 | **Límites de las APIs compartidos** | Varias tareas llaman a la vez. | Un único limitador global. | Fase 1 |
| 9 | **Seguridad del servidor local** | Cualquier página web abierta en tu navegador podría intentar llamar a `localhost`. | Escuchar solo en la dirección local, permitir solo el origen de tu propia interfaz y valorar un token de sesión. | Fase 0 |
| 10 | **Credenciales** (por ejemplo, el identificador de cliente de MyAnimeList) | No deben quedar en el repositorio ni en la exportación. | Guardarlas en el almacén de credenciales del sistema o en la configuración del equipo. | Fase 6 |
| 11 | **Archivos del usuario** | Un fallo podría borrar o renombrar música. | Operar solo dentro de las carpetas configuradas, escáner de solo lectura y confirmación para todo lo destructivo. | Fase 4 |
| 12 | **Licencia de FFmpeg** | Incluirlo en un ejecutable implica obligaciones. | Exigir su instalación en lugar de empaquetarlo. | Fase 9 |
| 13 | **Rendimiento con miles de filas** | Tablas con decenas de miles de temas. | Índices, filtrado en el backend y desplazamiento virtualizado. | Fase 3 |
| 14 | **Espacio en disco y temporales** | Descargas grandes, originales conservados. | Comprobar espacio libre, limpiar temporales y política de conservación. | Fase 4 |
| 15 | **Programación distinta por equipo** | PC y portátil pueden tener horarios e ideas distintas. | Ajuste por equipo, no exportable. | Fase 5 |
| 16 | **Idioma de los títulos** | AniList da romaji, inglés y nativo. | Preferencia de idioma en Ajustes que afecte a pantalla y plantillas. | Fase 3 |
| 17 | **Copias de seguridad antes de migrar** | Una migración fallida puede dañar la base de datos. | Copia automática del archivo antes de cada migración. | Fase 0 |
| 18 | **Alcance total** | Las funcionalidades han crecido bastante. | Construir por fases y fijar un producto mínimo útil (ver sección 13). | Ahora |

---

## 27. Siguientes pasos

1. Decidir las cuestiones de la sección 26 marcadas para las fases 0 y 1 (SQLite concurrente, seguridad local, copias antes de migrar, identificadores múltiples) y la del origen del audio.
2. Elegir el nombre del proyecto (sustituirá a `animusic`) y la herramienta de comandos (`just` u otra).
3. Preparar **los dos equipos** siguiendo las secciones 5 y 25, y crear el repositorio con la estructura de la sección 24.
4. Revisar la documentación oficial de AniList, AnimeThemes y, si vas a usarla, MyAnimeList, y anotar los campos exactos.
5. Afinar el modelo de datos de la sección 9 con las respuestas reales de las APIs.
6. Hacer un boceto en papel de la pantalla de canciones (sección 23.4) antes de empezar la fase 3.

Cuando quieras pasar al código, pídelo explícitamente y lo haremos paso a paso, fase por fase.

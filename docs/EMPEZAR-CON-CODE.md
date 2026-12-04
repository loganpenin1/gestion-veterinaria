# Cómo arrancar con Claude Code (para Lucas)

La carpeta `E:\Claude\VetHub` ya tiene todo el proyecto. Falta instalar una cosa, abrir la carpeta en Code y conectarla con GitHub.

## 1. Instalar Git (una sola vez)
1. Bajalo de **git-scm.com** → Download for Windows.
2. Instalalo con todas las opciones por defecto (Next, Next…).
3. Cerrá la app de Claude del todo (también del ícono al lado del reloj) y volvé a abrirla.

¿Python? Si no lo tenés, bajalo de **python.org** y en el instalador tildá «Add python.exe to PATH». Claude Code lo usa para las pruebas.

## 2. Abrir el proyecto en Code
En la app de Claude: pestaña **Code** → elegí la carpeta `E:\Claude\VetHub`.

## 3. Primer mensaje (copialo tal cual)
> Leé CLAUDE.md y docs/CONTEXTO.md. Esta carpeta tiene el proyecto pero todavía no está conectada a GitHub: conectala con
> `git init -b main`, `git remote add origin https://github.com/loganpenin1/gestion-veterinaria.git`, `git fetch origin` y `git reset origin/main`,
> y verificá con `git status` que no haya diferencias (no borres ni pises nada). Va a figurar `.mcp.json` como borrado porque no se pudo copiar: restauralo con `git checkout -- .mcp.json`. Después instalá Playwright y corré las pruebas de `tests/`.
> Al final contame en 5 líneas cómo está armado VetHub y qué reglas tenés que respetar.

## 4. Conectar Supabase
- Escribí `/mcp` en Code.
- Elegí **supabase** y después **Authenticate**.
- Se abre el navegador: entrá con tu cuenta de Supabase y elegí la organización del proyecto.

La conexión ya está limitada a este proyecto (archivo `.mcp.json`). Si Code te pregunta si aprobás el servidor «supabase» de este proyecto, decile que sí.

## 5. La primera vez que suba cambios
Git abre el navegador para que entres con tu cuenta de GitHub. Eso lo hacés vos; después queda recordado.

## Cómo pedirle cosas
- Igual que en el chat: capturas y pedidos en castellano.
- Pedile que pruebe y que suba la versión. Ya lo sabe por CLAUDE.md, pero no está de más.
- Si algo no te convence: «volvé a como estaba antes». Con Git todo tiene historial y se puede deshacer.

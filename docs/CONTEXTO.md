# VetHub: contexto y decisiones

Complemento de `CLAUDE.md`. Explica **por qué** las cosas son como son, para no deshacer decisiones que ya se tomaron con Lucas. Se escribió al mudar el proyecto del chat de Claude a Claude Code (diciembre de 2026, versión 0.12.6).

## Cómo trabaja Lucas
- **Perfil y estilo:**
  - Es médico, no programador. Prueba todo él mismo, en la PC y en el celu, y manda capturas.
  - Habla en rioplatense y le gusta la honestidad: si algo es mala idea o tiene un costo, decíselo.
- **Cómo pide las cosas:**
  - Pide cambios chicos y visuales, de a varios por mensaje. Hacelos todos y contestá con una lista corta de qué cambió.
  - Cuando manda una captura con algo raro, primero averiguá la causa real (mirando código y, si hace falta, los datos de la demo en Supabase). Después arreglá, y contale la causa en una línea.
- **Qué hacer en cada entrega:**
  - Probar antes de decir «listo». Si es visual, sacar captura y mirarla.
  - Subir la versión y escribir en el CHANGELOG, en lenguaje de usuario.
  - Hacer push.
  - Avisarle qué tiene que mirar.
- **Le preocupa que algo se rompa.** Ante la duda, cambio mínimo y prueba.

## Decisiones de producto (no cambiar sin hablarlo)
### Usuarios, soporte y seguridad
- **Usuario de soporte:**
  - El soporte (`admin`, `sup:true`) entra a cualquier vete de dos formas. En «modo soporte» lo que hace no aparece en la actividad de la vete. En «control total» aparece como «Administración».
  - El dueño de la vete no ve la actividad de soporte.
  - Los guardados de soporte no cuentan como «Última actividad» (`updated_by='soporte~…'`).
- **Sin 2FA** para usuarios: es molesto para una vete.
- **Login:** usuario y contraseña, no email.
  - Internamente cada usuario tiene un email ficticio `login@cuentas.…`.
  - El email real de contacto va aparte, en `cuentas.email_contacto` / «Mi perfil».
- **Olvidé mi contraseña:** manda un código al email de contacto (función `recupero`). Si el usuario no cargó email, tiene que pedirle al administrador.
- **Prefijo (Dr./Dra./Lic./Enf./ninguno):**
  - Se elige en la configuración de usuarios y se guarda aparte (`u.pre`, `u.nom`). El nombre visible es `withPre(pre, nom)`.
  - En la firma, el prefijo sale siempre del perfil (`sigName`, `sigDisp`).
  - Al renombrar, el nombre viejo queda en `u.alias` para que los registros viejos sigan encontrando a la persona (`userByName`).
- **Firma electrónica:**
  - Dibujo o foto, más nombre, matrícula y aclaración.
  - Queda un hash del contenido para verificar que no cambió. No es firma digital con certificado, y así se le dice al usuario.
  - En el PDF, «Firmado electrónicamente» va chiquito, casi al pie.
- **Matrícula:** dos campos opcionales, nacional (`u.mn`) y provincial (`u.mp`). Se guardan solo los números y se muestran con puntos («MN 152.152 · MP 4.321», `matTxt`).
  - Se carga solo en el perfil (o la cambia el administrador desde Usuarios y permisos). «Mi firma» la toma de ahí.
  - El texto libre de antes (`u.mat` / `u.sig.mat`) se sigue mostrando hasta que se complete MN o MP; no se adivina a qué campo corresponde.
- **El administrador edita los datos del personal** desde «editar» en Usuarios y permisos: prefijo, nombre, email, teléfono, aclaración y matrículas (`staffFields` / `applyStaff`, compartidos con Mi perfil).
### Agenda
- **Agendas:** cada agenda es una columna. Puede ser una persona, un servicio o un lugar.
  - Al crear un usuario se tilda si tiene agenda; viene tildado salvo para Administración.
  - Días y horarios por agenda, con ausencias (vacaciones, congreso).
- **Qué columnas se ven en el día:**
  - No se muestran las agendas que ese día de la semana no atienden.
  - Si atienden pero no vienen (ausencia), se ven en gris con el motivo.
  - Si atienden, se ven aunque no tengan turnos.
- **Guardias:** opcionales por vete (no todas tienen).
  - Se activan con un tilde al pie de «Gestionar agendas».
  - Tienen su propio botón «Gestionar guardias», su propia ventana y su propio color (`--guard`, azul), distinto del color de la vete.
  - Hay columna «Guardia» en la agenda del día.
- **Botón «Recordar (n)»:** naranja, a la izquierda de Día/Semana, para que las flechas de fecha no se muevan. Verde cuando ya se recordó a todos.
### Internación
- **Indicaciones por tipo** (`h.plan`, campo `k`): `int` cada X h, `once` dosis única, `prn` si hace falta, `cri` infusión continua, `flu` fluidoterapia, `ctl` control. Las viejas no tienen `k` (texto libre en `dose`, horarios fijos en `times`) y se siguen mostrando igual.
  - Los horarios de cada día salen de `indSlots(l, fecha)` a partir de `start` y `every` (o `chk` para los controles de infusión y fluidos), cortando en `until` y `off.at`.
  - Lo dado sigue en `h.given['id|fecha|hora']`.
- **Nunca se borra una indicación que tuvo dosis:** se suspende (`off`, con quién, cuándo y motivo). «Cambiar» suspende la anterior y crea una nueva con `prev`. «Borrar» es solo para cargas por error sin dosis.
- **Cálculos** (`indCalc`): con el peso del paciente y la concentración opcional. Comprimidos en cuartos. Goteo: macrogotero 20 gotas/mL, microgotero 60.

### Stock y compras
- **Proveedores de cada producto:** `p.provs` es una lista de ids de proveedor. Vacía significa que se le puede comprar a cualquiera; es lo de siempre y no hay que forzar a cargarla.
  - Se tilda desde Proveedores → «Productos (n)» o desde Editar producto.
  - En Nueva compra la lista se agrupa según el proveedor elegido: los suyos, los sin proveedor fijo y los de otros. No se esconde nada.
- **Borrar vs. archivar:** un producto o proveedor con historial (compras, aplicaciones en pacientes) no se borra: se archiva (`off: true`) para que el historial siga encontrándolo con `prod(id)` / `prov(id)`. Las listas para elegir usan `PR()` / `PV()`, que dejan afuera los archivados. Un proveedor con deuda no se archiva.
- **Nueva compra:** arranca con una fila y se suman con «+ Agregar producto», hasta 60 (`CP_MAX`).

### Cobros y turnos (decidido con Lucas el 5/12/2026, versión 0.19.0)
- **Idea central:** el turno es la «orden», como en un servicio de imágenes. Recepción lo cobra y el profesional atiende esa orden sin ocuparse de la plata. Hay vetes donde el veterinario hace todo, así que las dos formas tienen que convivir.
- **Estado de pago del turno:** cada turno (y cada paciente agregado a la sala sin turno) muestra «Sin cobrar», «Seña $X» o «Pagado». Se ve en la agenda, la sala y la ficha.
- **Tres momentos para cobrar:**
  - **Seña al dar turno:** desactivada por defecto. Si la vete la activa en Configuración, es opcional para quien da el turno, con un monto sugerido que se puede cambiar. Si el paciente no viene, la seña queda a favor en su cuenta y la vete decide si la devuelve.
  - **Antes de la atención:** botón «Cobrar» en el turno (agenda y sala). Lleva al mostrador con el servicio del turno cargado y la seña descontada.
  - **Después:** lo que el veterinario agrega y no estaba pago queda en «Para cobrar» del mostrador, como siempre.
- **Tipo de turno:** se sigue escribiendo libre, pero también se puede elegir de la lista de servicios y productos (lo maneja más que nada recepción). Si no se eligió, se busca el servicio más parecido por nombre.
- **Lado del veterinario:**
  - Cartel verde bien notorio en la ficha cuando la mascota tiene turno hoy o está en la sala, con «Atender turno».
  - Si escribe la evolución sin tocar el botón, la ventana de confirmación trae tildado «Corresponde al turno de las HH:MM», para que el turno no quede sin atender.
  - Al cerrar, lo ya pagado no se vuelve a anotar (antes se duplicaba la consulta si recepción la había cobrado).
  - Una evolución que no es de un turno no genera cobro por defecto: en la confirmación hay un tilde «Agregar para cobrar», destildado.
  - En Configuración la vete elige si al terminar se ofrece «Cobrar ahora» (a quienes tienen permiso de caja, o a nadie).
- **Referencias de otros sistemas** (buscadas el 5/12/2026):
  - Veterinari (Chile): cada turno o llegada abre una «atención» que junta lo clínico y lo facturable. https://www.comparasoftware.com/veterinari
  - Provet Cloud: arma la factura sola desde lo que hizo el profesional y la lista de precios. https://www.softwaredoit.es/provet-cloud/provet-cloud.html
  - ezyVet: la seña se registra como comprobante aparte y después se descuenta; el turno pagado se marca con «$» en la agenda. https://docs.ezyvet.com/browse-documentation/ezyvet/refunds/credit-notes/make-an-invoice-for-a-deposit
  - MoeGo: pago adelantado a cuenta del turno, que sigue abierto hasta terminar la atención. https://help.moego.pet/en/articles/13262597-new-invoice-v4-take-prepayment
- **Respaldo previo al cambio:** etiqueta `respaldo-0.18.1` en GitHub.
- **Cómo está guardado:** el turno lleva `item` ('s:<servicio>' o 'p:<producto>', si se eligió de la lista) y `sena` ({amt, pay, date, who}). Lo que se cobra por el turno es un cargo con `ord` ('a:<turno>' o 'q:<sala>') e `item`; `cc` si se pasó a cuenta corriente, `venta` si se pagó vendiendo el servicio suelto. La seña a favor es un cargo negativo (`ap.senaFav`). Funciones: `ordHoy`, `ordPago`, `ordCargo`, `ordBanner`, `cobroAsk`, `senaCobrar`, `senaFavor`. Configuración en `S.settings.cobro` ({sena, senaMonto, ahora}). Prueba: `tests/cobro_turno.py`.

### Precios especiales (decidido con Lucas el 5/12/2026, versión 0.20.0)
- Descuento **sin tope** y sin permiso aparte: lo puede hacer quien cobra, y queda registrado quién, cuánto y por qué.
- Todo lo que es fijo (grupos de clientes, recargos por medio de pago) se configura en Configuración → Veterinaria y es **opcional**: si no se configura, el mostrador se ve como antes. Lucas pidió que «no abrume».
- Orden de prioridad en un renglón: precio puesto a mano > grupo del cliente > precio de lista. No se acumulan. El descuento o recargo del ticket va sobre el subtotal, y el recargo del medio de pago sobre lo que queda.
- **Cómo está guardado:** `S.settings.precios` = {grupos:[{id,name,pct,cats}], rec:{<medio>:pct}}; el cliente lleva `grupo`. En la venta, cada ítem lleva `base` (precio de lista) y `desc` ({src:'manual'|'cli', txt, pct|fix, why}); la venta lleva `adj` (descuentos y recargos del ticket). Funciones: `precCfg`, `cartPrecios`, `cartTot`, `precCfgHTML`. Prueba: `tests/precios.py`.
- **Promociones con fecha (0.22.0):** `precios.promos` = [{id, name, k ('p:id' | 's:id' | 'cat:Nombre', con 'cat:Servicios' = todos los servicios), pct o fix, desde, hasta ('' = sin fin)}]. Precio final (`fix`) solo para un producto o servicio, no para una categoría, y no se aplica sobre cargos ya hechos (pueden tener la seña descontada). Se arman desde Productos y stock («Promociones») o desde Configuración. Funciones: `promoOn`, `promoPrecio`, `promosHTML`; en el ticket `desc.src = 'promo'`.

### Mostrador, caja y ventas (decidido con Lucas el 5/12/2026, versiones 0.27.0 y 0.28.0)
- **Las ventas no se editan ni se borran: se anulan.** Con motivo, quién y cuándo, y todo vuelve atrás solo: egreso en caja, stock, cargos otra vez pendientes, y en cuenta corriente se quitan los cargos (o se pone uno negativo si ya se habían pagado). Para corregir: anular y volver a hacer. La única edición permitida es cambiar el medio de pago: si es de hoy con la caja abierta se corrige el movimiento; si no, se agrega un par egreso/ingreso de hoy. Quién puede: `cobroCfg().anular` ('venta' o 'admin').
- Las señas (`esSena`) no se anulan desde la venta: se manejan desde el turno.
- La caja se puede reabrir el mismo día (`o.cierres` guarda los cierres anteriores, `o.reab` quién reabrió). Vender con la caja cerrada o sin abrir no se bloquea: la franja de arriba del mostrador (`cajaFranja`) lo avisa.
- Confirmar el cobro (`cobroConfirmar`, form 'cobrok') viene prendido y la vete lo puede apagar (`cobroCfg().confirmar`). En efectivo pide «Paga con» y guarda `paga`/`vuelto` en la venta.
- **Qué guarda la venta para poder anularla:** `items[].k` (clave del renglón), `cashId` (movimiento de caja), `chs` (cargos que cobró), `ccNew` (cargos que creó en cuenta corriente), `anulada` {date, time, who, why}, `payCambios`. Las ventas anteriores a 0.28.0 no tienen esos datos: el stock se devuelve buscando por nombre y la cuenta corriente hay que revisarla a mano.
- Monto a mano: renglones con clave 'x:…', sin grupo ni promoción. Comprobante por defecto «Sin comprobante» (`cobroCfg().doc`).
- Referencias: de MyVete solo se sabe lo público (caja con ingresos, egresos y cierre diario; la venta puede salir de la «comanda» del veterinario). El resto sigue lo habitual en sistemas de comercio.

### Avisos y emails
- **Recordatorios por email:**
  - Turnos, vacunas y desparasitaciones, el día anterior.
  - Automáticos vienen desactivados por defecto; los activa cada vete.
  - Salen todos los días a las 10:00 (cron).
  - El email automático tiene que ser idéntico al manual: por eso `avisos/render.js` se genera desde `index.html` con `build.py`.
- **Email del sistema:**
  - Hay uno solo para todas las vetes. Cada vete pone su nombre y su email para respuestas.
  - El email personal de Lucas nunca aparece en lo que reciben los dueños.
- **WhatsApp:** se manda con link `wa.me`. No permite texto de link «lindo»; para links cortos haría falta un dominio propio (pendiente).
### Otros
- **Apariencia:** cada usuario puede elegir tema claro u oscuro, ordenar los cuadros del inicio arrastrando y ocultar la línea de la hora.
- **Panel de soporte (tuerca):**
  - Emails del mes y espacio de la base y de archivos contra el plan gratis.
  - Quién usa más, vetes dormidas (más de 7 días sin uso) y aviso general para todas.
  - Copias de seguridad.
- **App de escritorio (experimental):** se instala desde el navegador (Chrome o Edge, con `manifest.webmanifest`), sin instalador ni costos. Por decisión de Lucas, por ahora solo aparece en el Panel de soporte (`instSec`, `ACT.spinstall`); las vetes no ven ningún botón y el cartel automático del navegador se frena (`beforeinstallprompt` con `preventDefault`). Desde la 0.17.0 también hay un programa para Windows (`desktop/`, Electron, instalador por usuario sin permisos de administrador, pensado para compus institucionales, como RadiAnt). Pesa 113 MB y ocupa unos 310 MB instalado. Se publica en GitHub Releases (no gasta Supabase). No está firmado: Windows muestra una advertencia hasta que se compre un certificado de firma (o se publique en la Microsoft Store). **Decisión (4/12/2026):** los clientes usan la web. Si alguno quiere versión de escritorio, se le instala la de Chrome o Edge. El .exe queda en el Panel solo como experimento y no se ofrece. Si algún día se ofrece, conviene rehacerlo con WebView2 (el motor de Edge que ya trae Windows): instalador de 1 a 2 MB en vez de 113, y se puede armar con el compilador de C# que viene con Windows (`csc.exe` de .NET Framework) más las DLL de WebView2.
- **Pantalla completa:** botón solo en la versión app (`fsBtn`, `.fsb`, `toggleFS`). En el navegador usa `keyboard.lock(['Escape'])` para que Esc siga cerrando las ventanitas; en el programa es la pantalla completa de Windows (como F11).
- **Versión** visible abajo a la derecha en la pantalla de veterinarias.

## Estado del piloto (Paunero)
- Usuaria real: una veterinaria con rol de administradora. **No tocar sus datos.**
- **Pendiente de Lucas:** activar en EmailJS «Allow EmailJS API for non-browser applications». Sin eso no salen los emails automáticos ni los de «olvidé mi contraseña».
- **Pendiente de la usuaria:** cargar su email en «Mi perfil».

## Cosas que ya mordieron (para no repetir)
- **Estilos y layout:**
  - `.chip` está declarado después de otras reglas: un estilo nuevo para un chip necesita más especificidad (`.chip.miClase`). Lo mismo pasó con `.btn.remb`.
  - En la barra de la agenda los controles van con `margin-left:auto` para no saltar de línea.
- **Arrastrar para ordenar:** si se mueve el elemento en el DOM durante el arrastre, se pierde el «pointer capture». Los listeners van en `document`.
- **Sincronización:**
  - Si el orden de algo guardado cambia sin cambios reales (ej.: lista de colecciones), se suben cambios en loop y aparece el aviso de «cambios sin guardar» al cerrar. Ordenar antes de guardar.
  - Después de un corte de conexión, el estado pasa a `ok` sin pasar por `error`: el pull se dispara si `CL.downAt` está seteado.
- **Formularios:** leer los campos de un modal **antes** de `closeModal()`.
- **Pruebas con `file://`:** el `localStorage` a veces se borra al recargar. Por eso las pruebas esperan a `CL.ready` y usan pausas.
- **Supabase:**
  - Los secretos de funciones edge no se pueden cargar desde el conector sin que Lucas los tipee; por eso la clave del cron vive en la tabla `config_privada` (sin políticas RLS).
  - `execute_sql` con varias sentencias devuelve solo el resultado de la última.

## Ideas y pendientes (por prioridad aproximada)
1. Sync por partes y archivos a Supabase Storage (hoy todo en base64 dentro de `registros`): es lo que más va a limitar cuando haya muchas vetes o muchas fotos.
2. Arranque sin conexión (service worker).
3. Dominio propio (links cortos, emails desde el dominio).
   - **Plan para los emails** (decidido con Lucas, diciembre de 2026): (1) por ahora sigue EmailJS con el Gmail del sistema, para probar con el piloto; (2) después, botón «Conectar con Gmail» para que cada vete mande desde su propia cuenta (OAuth con permiso `gmail.send`, cuando Google verifique la app); (3) más adelante, emails desde el dominio propio con un servicio de envío (Resend, Brevo o similar), con el nombre de la vete y respuesta a su email.
   - El paso 2 también necesita dominio propio, o al menos un sitio verificable con política de privacidad: Google lo pide para verificar la app. Mientras no está verificada, solo anda con hasta 100 usuarios de prueba y el permiso vence cada 7 días.
   - Ninguna opción le pide al dueño manejar APIs. La contraseña de aplicación de Gmail se descartó: da acceso a todo su correo.
4. Facturación electrónica ARCA (se investigó cómo lo hace MyVete).
5. Precios y planes. Hay borrador de términos y privacidad en un doc aparte.

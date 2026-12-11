# Novedades de VetHub

Versiones `MAYOR.MENOR.ARREGLO`: el último número sube con cada corrección, el del medio con cada función nueva, y `1.0.0` será la primera versión lista para vender.

## 0.29.2 — 11 de diciembre de 2026

- **Compras sin proveedor:** en «Nueva compra» se puede elegir «Sin proveedor», por ejemplo para algo comprado en un negocio de paso. Se suma al stock igual y queda como pagada, porque no hay a quién deberle. También se puede registrar una compra aunque todavía no haya ningún proveedor cargado.

## 0.29.1 — 5 de diciembre de 2026

- **Recuadro «Dueño» más ordenado:** «Otras mascotas» y «Próximos turnos» ahora son desplegables, cerrados de entrada, con la cantidad al lado y un «+» para abrirlos. Dentro de «Próximos turnos» hay un «Dar turno».

## 0.29.0 — 5 de diciembre de 2026

- **Otras mascotas del dueño en la historia clínica:** en el recuadro «Dueño» aparecen las demás mascotas, con foto, especie y edad, y se abren con un toque. También está «Agregar otra mascota», aunque sea la única.
- **Volver desde el perfil del dueño:** si entrás al dueño desde la historia clínica de una mascota, el botón de arriba dice «Volver a la historia clínica de…» y te lleva de nuevo ahí, en vez de a la lista de clientes.

## 0.28.0 — 5 de diciembre de 2026
- **La caja, a la vista en el mostrador:** arriba del mostrador hay una franja con el estado de la caja.
  - Abierta: desde qué hora y cuánto efectivo debería haber, con «Ver caja» y «Cerrar caja».
  - Sin abrir: lo avisa, con «Abrir caja».
  - Cerrada: lo avisa, con «Reabrir caja».
- **Reabrir la caja:** si se cerró y después se sigue cobrando, se puede reabrir el mismo día y volver a cerrar. El cierre anterior queda guardado con quién y a qué hora.
- **Cerrar caja con el detalle por medio de pago:** al cerrar se ve cuánto entró y salió en efectivo, débito, crédito, transferencia y Mercado Pago, además del efectivo que tendría que haber.
- En la pantalla Caja, botón «Ir al mostrador».
- **Confirmar antes de cobrar:** al tocar «Cobrar» aparece el resumen (total, cliente, medio, comprobante y renglones) y el botón «Confirmar cobro».
  - En efectivo pide «Paga con» y calcula el vuelto, o avisa cuánto falta. El vuelto también sale en el cartel de venta cobrada.
  - La vete lo puede apagar en Configuración → Veterinaria → Cobros y turnos.
- **Anular ventas:** desde «Ver» en Últimas ventas o en el Historial de ventas, «Anular venta» con motivo.
  - La venta no se borra: queda tachada como «Anulada», con quién, cuándo y por qué, y no cuenta en los totales.
  - Todo vuelve atrás solo: sale la plata de la caja como egreso, los productos vuelven al stock, y lo que se había cobrado de «Para cobrar» vuelve a quedar pendiente. En cuenta corriente, se saca de la cuenta.
  - Las señas no se anulan desde acá; se manejan desde el turno.
- **Cambiar el medio de pago de una venta** (por ejemplo, se marcó efectivo y era débito). La caja se corrige sola y queda registrado.
- Quién puede anular y cambiar el medio de pago: por defecto, quienes tienen permiso de cobros y caja. La vete puede dejarlo solo para administración.

## 0.27.1 — 5 de diciembre de 2026
- El precio a mano de «Agregar para cobrar» (al guardar una consulta) respeta la opción de la vete «Permitir cobrar un monto a mano». Si está apagada, el campo no aparece y se cobra el precio de la lista.

## 0.27.0 — 5 de diciembre de 2026
- **Monto a mano en el mostrador:** «Monto a mano» abajo del ticket, para cobrar algo que no está en la lista (concepto y monto). Si buscás algo y no aparece, ofrece «Cobrar "…" con monto a mano» con el texto ya puesto. El precio especial del cliente y las promociones no lo tocan. La vete lo puede apagar en Configuración → Veterinaria → Cobros y turnos (viene prendido).
- **Últimas ventas abajo del mostrador:** las 10 más recientes, con hora, cliente, qué se llevó, medio de pago y total, más el total del día y el botón «Historial». La venta recién hecha aparece resaltada en verde.
- **Venta cobrada, bien visible:** al cobrar sale un cartel con un tilde verde grande, «Venta cobrada» (o «Cargado a la cuenta corriente») y el total en grande. El botón es «Nueva venta».
- **Comprobante «Sin comprobante» por defecto.** La vete puede elegir otro en Configuración → Veterinaria → Cobros y turnos. Si en una venta se cambia, la siguiente vuelve al de la vete.
- **Caja: «Registrar ingreso»**, al lado de «Registrar egreso», para la plata que entra sin venta (por ejemplo cambio para la caja). Las ventas y cobros del mostrador siguen entrando solos.

## 0.26.0 — 5 de diciembre de 2026
- **«Cerrar caja» desde el inicio:** con la caja abierta, la sección «Mostrador» del inicio tiene el botón «Cerrar caja» (el mismo de la pantalla Caja: contás el efectivo y queda la diferencia, si hay). Una vez cerrada dice «Caja cerrada a las …».

## 0.25.1 — 5 de diciembre de 2026
- Inicio: los cuadros ya no cortan el texto. «Desparasitaciones» (y otros rótulos largos) pasa al renglón de abajo con guion en vez de cortarse o mostrar una barrita de scroll, y los montos grandes de «Caja chica» bajan debajo del ícono si no entran al lado.

## 0.25.0 — 5 de diciembre de 2026
- **Sección «Mostrador» en el inicio**, abajo de «Para resolver hoy», para quien cobra (recepción, administración, facturación). Lista los clientes con algo para cobrar, qué es y cuánto, con el botón «Cobrar» que abre el mostrador con todo cargado. Arriba tiene «Nueva venta». Los veterinarios y enfermería no la ven.
- **Cuadros del inicio en colores suaves (pastel) por defecto** para los usuarios nuevos. Quien ya eligió su estilo lo mantiene, y cada uno lo puede cambiar en Configuración → Apariencia.

## 0.24.0 — 5 de diciembre de 2026
- **Cuadro «Mostrador» en el inicio:** viene prendido para quien cobra (recepción, administración, facturación). Muestra cuántos clientes tienen algo para cobrar y cuánto suman, y al tocarlo lleva al mostrador. Los veterinarios y enfermería no lo ven.
- A quien ya tenía sus cuadros acomodados le aparece al lado de «Ventas de hoy». Se puede apagar o mover como los demás, desde la apariencia.

## 0.23.0 — 5 de diciembre de 2026
- **Arreglo:** al guardar una evolución o un estudio sin turno con «Agregar para cobrar» tildado, el cobro no llegaba al mostrador. Ahora sí, aunque ese día ya se haya cobrado otra consulta.
- **Precio a mano:** al lado de «Agregar para cobrar» hay un campo «Precio $» con el precio de la lista, que se puede cambiar por el que quieras. Se cobra ese número, sin descuentos. Elegir otro servicio trae su precio y tilda la opción sola.

## 0.22.0 — 5 de diciembre de 2026
- **Promociones con fecha:** botón «Promociones» en Productos y stock (y en Configuración → Veterinaria). Cada promoción tiene nombre, a qué se aplica (un producto, un servicio, una categoría o todos los servicios), un descuento en % o un precio final, y desde cuándo hasta cuándo. Se aplica sola al cobrar mientras está vigente.
  - En la lista de productos y servicios se ve la etiqueta «Promo −20%», y en el buscador del mostrador el precio de lista tachado y el de promoción.
  - Si el cliente tiene precio especial y además hay promoción, se cobra el precio más bajo: no se suman.
  - En Configuración cada promoción figura como «Activa», «Programada» o «Terminada».
- En el ticket, el precio de cada renglón ya no queda pegado al nombre cuando no tiene descuento.

## 0.21.0 — 5 de diciembre de 2026
- **Certificados con plantillas:** el botón «Certificado» de la ficha abre una ventana con plantillas por botones: Vacunación, Buena salud, Apto para viajar, Desparasitación y Libre.
  - Cada una deja el texto empezado («Se deja constancia de que el paciente Bruno, perro…, propiedad de… (DNI…)») y lo completa según la plantilla, por ejemplo con las vacunas de la libreta. En «Libre» queda solo el comienzo, para seguirlo.
  - El texto y el título se pueden escribir, cambiar o borrar a gusto. Si ya escribiste algo, cambiar de plantilla pide un segundo toque para no perderlo.
  - Se elige quién firma y sale en PDF con el membrete, el logo, los datos del paciente y la firma, igual que los informes. También se puede imprimir o copiar el texto.

## 0.20.0 — 5 de diciembre de 2026
- **Precios especiales y descuentos al cobrar:**
  - En el ticket del mostrador, tocando el precio de un renglón se le puede poner un descuento (%) o un precio final, con el motivo (cliente frecuente, personal, redondeo…). Se ve el precio de lista tachado.
  - «Descuento o recargo» abajo del ticket: para descontar o sumar un % o un monto a todo el ticket.
  - Todo queda guardado en la venta, con quién lo hizo y por qué, y se ve al abrir la venta.
- **Clientes con precio especial (opcional):** en Configuración → Veterinaria → «Precios especiales y recargos» se arman grupos (por ejemplo «Protectora −15%»), en todo o solo en algunas categorías. A cada cliente se le elige su grupo en «Editar datos» y el descuento se aplica solo al cobrarle.
- **Recargo por medio de pago (opcional):** en la misma sección, un % por medio de pago (por ejemplo tarjeta de crédito 10%). Se suma solo en el ticket al elegir ese medio.
- Si la vete no configura nada, el mostrador se ve igual que antes.

## 0.19.2 — 5 de diciembre de 2026
- Al tocar «Atender» en un turno (desde la sala de espera, la agenda o el cartel verde de la ficha), el cartel verde ya no desaparece: pasa a decir «Atendiendo · Turno de hoy · 16:00» (o «en sala, Nº 3») y aclara que lo que cargues queda en ese turno. Sigue mostrando si está pagado y el botón «Cobrar» si corresponde.

## 0.19.1 — 5 de diciembre de 2026
- **«Sala de espera» en la ficha, más claro:** al tocarlo siempre sale un cartel que dice si la mascota está o no en la sala.
  - Si ya está: muestra su número, a qué hora llegó, el motivo, quién la atiende y si está esperando o ya la llamaron, con los botones «Llamar» (o «Atender»), «Sacar de la sala» y «Cerrar».
  - Si tiene turno hoy y todavía no llegó: muestra el turno y el botón «Llegó: pasar a la sala», que la pasa a la sala unida a su turno.
  - Si no está y no tiene turno: «Pasar a la sala de espera», con motivo y quién la atiende, como antes.

## 0.19.0 — 5 de diciembre de 2026
- **Cobro por turno:** cada turno (y cada paciente que se agrega a la sala sin turno) muestra si está «Sin cobrar», con «Seña», «Para cobrar» o «Pagado». Se ve en la agenda (marca $), en la sala de espera y en la ficha.
- **Cobrar antes de la atención:** botón «Cobrar» en el turno (agenda, sala de espera y ficha). Lleva al mostrador con lo del turno listo y la seña descontada. Si en el mostrador se vende suelto el mismo servicio de un turno de hoy de ese cliente, el turno también queda pagado.
- **Seña (opcional):** se activa en Configuración → Cobros y turnos, con un monto sugerido. Al dar un turno aparece «Cobrar seña», que se puede usar o no. Si el paciente no viene o se cancela el turno, la seña queda a favor en su cuenta.
- **Tipo de turno:** se sigue escribiendo libre, pero ahora también se puede elegir de la lista de servicios y productos, y muestra qué se cobra.
- **Cartel verde en la ficha:** si la mascota tiene turno hoy o está en la sala, arriba de la historia clínica aparece el turno con «Atender turno». La plantilla que corresponde al tipo de turno sale primera, marcada con ★.
- **Al guardar una evolución sin haber tocado «Atender»:** la confirmación trae tildado «Corresponde al turno de hoy de las HH:MM», así el turno queda atendido igual.
- **Sin cobros dobles:** si el turno ya se pagó, al cerrar la evolución no se vuelve a anotar. Lo que se agrega aparte (por ejemplo una vacuna) queda en «Para cobrar» del mostrador. Una evolución suelta, sin turno, no genera cobro salvo que se tilde «Agregar para cobrar».
- **«Guardar y cobrar»:** quien tiene permiso de cobros y caja puede guardar e ir directo al mostrador. Cada veterinaria elige en Configuración si se ofrece o no.

## 0.18.2 — 5 de diciembre de 2026
- Panel de soporte: lo que se hace entrando a una veterinaria en «Control total» ahora sí actualiza su «Última actividad». Solo entrar y mirar no la cambia; cuenta desde que se toca o se escribe algo. En «Modo soporte» sigue sin contar nunca.

## 0.18.1 — 4 de diciembre de 2026
- Si una mascota no tiene el peso cargado, la ficha muestra «—» en vez de «0 g». En internación, la libreta y los PDF directamente no aparece el peso.

## 0.18.0 — 4 de diciembre de 2026
- **Sala de espera desde la ficha:** la ficha de la mascota tiene un botón «Sala de espera» que abre «Agregar a la sala» con la mascota ya elegida. Si ya está esperando, dice «En sala» y no la repite. No aparece si está internada.
- **Al cargar un paciente nuevo:** «Nuevo cliente y mascota» y «Agregar mascota» tienen la opción «Pasar a la sala de espera». Al guardar se abre directamente «Agregar a la sala», con motivo «Primera consulta».

## 0.17.2 — 4 de diciembre de 2026
- Textos más cortos: se sacaron las aclaraciones que explicaban qué tocar. Ahora dicen solo lo que pasa, por ejemplo «Nadie esperando.» en la sala de espera, «No hay prestaciones pendientes.» en el mostrador o «No hay coincidencias.» al buscar.
- Lo mismo en «Para resolver hoy», agenda, internación, recordatorios, ficha de la mascota y las ventanas de WhatsApp. La configuración y la ayuda siguen explicando cada cosa.

## 0.17.1 — 4 de diciembre de 2026
- Inicio de sesión y pantalla de veterinarias: la pestaña del navegador dice «VetHub» y ya no el nombre de la última veterinaria que se abrió en esa compu.
- Esas pantallas tampoco toman el modo claro u oscuro ni el color de la última veterinaria: siguen el modo de Windows hasta que se elige uno con el botón luna/sol, y queda guardado. Adentro de cada veterinaria, cada persona sigue con su propia apariencia.

## 0.17.0 — 4 de diciembre de 2026
- **Programa para Windows (experimental, solo soporte):** en el Panel de soporte, la sección «App de escritorio» ahora tiene dos opciones: instalarla desde el navegador, como antes, o bajar un instalador .exe para pasarle al cliente («Copiar link para mandar»).
  - El programa abre VetHub en su propia ventana, con ícono en el escritorio y en el menú Inicio, y se actualiza solo porque adentro está siempre la página publicada.
  - Se instala sin permisos de administrador, así que sirve en compus institucionales. Como todavía no está firmado, Windows puede mostrar «Windows protegió su PC»: «Más información» → «Ejecutar de todas formas».
  - WhatsApp, emails y links de afuera se abren en el navegador de siempre. Clic derecho para copiar y pegar, Ctrl + y Ctrl − para agrandar o achicar la letra.
- **Pantalla completa:** en la versión app (instalada desde el navegador o el programa) hay un botón arriba a la derecha para entrar y salir de pantalla completa. También con F11. Esc sigue cerrando las ventanitas sin salir de pantalla completa.

## 0.16.0 — 4 de diciembre de 2026
- **App de escritorio (experimental, solo soporte):** en el Panel de soporte (la tuerca) hay una sección nueva para instalar VetHub en la compu como un programa: ícono en el escritorio y en la barra de tareas, y ventana propia sin pestañas ni barra de direcciones. Se actualiza sola, como la página.
- Las veterinarias no ven ninguna opción para instalarla, y en el celular ya no les aparece el cartel automático del navegador ofreciendo instalarla.

## 0.15.5 — 4 de diciembre de 2026
- Agenda: el nombre de quien está de guardia (y el de quien sigue) ahora se puede tocar. Abre una ventanita con su teléfono, con botones para **Llamar** o escribirle por **WhatsApp**, su email y su especialidad o matrícula. El administrador además tiene «Editar sus datos». Si la guardia tiene un teléfono propio cargado, se muestra ese.

## 0.15.4 — 4 de diciembre de 2026
- Orden interno, sin cambios a la vista: lo que hace cada botón del sistema quedó separado por pantalla (agenda, ficha, internación, stock, caja…), en vez de estar todo junto en un solo bloque gigante. Se verificó que cada botón tenga exactamente el mismo código que antes y se tocaron uno por uno en la versión vieja y la nueva, con los mismos resultados.

## 0.15.3 — 3 de diciembre de 2026
- Orden interno, sin cambios a la vista: el programa quedó escrito en renglones cortos y prolijos, en vez de funciones enteras en un solo renglón. Hace exactamente lo mismo (se verificó comparando el programa y las pantallas antes y después), pero es más fácil de revisar y de mejorar sin romper nada.

## 0.15.2 — 3 de diciembre de 2026
- Orden interno, sin cambios a la vista:
  - La copia de los datos que queda en el navegador se guarda desde un solo lugar del programa, en vez de seis.
  - Se quitó un arreglo de datos viejos que estaba escrito dos veces.
  - La conexión con la nube usa una versión fija de la herramienta de Supabase, así una actualización de ellos no puede romper VetHub de un día para el otro.

## 0.15.1 — 3 de diciembre de 2026
- **Borrar o archivar productos y proveedores**, desde «Editar»:
  - Si nunca se usó (un producto sin compras ni aplicaciones, un proveedor sin compras), se **borra**.
  - Si tiene historial, se **archiva**: deja de aparecer en las listas, el mostrador, las compras y las vacunas, pero el historial lo sigue mostrando. Se restaura desde «Ver archivados», al pie de la lista.
  - Un proveedor al que todavía se le debe no se puede archivar hasta registrar el pago.

## 0.15.0 — 3 de diciembre de 2026
- **Productos por proveedor:** en Proveedores, el botón «Productos (n)» abre la lista para tildar lo que vende cada uno (con buscador). También se puede tildar desde el producto, en «Editar producto». Un producto puede tener varios proveedores; si no tiene ninguno, se le puede comprar a cualquiera, como hasta ahora.
- Nueva compra: al elegir el proveedor, la lista muestra primero sus productos, después los que no tienen proveedor fijo y al final los de otros proveedores.
- En Stock, debajo de cada producto se ve quién lo vende.

## 0.14.3 — 3 de diciembre de 2026
- Nueva compra: arranca con un producto y se suman más con «+ Agregar producto» (hasta 60 por compra); cada fila se puede quitar con la ×.
- Al elegir un producto se completa solo su último costo, y abajo se ve el total de la compra.

## 0.14.2 — 3 de diciembre de 2026
- Las ventanas ya no se cierran por un clic afuera ni al seleccionar texto y soltar el mouse fuera del recuadro. Se cierran con la ×, con «Cancelar» o con la tecla Esc.

## 0.14.1 — 3 de diciembre de 2026
- Barra de arriba: el menú (☰) y el botón de salir quedan pegados a los bordes de la pantalla, en vez de dejar un margen grande a los costados.

## 0.14.0 — 3 de diciembre de 2026
- **Indicaciones de internación por tipo:** cada X horas (con duración opcional: se corta sola), dosis única, si hace falta (con condición y mínimo entre dosis), infusión continua, fluidoterapia y control.
- **Presentación, vía y concentración:** con la concentración, el sistema calcula con el peso del paciente cuánto dar (ej.: «0,5 mg/kg SC → 3,15 mL» o «1 ½ comprimidos»).
- **Fluidoterapia:** solución, aditivos, velocidad en mL/kg/h, mL/h o mL/kg/día y gotero; calcula los mL/h y las gotas por minuto. Infusión continua en mcg/kg/min, mcg/kg/h o mg/kg/h, con los mL/h si se carga la preparación.
- **Gestionar indicaciones:** «Cambiar» (para cambiar la dosis, la frecuencia o rotar un medicamento: la anterior queda suspendida en el historial), «Suspender» con motivo, y «Borrar» solo para las cargadas por error que todavía no tienen dosis.
- «Si hace falta»: botón «Dar ahora»; avisa si no pasó el mínimo entre dosis.
- La epicrisis y el historial de la internación muestran el tratamiento completo, con las suspendidas. Las indicaciones que ya estaban cargadas siguen andando igual.

## 0.13.0 — 3 de diciembre de 2026
- **Matrícula nacional (MN) y provincial (MP)** en dos campos separados, los dos opcionales. Se escribe solo el número, con o sin puntos (152152 o 152.152), y el sistema le pone los puntos. En la firma de los informes sale «Dr. Nombre · MN 152.152 · MP 4.321», o solo la que tenga.
- La matrícula se carga en un solo lugar, el perfil; «Mi firma» la toma de ahí.
- Si alguien tenía la matrícula escrita a la antigua (ej.: «M.P. 12345»), la firma la sigue mostrando así hasta que se complete MN o MP, y el formulario la muestra para pasarla al campo correcto.
- Usuarios y permisos → «editar»: además del prefijo, el nombre y el email, el administrador ahora puede cambiar el teléfono, la especialidad o aclaración y las matrículas de cada persona.
- Los informes ya firmados quedan como estaban.

## 0.12.6 — 3 de diciembre de 2026
- Firma: el Dr./Dra./Lic. del perfil ahora sale siempre en la firma de los informes, aunque en «Mi firma» se haya guardado el nombre sin prefijo. En «Mi firma» el nombre va sin prefijo (se toma del perfil).
- Los informes que ya estaban firmados sin prefijo lo muestran con el prefijo que hoy tiene esa persona.

## 0.12.5 — 3 de diciembre de 2026
- Pantalla de veterinarias (soporte): entrar a una vete como soporte ya no cuenta como «Última actividad», ni en las tarjetas ni en el panel. Solo cuenta lo que hace la gente de esa veterinaria.
- Abajo a la derecha de esa pantalla se ve, chiquito, la versión de VetHub.

## 0.12.4 — 3 de diciembre de 2026
- «Gestionar agendas» con un tinte suave del color de la veterinaria, para distinguirlo de los botones de cada agenda.

## 0.12.3 — 3 de diciembre de 2026
- Agenda: «Gestionar guardias» es un botón aparte, al lado de «Gestionar agendas», y abre su propia ventana. Aparece solo si la veterinaria hace guardias (se activa al pie de «Gestionar agendas»).
- Todo lo de guardias (botón, columna y bloques) tiene un color azul propio para no confundirse con las agendas.

## 0.12.2 — 3 de diciembre de 2026
- Agenda: si alguien no viene un día que normalmente atiende (vacaciones, congreso), su columna queda en gris con el motivo. Las que no atienden ese día de la semana siguen sin aparecer, y las que atienden aparecen aunque no tengan turnos.

## 0.12.1 — 3 de diciembre de 2026
- Agenda: columna «Guardia» con quién está de guardia en cada horario (si la vete tiene guardias ese día); la grilla se estira hasta la noche.
- «Recordar (n)» vuelve a ser un botón, naranja, a la izquierda de Día/Semana: las flechas no se mueven. Verde cuando ya están todos recordados.

## 0.12.0 — 3 de diciembre de 2026
- **Días y horarios de cada agenda** (Gestionar agendas → botón del calendario): días que atiende, horario general o distinto por día, y ausencias (vacaciones, congresos). Las agendas que no atienden ese día no aparecen; fuera de horario se ve rayado; al dar un turno fuera de horario avisa pero deja.
- La agenda se adapta al ancho (columnas desde 120 px) y la columna de horas queda fija al moverse de costado.
- **Guardias** (opcionales, se activan en Gestionar agendas → Guardias): semana tipo y cambios puntuales, activas o pasivas, con teléfono. Arriba de la agenda se ve quién está de guardia.
- Línea de la hora actual en la agenda (se puede ocultar en Apariencia).
- «Recordar turnos» pasó a la línea de la fecha: las flechas ya no se mueven.
- Al guardar un estudio se puede tildar «Mandárselo al dueño» y se abre el envío.
- Apariencia: los cuadros del inicio se ordenan arrastrando.

## 0.11.0 — 3 de diciembre de 2026
- Pantalla de veterinarias: íconos arriba a la derecha (claro/oscuro, panel y salir) en vez de botones con texto.
- **Panel de soporte** (tuerca): emails del mes, espacio de la base y de los archivos contra el plan gratis, torta de quién usa más, veterinarias dormidas, datos y contacto de cada administrador, aviso para todas y copias de seguridad por veterinaria o de todas.
- Las veterinarias sin uso hace más de 7 días se marcan en la pantalla de veterinarias.
- Aviso de soporte: les aparece arriba a todos los usuarios al entrar, hasta que lo cierran.

## 0.10.0 — 3 de diciembre de 2026
- **Gestionar agendas** (botón chico en la Agenda y en Datos de la veterinaria): crear agendas de personas, servicios o lugares (Nutrición, Consultorio 2, Quirófano), renombrarlas, asignarles una persona a cargo, ocultarlas o borrarlas si nunca tuvieron turnos.
- Al agregar un usuario de cualquier rol (veterinario, peluquero, nutricionista…) se elige con un tilde si tiene agenda de turnos; viene tildado salvo para Administración.

## 0.9.2 — 3 de diciembre de 2026
- Panel de veterinarias (soporte y quien trabaja en varias): botón para pasar de modo claro a oscuro.

## 0.9.1 — 3 de diciembre de 2026
- Prefijo (Dr., Dra., Lic.) aparte del nombre: lo pone el administrador en Usuarios y permisos («editar» al lado de cada persona) y sale en historia clínica, agenda e informes. Se quitó «Nombre de pila».
- Informes: «Firmado electrónicamente…» y el código de verificación pasan chiquitos al pie de la página; la firma queda limpia.
- Si se cambia el nombre de la veterinaria, también cambia en los PDF y en los mensajes.
- WhatsApp: el link del PDF va justo debajo de la frase que lo nombra.
- Recordatorios automáticos de vacunas y desparasitaciones: por defecto el día anterior.
- Soporte: «Nueva veterinaria» es una tarjeta con «+» que abre una ventana.

## 0.9.0 — 3 de diciembre de 2026
- **Sin conexión:** lo que se carga mientras no hay internet queda guardado en el equipo y se sube solo al volver, aunque se cierre la pestaña. Aviso abajo cuando se corta, y al volver se traen los cambios que hicieron los demás.
- Si al abrir no hay conexión con el servidor, aparece «Sin conexión» y reintenta solo (antes podía mostrar datos de ejemplo o decir que el usuario no tenía veterinaria).
- **Recordatorios automáticos por email:** turnos el día anterior y vacunas unos días antes (y un segundo aviso a la semana de vencidas). Se activan en Configuración → Comunicaciones, con vista previa de lo que saldría. Salen todos los días a las 10.
- **Me olvidé la contraseña:** link por email que vence en una hora, al email del perfil.
- El email del perfil ahora aclara que sirve para recuperar la contraseña.

## 0.8.0 — 3 de diciembre de 2026
Primera versión numerada. Piloto real en Veterinaria Paunero.

- Marca VetHub: logo que toma el color de cada usuario, ícono para el celular y la pestaña.
- Mail del sistema (vethub.arg@gmail.com), único para todas las veterinarias; cada vete pone su nombre y su mail para respuestas.
- Guía de bienvenida según el rol, sección Ayuda y «Primeros pasos» para administradores.
- Soporte crea la veterinaria con su administrador y una contraseña generada.
- Usuarios: borrar, ruedita al dar o quitar acceso, la cuenta de soporte no se muestra ni se administra.
- Seguridad: nadie puede apropiarse de cuentas de otra veterinaria; contraseñas iniciales al azar.
- Sumar sucursales, solo soporte.
- Firma solo en el PDF; informes y epicrisis firmados por defecto.
- Notificaciones: limpiar e historial.
- Se quitaron restos del prototipo en la versión real (salir, reiniciar datos, «Entrás como», SMS y app para dueños).

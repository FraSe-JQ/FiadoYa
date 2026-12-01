# Manual de usuario

1. El usuario se registra con nombre, correo y contraseña de 10–72 caracteres. El registro público crea un cliente; no concede permisos administrativos.
2. Con sesión iniciada, el usuario elige **Registrar negocio** en el menú izquierdo. El comercio queda activo y el usuario puede administrarlo de inmediato mientras plataforma revisa el alta. Si plataforma lo observa o rechaza, el comercio queda suspendido y el solicitante puede consultar el motivo en **Establecimientos**. Una observación permite corregir y reenviar. La plataforma también puede registrar comercios directamente y asignarles administradores desde Configuración. [Alta y revisión de establecimientos](alta-establecimientos.md)
3. El administrador selecciona el comercio, registra productos y mantiene precio contado, lista crédito, moneda y modalidad. La baja lógica se realiza desmarcando Activo.
4. En Clientes se registran identificación y condiciones de crédito. Cada signo ? explica finalidad, formato, ejemplo y restricciones del campo. DNI/RUC se validan por formato, sin consultar registros oficiales.
5. Al registrar o editar un cliente, ingresa su correo y pulsa **Buscar cuenta por correo**. Selecciona la cuenta encontrada y marca **Consentimiento registrado** si el cliente lo otorgó. El correo de la ficha debe coincidir con el de la cuenta de FiadoYa. La búsqueda es por correo exacto y está reservada a quienes pueden administrar el establecimiento. La ficha también se puede guardar sin vínculo. El mismo usuario puede consultar cuentas en varios comercios.
6. En Nueva venta se selecciona el cliente, se agregan productos, se indican cantidades y se simula. La pantalla muestra crédito disponible, tasa, gracia y cronograma. La confirmación registra la compra de forma atómica.
7. Cuentas y pagos presenta capital, intereses, deuda vencida, obligaciones, compras, pagos y cierres. El CSV descarga el detalle del cronograma.
8. La liquidación muestra todas las obligaciones exigibles en la fecha operativa. El administrador verifica la recepción exacta, selecciona el medio de pago y confirma. El sistema no realiza un cobro bancario ni permite liquidaciones parciales.
9. Reportes muestra cartera, proyección de cobros, rendimiento contractual y auditoría. Las monedas se consultan separadamente. En **Cierres de cuenta** puedes generar los cierres pendientes y abrir un listado guardado por cliente y fecha de corte. La pantalla indica el próximo corte cuando la fecha operativa aún es anterior.
10. Ayuda y soporte permite consultar instrucciones y registrar solicitudes. No existe envío automático a correo o WhatsApp. La plataforma puede editar los artículos.
11. Salir revoca las sesiones activas del usuario. La sesión también expira después de una hora.

En el detalle de la compra, **+** y **−** cambian la cantidad en una unidad. También puedes escribir cantidades de 0.001 a 100000, con hasta tres decimales. Por ejemplo, al sumar una unidad a 1.250, el campo queda en 2.250.

Desde **Configuración → Mi cuenta**, los clientes pueden consultar su nombre, correo, identificador y rol, incluso si todavía carecen de un establecimiento vinculado. Esta vista es de solo lectura.

Al crear un cliente o editar sus condiciones, elige el porcentaje, el tipo y la periodicidad de cada tasa compensatoria y moratoria. En periodicidad y, para tasas nominales, en capitalización puedes elegir 15, 30, 60, 90, 180 o 360 días, o ingresar un entero de 1 a 360 con **Otros**. La capitalización nominal debe ser menor o igual a la periodicidad. Una tasa efectiva solo necesita su porcentaje y periodicidad.

En demostración, la plataforma ajusta la fecha desde Configuración; el banner identifica el entorno y la fecha simulada. El reloj no modifica las fechas reales del equipo y se reinicia al reiniciar la API.

El menú plegable de móvil se cierra al tocar fuera, elegir una sección o pulsar Escape. Las ayudas de interrogación se cierran al tocar fuera, pulsar Escape, pasar con Tab a otro control o abrir otra ayuda. Tocar el texto de una ayuda lo mantiene abierto; Escape devuelve el foco al botón que la abrió.

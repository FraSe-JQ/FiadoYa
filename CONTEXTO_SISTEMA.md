# FiadoYa — contexto del sistema

## Alcance y procedencia

Este paquete reúne evidencia del código y de pruebas locales anteriores. Las capturas son PNG originales tomadas de la aplicación FiadoYa ejecutada en el entorno de demostración/pruebas; se copiaron sin anotaciones, flechas, marcos ni ampliación. Las pantallas muestran el indicador del propio sistema «Entorno de demostración · Datos ficticios».

La instancia local no estaba disponible al preparar este material (127.0.0.1:4200 no respondió el 30/11/2026). Por eso no se volvieron a abrir ni a modificar los servicios o sus bases persistentes. Las capturas del flujo principal proceden de la ejecución Playwright que el informe fecha el 24/11/2026; el caso de regresión de simulación tiene evidencia adicional del 28/11/2026. Las resoluciones conservan el original: capturas de escritorio de 1440 px de ancho, varias páginas completas más altas que 1080 px y dos capturas móviles de 390 px. No se escalaron artificialmente a 1920 × 1080.

No se incluyeron imágenes del portal ni del rol mixto que el repositorio conserva en estado de carga o sin movimientos. Las capturas que faltan se enumeran como pendientes; no se fabricaron estados de interfaz. Esta recopilación solo añadió archivos a material_exposicion y el contexto; no cambió código fuente ni datos de producción. No contiene .env, credenciales, JWT, tokens de sesión ni archivos .local.

## Roles y navegación

- **Administrador de plataforma (PLATFORM_ADMIN):** administra establecimientos y asignación de administradores; gestiona configuración general y límites de tasa cuando hay una fuente y vigencia cargadas.
- **Administrador de establecimiento (STORE_ADMIN):** opera comercios autorizados: Resumen, Establecimientos, Clientes, Catálogo, Nueva venta, Cuentas y pagos, Reportes, Ayuda y soporte y Configuración.
- **Cliente (CUSTOMER):** tras iniciar sesión llega a Cuentas y pagos y puede abrir Ayuda y soporte. Solo consulta cuentas que le pertenecen. Si un usuario administra una tienda y también es cliente en otra, al seleccionar esta última la interfaz cambia a modo de consulta.

Flujo base: acceso público → login o registro → selección/establecimiento autorizado → sección mediante el menú lateral. El registro público crea un perfil de cliente; no da permisos de plataforma ni de comercio. La creación de comercios y la asignación de administradores son funciones de administración. La API aplica autorización por tienda y titularidad; la interfaz no es la única barrera de acceso.

## Funcionalidades, reglas y evidencia

### 01. Autenticación y registro

**Implementado:** inicio/cierre de sesión, registro público de clientes, contraseña BCrypt, sesión persistida, cookie HttpOnly, protección CSRF, expiración de sesión y roles. El formulario exige correo con formato válido y una contraseña de 10–72 caracteres al registrarse.

**Ruta:** portada → Regístrate → Registrar usuario; posteriormente correo/contraseña → Iniciar sesión. Un cliente nuevo espera asignación a una tienda.

**Capturas:** 01_autenticacion/login.png y 01_autenticacion/registro.png.

### 02. Administración de establecimientos

**Implementado:** lista y mantenimiento de comercios, asignación de administrador por plataforma y aislamiento de los datos por tienda. La configuración incluye cuenta, reloj de demostración y límites de tasas configurables.

**Ruta:** menú Establecimientos para consultar/editar; Configuración para asignar administrador y, con rol de plataforma, revisar ajustes generales. El reloj simulado es global al proceso y propio del perfil demo; no se usa como reloj de producción.

**Captura disponible:** 02_administracion/establecimientos_lista.png muestra una tienda de prueba autorizada. **Pendiente:** imagen del alta/edición y de la asignación desde el perfil de plataforma; la evidencia anterior de rol mixto está vacía.

### 03. Dashboard

**Implementado:** indicadores por moneda de capital pendiente, total por cobrar, cartera vencida y total recaudado; próximos vencimientos y desglose de cartera. Los totales de monedas distintas no se mezclan.

**Ruta:** inicio del administrador → Resumen; selector de moneda y enlaces a venta, clientes y cuentas.

**Capturas:** 03_dashboard/dashboard_escritorio.png y dashboard_movil.png. La vista muestra la cartera derivada del caso de prueba tras el pago.

### 04. Clientes y condiciones crediticias

**Implementado:** alta/edición, estado del cliente, vinculación opcional con usuario, consentimiento registrado, cuenta por moneda y condiciones: límite, plazo máximo, corte, vencimiento, tasa compensatoria y moratoria. Los cambios de condiciones se versionan; cada compra conserva la tasa pactada en terms_json.

**Ruta:** menú Clientes → Registrar cliente / Editar condiciones; revisar el símbolo ? para la ayuda contextual.

**Capturas:** 04_clientes/clientes_condiciones.png y registro_cliente_condiciones_ayuda.png. Los documentos de los PNG pertenecen al fixture de prueba rotulado como ficticio; no son datos de producción. La aplicación valida el formato, pero no consulta RENIEC ni SUNAT.

### 05. Catálogo de productos

**Implementado:** alta/edición de productos y servicios, código por establecimiento, moneda, precio contado/base, precio de lista a crédito, modalidad permitida y estado.

**Regla:** el precio contado define el principal financiado. El precio de lista a crédito se conserva en catálogo e historial y no se suma automáticamente al principal con intereses.

**Ruta:** menú Catálogo → Registrar producto / Editar.

**Captura:** 05_productos/catalogo_productos.png. Incluye arroz y gas con los mismos precios del escenario financiero.

### 06. Punto de venta y compras

**Implementado:** selección del cliente y productos, cantidades, modalidad, simulación, revisión del cronograma y confirmación. El servidor vuelve a validar la tienda, productos, moneda, modalidad, plazo y línea; registra compra e ítems, obligaciones, saldo utilizado y auditoría en una transacción, con clave idempotente.

**Ruta:** menú Nueva venta → seleccionar cuenta/productos → Simular financiamiento → revisar → Confirmar y registrar compra.

**Modalidades:**
- **Cuotas:** periodo de gracia total, capitalización de su interés y amortización francesa.
- **Fin de mes (MONTH_END):** una obligación de pago único al vencimiento del ciclo; no capitaliza la gracia en la línea de crédito. La prueba de integración y SQL disponible comprueba esta modalidad. **Pendiente:** captura de formulario y resultado de pago único.
- La modalidad del producto puede limitarse a ambas, fin de mes o cuotas.

**Capturas:** 06_compras/punto_venta_simulacion_cuotas.png muestra la selección multiproducto y el caso académico; regresion_simulacion_dos_cuotas_28-11.png corresponde a otra ejecución de regresión (P=S/12, dos cuotas) y prueba que una simulación funciona incluso sin crypto.randomUUID. La última no confirmó compra ni pago; los recuentos y saldos antes/después permanecieron iguales.

### 07. Tasas, gracia y cronograma

**Conversión de tasas implementada en el dominio financiero y probada:** para tasa efectiva de D días, i(d)=(1+i(D))^(d/D)-1; para nominal j con capitalización c, i(d)=(1+j/(D/c))^(d/c)-1. Se calculan tasas efectivas comparables (incluidas TEA, TEM y TED). No existe una pantalla independiente llamada “Conversión de tasas”; las tasas se ingresan en las condiciones y la tasa mensual equivalente se muestra en la simulación.

**Convención de calendario:** comercial 30E/360; fin de mes, incluido febrero, se normaliza al día 30. Corte y pago respetan el día pactado y se limitan al último día real del mes.

**Gracia total para cuotas:** Igracia = redondear(P × i(d), 2); principal capitalizado Pg=P+Igracia. La primera cuota vence un mes después del periodo cero.

**Método francés:** con TEM i y n cuotas, C=Pg × i(1+i)^n / ((1+i)^n−1); a tasa cero, C=Pg/n. Interés de periodo=saldo inicial×i; amortización=cuota−interés. La última cuota se ajusta para cerrar el saldo en cero. El motor usa BigDecimal, precisión intermedia 34 y HALF_UP a centavos.

**Capturas:** 07_cronogramas/cronograma_frances_gracia_total.png. El escenario académico documentado muestra principal S/164,00, 19 días de gracia, capital capitalizado S/166,07, TEM 2%, periodo cero 25/10/2026 y cuotas S/57,59, S/57,59 y S/57,58. **Pendiente:** captura específica del pago único MONTH_END y de un panel aislado de conversión de tasas, pues esta última pantalla no existe.

### 08. Liquidaciones, mora y pagos

**Implementado:** la cotización incluye todas las obligaciones no pagadas vencidas a la fecha operativa. Mora = redondear(M × ((1+TEAm)^(d/360)−1), 2), con M igual al importe contractual de la obligación y d comercial 30/360. No se genera mora para cuotas futuras. La tasa se toma de la copia histórica de la compra, no de las condiciones actuales del cliente.

**Pago ordinario:** requiere recibir el importe exacto de toda la liquidación exigible; no admite pago parcial, exceso ni prepago de capital. Recalcula la deuda antes de confirmar. Imputa mora, interés y capital, registra la asignación y libera línea solo por capital amortizado. Se aceptan los medios declarados efectivo, transferencia y tarjeta; la aplicación registra una recepción confirmada y no procesa cobros bancarios.

**Ruta:** Cuentas y pagos → elegir cliente → revisar Liquidación de obligaciones exigibles → Registrar pago completo → confirmar recepción.

**Capturas:** 08_liquidaciones_pagos/liquidacion_interes_moratorio.png muestra fecha de prueba 06/12/2026 y liquidación S/58,12, incluida mora S/0,53. pago_registrado_saldo.png muestra pago #5 por S/58,12 y capital pendiente S/111,80. historial_y_cierre.png contiene la instantánea de cierre.

### 09. Estado de cuenta e historial

**Implementado:** crédito utilizado/disponible, interés pendiente, mora, cronogramas, compras, pagos, cierres de ciclo conservados como instantáneas y exportación CSV.

**Ruta:** menú Cuentas y pagos → elegir cliente; Reportes complementa la consulta de rendimiento contractual y exportación.

**Capturas:** 09_estado_cuenta/estado_cuenta_movimientos.png y estado_cuenta_historico.png. La segunda enseña el corte del 15/11/2026 y los estados guardados al cierre.

### 10. Portal del cliente

**Implementado:** el rol cliente consulta solamente sus propias cuentas y movimientos y puede abrir Ayuda y soporte. El cliente no puede operar ventas ni administración. Los E2E también cubren cambio entre comercios cuando el cliente tiene más de una cuenta.

**Ruta:** login como cliente → Cuentas y pagos → escoger comercio/cuenta.

**Captura pendiente:** las imágenes antiguas 13-portal-cliente.png y 17-roles-mixtos.png se excluyeron porque muestran “Actualizando cuenta…” o cuentas sin movimientos. Debe recapturarse este flujo con una cuenta demo con compra y pago ya cargados, cuando la instancia vuelva a ejecutarse.

### 11. Validaciones y restricciones

**Implementado en frontend/servidor/base de datos y cubierto por pruebas disponibles:** campos obligatorios y formatos; cantidades y límites; tienda, moneda y modalidad compatibles; plazo permitido; cuenta/cliente/tienda activos; crédito disponible considerando gracia capitalizada; límites de tasa cargados y vigentes; autorización por tienda/titular; importe exacto de pago; claves idempotentes; claves foráneas, unicidad y restricciones CHECK. El registro público no puede escalar a administrador. La compra concurrente no debe superar la línea.

**Captura pendiente:** no hay PNG válido de una denegación visible por crédito insuficiente u otra restricción. La prueba de integración y el archivo resultados_pruebas.md demuestran reglas verificadas; no se inventó una pantalla de rechazo.

### 12. Ayuda por campo y asistencia

**Implementado:** texto de ayuda por campo con ejemplos y restricciones, cierre de ayuda con interacción exterior/Escape, cierre del menú móvil, artículos de primeros pasos/crédito/soporte y solicitud de asistencia persistida para revisión del equipo. El formulario no envía mensajes a canales externos.

**Ruta:** botón ? del campo o del selector; menú Ayuda y soporte → manual/FAQ o formulario Asunto/Descripción.

**Capturas:** 12_ayuda_soporte/ayuda_por_campo.png, asistencia_tecnica.png, ayuda_cierre_escritorio.png, ayuda_cierre_movil.png y menu_movil.png.

### 13. Reportes, rendimiento y cierres

**Implementado:** rendimiento anual efectivo contractual mediante búsqueda numérica de TIR en flujos pactados; cierres idempotentes por cuenta y corte, con instantánea histórica; consulta de auditoría y exportación CSV. Un cierre refleja el estado guardado al generarse y no reconstruye estados pasados retroactivamente.

**Evidencia:** la cobertura E2E de Reportes/cierres está resumida en 13_arquitectura_bd/resultados_pruebas.md. No se amplía la aplicación para producir una nueva captura de módulo en esta recopilación.

## Escenario financiero de exposición

Caso documentado en docs/modelo-financiero.md y docs/guia-demostracion.md:

1. Compra a cuotas el 06/10/2026 10:38. Arroz: 2×S/52; gas: 1×S/60. Principal contado: S/164,00.
2. Condición compensatoria nominal anual 24%, periodo 360 días, capitalización cada 30 días; tasa moratoria de prueba efectiva anual 35%. Corte: día 15, pago: día 25, tres cuotas.
3. Periodo cero 25/10/2026; 19 días comerciales de gracia. Tasa mensual efectiva 2%; gracia S/2,07; principal capitalizado S/166,07.
4. Cronograma: S/57,59 (25/11/2026), S/57,59 (25/12/2026), S/57,58 (25/01/2027); total S/172,76.
5. Al 06/12/2026, primera cuota exigible con 11 días comerciales de atraso: mora S/0,53, interés S/3,32, capital S/54,27; liquidación S/58,12. Tras pagar, queda capital pendiente S/111,80.

La tasa moratoria al 35% es una entrada académica de demostración, no una recomendación ni una verificación normativa. El caso no demuestra cumplimiento legal. Los límites normativos requieren fuente oficial y vigencia verificadas.

## Arquitectura, base de datos y tecnologías

- **Lógica:** frontend Angular; API REST Spring Boot como monolito modular de tres capas; dominio financiero Java desacoplado de Spring y MySQL; persistencia JPA/Hibernate, repositorios, transacciones y Flyway.
- **Despliegue local definido:** contenedores Nginx/Angular, Spring Boot y MySQL 8.4.7. Solo el frontend publica 127.0.0.1:4200; API/MySQL no publican puertos al host; API y DB se conectan por redes Docker separadas, MySQL mantiene volumen persistente. El diagrama identifica el entorno efectivamente ejecutado localmente; no se ha desplegado VM Ubuntu.
- **Modelo:** 18 tablas de aplicación más flyway_schema_history: users, auth_sessions, stores, store_memberships, customers, credit_accounts, credit_terms, products, purchases, purchase_items, payment_obligations, payments, payment_allocations, billing_cycles, interest_rate_limits, audit_logs, support_tickets y help_articles. La estructura TSV y migraciones acompañan el ER y son la fuente de contraste.
- **Versiones fijadas/documentadas:** Angular 21.2.26; Angular CLI/build 21.2.31; TypeScript 5.9.3; Tailwind CSS 4.1.17; Node de build Docker 24.13.1; Java 21; Spring Boot 3.5.7; big-math 2.3.2; Springdoc 2.8.14; MySQL 8.4.7; Maven 3.9.11; Testcontainers 1.21.3; Playwright 1.56.1; Nginx 1.28.0. El README del repositorio conserva la lista de dependencias y versiones.

Los diagramas PNG/SVG y sus fuentes Mermaid, migraciones Flyway, arquitectura, evidencia de esquema/relaciones y consultas están en 13_arquitectura_bd.

## Resultados de pruebas ya disponibles

No se ejecutó una suite nueva para esta recopilación. Se conservaron los resultados del proyecto:

- JUnit: 37 pruebas backend, 0 fallos, 0 errores, 0 omitidas; Java 21.0.9 y MySQL 8.4.7 con Testcontainers.
- Playwright: 4 E2E satisfactorias, 0 inesperadas, 0 omitidas.
- Caso académico: capital S/166,07; cuotas S/57,59/S/57,59/S/57,58; pago moratorio S/58,12.
- SQL de persistencia: cero inconsistencias de saldo de capital, cero compras entre tiendas y cero obligaciones cruzadas entre tiendas.
- Prueba de regresión del 28/11/2026: ambas simulaciones HTTP 200, incluida ejecución sin crypto.randomUUID; compras=1 antes/después, pagos=0 antes/después, capital usado S/36 antes/después y errores JavaScript=0.

## Funcionalidades pendientes o fuera del alcance

- Recapturar en la instancia demo en ejecución: formulario y resultado MONTH_END, pantalla de portal del cliente con movimientos, denegación por crédito excedido, administración de plataforma/alta-asignación de comercio y rol mixto con cuenta cargada.
- Conversión de tasa: algoritmo implementado, no cuenta con pantalla independiente.
- Prepago de capital, pagos parciales y exceso: no implementados.
- Integraciones RENIEC/SUNAT, cobro bancario, inventario/stock, impuestos, facturación y canales externos de soporte: no implementados.
- Despliegue público/VM Ubuntu y TLS productivo: no ejecutados; restauración de backup, pruebas de carga y penetración: pendientes.
- Validación legal integral y de límites de tasas: pendiente de fuente oficial/vigencia.

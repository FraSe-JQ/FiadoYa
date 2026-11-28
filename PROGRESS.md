# FiadoYa — progreso

## Fases completadas

- **1. Referencias:** lectura de los seis documentos originales, prioridad y decisiones documentadas. Las referencias privadas y sus extracciones se excluyen de Git.
- **2. Estructura y persistencia:** monorepo en la raíz actual, MySQL 8.4.7, dos migraciones Flyway, JPA y restricciones relacionales.
- **3. Seguridad:** registro público de clientes, bootstrap de plataforma, BCrypt, JWT, sesiones persistidas, CSRF y autorización por membresía/titularidad.
- **4. Motor financiero:** nueve clases identificables, JavaDoc en español, BigDecimal, potenciación decimal, base 30/360 y pruebas por algoritmo.
- **5. Operaciones:** comercios, administradores, clientes, condiciones versionadas, catálogo, compras multiproducto, cronogramas, liquidación y pagos.
- **6. Frontend:** Angular responsive, ayuda por campo, carga, errores, vacíos y confirmaciones.
- **7. Integración:** reportes por moneda, rendimiento contractual, CSV, cierres programados/manuales, históricos y soporte editable.
- **8. Pruebas:** 37 pruebas backend en Java 21 y 4 E2E satisfactorias. Se corrigieron concurrencia, actualización asíncrona, DNS del proxy, resumen tras pago, cierres de cuotas previas y permisos de administradores que son clientes en otro comercio.
- **9. Documentación:** informe 6.1–6.3, pseudocódigo, guía de sustentación, trazabilidad, manual, despliegue, diagramas y registro IA.
- **10. Demostración:** Compose local, datos ficticios, reloj demo, 17 capturas reales y consultas SQL. Revisión visual independiente aplicada y DESIGN.md generado.

Los resultados definitivos se extraen de reportes ejecutados en `docs/resultados-pruebas.md` y `docs/evidencias/resumen-verificacion.json`.

## Decisiones

- Se mantiene `reference/`, nombre real recibido; también se ignora `references/`.
- Periodo cero: 25/10/2026. Fecha correcta de mora académica: 06/12/2026.
- El contado define el principal y la lista crédito se conserva por separado.
- La línea considera capital y gracia capitalizada; los intereses futuros y la mora no consumen línea.
- El bloqueo refresca la cuenta bajo READ_COMMITTED; compras y pagos tienen idempotencia y unicidad.
- El cálculo puro está separado de registro y persistencia.
- Git se inicializó en esta raíz. No se publicó en GitHub: no se proporcionó un remoto.

## Entrega documental del capítulo 6

- Generados docs/informe/Capitulo_6_FiadoYa.docx y su versión Markdown, observaciones para actualizar el Hito 1, estado de evidencias y guía de sustentación de algoritmos.
- Alcance completo 6.1–6.3: 21 subapartados, 46 páginas, 13 diagramas originales SVG/PNG, una captura real de Swagger, 16 tablas lógicas, 15 ecuaciones editables y 19 listados.
- Caso SQL real documentado: compra 8, cuenta 9, pago 5; consultas de lectura y resultados conservados en docs/evidencias/informe-cap6-*.
- DOCX abierto y repaginado mediante Microsoft Word, renderizado y revisado visualmente en sus 46 páginas. Verificados márgenes, estructura, imágenes y rutas; 63 fuentes funcionales comparadas sin cambios. No se repitieron suites funcionales en esta tarea documental.
- Registro de apoyo IA actualizado y comprobaciones reproducibles en scripts/informe/. Control final en docs/evidencias/informe-cap6-control-calidad.json.

## Limitaciones y actividades externas pendientes

- VM Ubuntu documentada, sin despliegue externo ni servicios contratados.
- Prepago legal no implementado; no se afirma cumplimiento legal integral. Los límites normativos requieren fuente y vigencia verificadas.
- Npm conserva 16 avisos moderados en herramientas de desarrollo; producción registra cero. No se ejecutaron auditoría exhaustiva de seguridad ni pruebas de carga.
- Reloj demo global y no persistente entre reinicios. Los cierres tardíos reflejan el estado al generarse; no reconstruyen retroactivamente todos los estados pasados.
- Se preservan las primeras instantáneas de demostración; nuevas versiones no reescriben cierres existentes.
- El soporte almacena solicitudes; no existen canales externos reales suministrados.
- El grupo debe completar el puente humano y porcentaje de apoyo IA respecto del trabajo académico total, revisar normativa y preparar materiales de exposición. No se inventaron actividades, horas, costos ni reuniones.

## Corrección de simulación — 28/11/2026

- Se identificó una llamada a crypto.randomUUID posterior a recibir el cronograma; si la función no está disponible, la interfaz mostraba error conservando el cálculo recibido.
- Se incorporó createOperationKey compartido con pagos, utilizando getRandomValues cuando randomUUID no está disponible; se conserva la clave en reintentos de la misma operación.
- Una nueva simulación limpia el resultado previo y solo publica el resultado si no cambiaron los datos durante la petición. La confirmación exige simulación y clave válidas.
- Verificación: build de producción correcto y cuatro pruebas Playwright de regresión correctas (escritorio/móvil sin randomUUID, reintento con igual clave, fallo sin cronograma anterior y descarte de respuesta tras editar cantidad). API interceptada con datos controlados; no se registraron compras reales.
- Docker Desktop no estaba ejecutándose: el cambio está aplicado al código y compilado, pero no se reconstruyó el contenedor desplegado.

### Verificación posterior con Docker activo — 28/11/2026

Se ejecutó docker compose up -d --build frontend; los tres servicios quedaron healthy. scripts/verify-live-simulation.cjs comprobó la interfaz desplegada y la API real con María Quispe Rojas, un aceite de S/ 12 y dos cuotas, en modo normal y con crypto.randomUUID deshabilitado. Ambas simulaciones respondieron HTTP 200, sin alertas ni errores JavaScript. Se verificó también la carga de cuentas. No se confirmaron compras ni pagos: el capital utilizado siguió en S/ 36, con una compra y cero pagos. El total actual fue S/ 12.58 (27 días de gracia con fecha operativa 28/11/2026), distinto de S/ 12.51 de la captura original fechada 06/12/2026. El reloj demo volvió a la fecha real al reiniciar el backend. Evidencias: docs/evidencias/simulacion-corregida-verificacion.json y simulacion-corregida-*.png. La limitación anterior de Docker apagado quedó resuelta.

## Cierre de menú móvil y ayudas — 28/11/2026

- Menú plegable: cierre al tocar fuera, pulsar Escape, seleccionar una sección o volver a pulsar su botón. Se conserva la interacción dentro del menú y Escape devuelve el foco al botón. aria-expanded y aria-controls reflejan su estado; el menú oculto no recibe foco en móvil.
- Ayudas de ?: directiva DismissHelpDirective compartida por campos y selector de comercio. Cierre exterior, Escape, salida de foco con Tab y apertura de otra ayuda; tocar dentro conserva el texto abierto. Se ajusta la posición horizontal para evitar desbordamientos de pantalla.
- Frontend reconstruido y desplegado sin reiniciar backend ni MySQL. Tres pruebas Playwright correctas contra la aplicación local: ayudas en 1440/390 px y menú táctil en 390 px. Revisión visual de escritorio y móvil y git diff --check correctos. No se ejecutaron compras ni pagos.
- Evidencias reales: docs/evidencias/ayudas-cierre-escritorio.png, ayudas-cierre-movil.png y menu-plegable-movil.png. Pruebas reproducibles: frontend/e2e/ui-dismiss.spec.ts y playwright.dismiss.config.ts.

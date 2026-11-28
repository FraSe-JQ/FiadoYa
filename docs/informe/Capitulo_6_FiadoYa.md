# CAPÍTULO 6: Sistema de información

El análisis del primer hito se materializó en FiadoYa, una aplicación web para administrar cuentas corrientes originadas por créditos comerciales de pequeños establecimientos. La implementación integra registro de usuarios, administración de comercios, clientes y productos, simulación y confirmación de compras, generación de obligaciones, consulta de cuentas y liquidación de pagos. Cada operación financiera se relaciona con registros persistentes y conserva las condiciones pactadas al contratarse.

Este capítulo describe la conectividad, la base de datos y el código fuente del sistema ejecutado. El diseño distingue la interfaz utilizada en el navegador, la API que aplica las reglas del crédito y el almacenamiento relacional. El motor financiero utiliza aritmética decimal y clases independientes de HTTP y de la persistencia; esta separación permite explicar los algoritmos del Capítulo 4 mediante sus fórmulas, métodos y resultados numéricos. El entorno comprobado corresponde a una instalación local con Docker Desktop y acceso temporal mediante Cloudflare Tunnel; la máquina virtual de producción permanece como alternativa de despliegue, no como infraestructura aprovisionada.

## 6.1 Conectividad

### 6.1.1 Arquitectura general del sistema

FiadoYa emplea una arquitectura de tres capas físicas. La presentación corresponde a una aplicación Angular que se ejecuta en el navegador; Nginx distribuye los archivos estáticos y actúa como proxy inverso. La capa de aplicación está constituida por un backend Java con Spring Boot, que expone una API REST y concentra la autorización, las operaciones transaccionales y el cálculo financiero. La capa de datos utiliza MySQL 8.4.7 para conservar identidades, condiciones crediticias, compras, cronogramas, pagos e históricos.

Participan tres perfiles: el administrador de plataforma gestiona establecimientos y asignaciones; el administrador de comercio opera los recursos de las tiendas donde tiene membresía; el cliente consulta exclusivamente sus cuentas. Una misma persona puede administrar un comercio y figurar como cliente de otro sin adquirir permisos administrativos en este último. No existe comunicación directa entre el navegador y MySQL: toda consulta o modificación pasa por la API y sus controles de acceso.

La aplicación web constituye el sistema utilizado por los usuarios; el navegador es el programa que interpreta su interfaz; Angular es el código de presentación ejecutado en ese navegador; Nginx es el servidor web; y Spring Boot es la aplicación del servidor. Estas funciones se mantienen separadas, aunque sus componentes se ejecuten en un mismo equipo durante la demostración.

Nota. Elaboración propia. Se representan las responsabilidades y los recorridos definidos en frontend/src, backend/src y docker-compose.yml. Las flechas no implican microservicios.

**Figura 6.1. Arquitectura general implementada de FiadoYa**

![Arquitectura general implementada de FiadoYa](../diagramas/capitulo6/arquitectura-general.png)

Nota. Elaboración propia. Se representan las responsabilidades y los recorridos definidos en frontend/src, backend/src y docker-compose.yml. Las flechas no implican microservicios.

### 6.1.2 Arquitectura lógica

La organización lógica del frontend se basa en componentes autónomos. AppComponent conserva la sesión visible, el comercio activo y la vista seleccionada; los componentes de autenticación, punto de venta, cuenta y rendimiento realizan las interacciones específicas. ApiService centraliza las solicitudes con HttpClient. La dependencia @angular/router está declarada, pero el código no configura provideRouter, Routes ni un router-outlet: la navegación implementada utiliza la propiedad page, el método navigate y condiciones de plantilla. Por ello, las vistas no deben describirse como rutas Angular independientes.

El backend es un monolito modular organizado por los contextos iam, stores, customers, catalog, sales, finance, payments, accounts, reporting, support y shared. Los controladores de api reciben las solicitudes; los servicios de application coordinan operaciones del crédito; finance/domain contiene los calculadores puros; y shared/infrastructure reúne las entidades JPA y el repositorio Data. La separación es pragmática: los mantenimientos sencillos se ejecutan en controladores transaccionales, mientras que compras y pagos disponen de servicios de aplicación propios. No se implementa una arquitectura hexagonal completa ni una separación estricta por puertos y adaptadores.

La Figura de contenedores utiliza la perspectiva C4 para diferenciar unidades de ejecución y almacenamiento, no clases del código. En esta notación, un contenedor lógico no equivale necesariamente a un contenedor Docker: Angular se ejecuta en el navegador, mientras Nginx, la API y MySQL se despliegan como servicios de Compose. La documentación del modelo C4 distingue las vistas de contexto, contenedores y componentes según su nivel de abstracción (C4 model, s. f.).

Nota. Elaboración propia. El frontend Angular se ejecuta en el navegador. Los archivos se sirven desde Nginx; la API y MySQL son procesos separados.

**Figura 6.2. Vista C4 de contenedores lógicos**

![Vista C4 de contenedores lógicos](../diagramas/capitulo6/c4-contenedores.png)

Nota. Elaboración propia. El frontend Angular se ejecuta en el navegador. Los archivos se sirven desde Nginx; la API y MySQL son procesos separados.

### 6.1.3 Arquitectura física

El entorno ejecutado reside en un equipo Windows con Docker Desktop y motor Linux. Docker Compose inicia tres servicios: mysql, backend y frontend. El servicio frontend publica el puerto 80 de Nginx en 127.0.0.1:4200 del equipo anfitrión. La API escucha en el puerto interno 8080 y MySQL en el 3306; ninguno de estos dos servicios publica un puerto hacia el equipo cliente. La aparición de 3306/tcp en docker compose ps indica un puerto del contenedor, no una publicación en la interfaz del anfitrión.

La red web conecta Nginx con la API. La red database, declarada internal: true, permite la comunicación entre el backend y MySQL. El volumen mysql_data se monta en /var/lib/mysql y conserva la información al recrear contenedores sin eliminar el volumen. Los health checks y las condiciones depends_on retrasan el inicio de componentes dependientes hasta que sus servicios necesarios estén disponibles.

Para acceso externo de demostración se ejecutó cloudflared en el equipo anfitrión, apuntando a http://localhost:4200. Cloudflare proporciona una URL HTTPS temporal y transporta las solicitudes hacia Nginx; esta configuración no convierte al equipo en una VM de producción ni representa un despliegue permanente. El proxy conserva el protocolo HTTPS recibido mediante X-Forwarded-Proto y el backend utiliza forward-headers-strategy: framework. En el acceso HTTPS comprobado se emitió la cookie de sesión con Secure; en HTTP local este atributo depende de request.isSecure().

Se prepararon instrucciones para una VM Ubuntu con Docker Compose, pero no se aprovisionó ni se desplegó dicha máquina. El diagrama distingue el entorno efectivamente ejecutado de esa posibilidad de operación futura. No se implementaron Kubernetes, balanceadores, servicios administrados de base de datos ni infraestructura distribuida.

Nota. Elaboración propia. El volumen y las redes corresponden a docker-compose.yml. La alternativa Ubuntu se documentó, pero no se representa como un servidor existente.

**Figura 6.3. Despliegue local ejecutado y acceso temporal**

![Despliegue local ejecutado y acceso temporal](../diagramas/capitulo6/despliegue-real.png)

Nota. Elaboración propia. El volumen y las redes corresponden a docker-compose.yml. La alternativa Ubuntu se documentó, pero no se representa como un servidor existente.

### 6.1.4 Comunicación entre componentes

Cuando el usuario confirma una operación, el componente Angular construye un objeto de solicitud y lo envía mediante ApiService. El navegador utiliza el mismo origen de la aplicación para /api. Nginx reenvía la solicitud al backend, donde Spring Security valida la sesión y la protección CSRF, y el controlador realiza la validación de entrada. El servicio de aplicación consulta o modifica entidades mediante JPA; el controlador devuelve JSON y Angular actualiza la vista. El navegador puede mostrar cálculos preliminares de subtotales, pero el importe contractual se determina nuevamente en el servidor con datos persistidos.

Nginx utiliza el resolvedor DNS de Docker 127.0.0.11 y renueva la resolución cada diez segundos, de modo que puede localizar nuevamente el backend después de recrearlo. No se implementaron WebSocket, colas de mensajería, gRPC ni comunicación entre microservicios. El único acceso adicional activado durante la demostración fue el túnel temporal; no existe integración con RENIEC, SUNAT o pasarelas de pago.

**Tabla 6.1. Comunicación efectivamente implementada**

Componente origen | Componente destino | Protocolo | Formato de intercambio | Finalidad
--- | --- | --- | --- | ---
Navegador | Nginx | HTTP local; HTTPS en el acceso Cloudflare | HTML, CSS, JavaScript, fuentes e imágenes | Cargar y ejecutar la interfaz
Angular / ApiService | API, a través de Nginx | HTTP REST; HTTPS hasta el punto de acceso externo | JSON, cookies y cabeceras HTTP | Consultar y registrar operaciones
Nginx | Backend :8080 | HTTP en la red web | JSON y cabeceras reenviadas | Actuar como proxy inverso
Backend / JPA | MySQL :3306 | Protocolo MySQL sobre TCP mediante JDBC | SQL parametrizado y resultados relacionales | Persistir y consultar datos
Navegador autenticado | API de exportación | HTTP GET mediante el proxy | CSV | Descargar el cronograma de una cuenta
Cloudflare / agente local | Nginx del equipo anfitrión | Túnel de Cloudflare; HTTP hacia localhost:4200 | Solicitudes y respuestas HTTP | Acceso temporal de demostración

### 6.1.5 Autenticación, autorización y seguridad

AuthController.register recibe correo, contraseña y nombre mediante un DTO validado. El correo se normaliza y la contraseña se transforma con BCrypt, configurado con coste 12 en SecurityConfig.passwords. La entidad users conserva password_hash, no la contraseña original. El registro público asigna siempre CUSTOMER, incluso si se envía un atributo adicional de rol; no existe autoinscripción pública como administrador de plataforma.

En el inicio de sesión se verifica que el usuario esté activo y que BCrypt.matches confirme la contraseña. Se inserta un registro en auth_sessions con identificador de token y expiración real de una hora. NimbusJwtEncoder firma un JWT HMAC SHA-256 que incluye emisor, sujeto, identificador, emisión y vencimiento. El token se entrega en la cookie FIADOYA_SESSION, configurada como HttpOnly, SameSite=Strict, ruta / y duración de 3600 segundos; Secure se activa cuando la solicitud es reconocida como HTTPS. Las credenciales y los tokens no se incluyen en el contenido de los informes ni en el repositorio.

Spring Security OAuth2 Resource Server se utiliza para validar un JWT propio; no se implementó un servidor OAuth externo ni autenticación federada. La resolución acepta un encabezado Bearer o la cookie de sesión. Además de comprobar el token, el servidor consulta auth_sessions para verificar que no esté revocada y valida el estado del usuario y la fecha de expiración. La configuración STATELESS evita HttpSession, pero existe estado de revocación persistido: no se trata de una sesión exclusivamente autocontenida en el JWT. El cierre de sesión revoca todas las sesiones activas del usuario y solicita eliminar la cookie del navegador (Spring, s. f.).

Las operaciones que modifican datos requieren CSRF. El cliente obtiene el token desde /api/auth/csrf; la cookie XSRF-TOKEN es accesible para que HttpClient envíe X-XSRF-TOKEN. CORS utiliza el origen configurado en CORS_ORIGIN y permite los métodos y cabeceras definidos en SecurityConfig. El registro y el login son endpoints públicos respecto de autenticación, pero no están excluidos de CSRF. Los endpoints de salud, Swagger y OpenAPI también están permitidos por configuración; el resto requiere autenticación.

Access.managesStore exige el rol apropiado y una membresía del comercio consultado, salvo el administrador de plataforma. Access.account verifica adicionalmente la tienda de la cuenta y, cuando no existe permiso administrativo en ella, la titularidad del cliente vinculado. CustomerController aplica la misma distinción al listar clientes. El rol STORE_ADMIN en un comercio no concede acceso general a otro donde el usuario únicamente figura como cliente. managedStoreIds facilita la presentación del menú, pero la decisión de autorización permanece en el backend.

En la tabla de permisos, Plataforma corresponde a PLATFORM_ADMIN; Comercio, a STORE_ADMIN; y Cliente, a CUSTOMER. La membresía y la titularidad restringen el alcance de cada operación.

**Tabla 6.2. Roles y permisos según la implementación**

Operación | Plataforma | Comercio | Cliente
--- | --- | --- | ---
Registrar establecimientos y asignar administradores | Permitido | No permitido | No permitido
Consultar establecimientos | Todos | Con membresía o vínculo de cliente | Con vínculo de cliente
Mantener clientes y catálogo | Permitido por tienda | Solo tiendas administradas y activas | No permitido
Simular y confirmar compras | Permitido en comercio activo | Solo tiendas administradas y activas | No permitido
Consultar cuentas y cronogramas | Todas las cuentas | Cuentas de tiendas administradas; en otras, solo la propia | Exclusivamente las propias
Registrar pagos y cierres | Permitido | Solo tiendas administradas y activas | No permitido
Configurar límites y editar artículos | Permitido | No permitido | No permitido
Cambiar el reloj de demostración | Solo con perfil demo | No permitido | No permitido
Registrar y consultar soporte | Registro propio y lectura de solicitudes | Registro y lectura propios | Registro y lectura propios

Las variables DB_PASSWORD, DB_ROOT_PASSWORD, JWT_SECRET y las credenciales de bootstrap se proporcionan mediante .env y Compose. .gitignore excluye .env, .local, dependencias, compilados y las referencias académicas privadas. Bootstrap crea el primer PLATFORM_ADMIN únicamente cuando se suministran las variables correspondientes y todavía no existe ese rol en la base; exige una contraseña de 12 a 72 caracteres. El archivo .env.example describe las variables sin incluir sus valores reales.

Los DTO aplican restricciones de formato y magnitud; Errors centraliza errores de entrada, falta de recurso, denegación de acceso y conflictos de integridad. La idempotencia y los bloqueos de las operaciones financieras se explican en 6.2.6 y 6.3.5. Estas medidas no equivalen a una auditoría integral ni a certificación legal; el alcance implementado no incluye un procedimiento de prepago ni validación automática de normativa vigente.

Nota. Elaboración propia. Se sintetizan AuthController, SecurityConfig y Data. El token y las contraseñas se omiten de la figura.

**Figura 6.4. Secuencia real de autenticación y validación de sesión**

![Secuencia real de autenticación y validación de sesión](../diagramas/capitulo6/secuencia-autenticacion.png)

Nota. Elaboración propia. Se sintetizan AuthController, SecurityConfig y Data. El token y las contraseñas se omiten de la figura.

### 6.1.6 Infraestructura y requerimientos de hardware

El entorno observado utiliza Docker Desktop sobre Windows y contenedores Linux. Las compilaciones del backend se realizan con Maven 3.9.11 y Java 21; el frontend se construye con Node.js 24.13.1 dentro de su Dockerfile. La imagen de ejecución del backend contiene el JRE y se ejecuta como un usuario sin privilegios de root creado en ese Dockerfile. El navegador no necesita Java ni MySQL instalados.

La distribución Compose describe la infraestructura de ejecución; la guía de despliegue propone su reproducción en Ubuntu. No se dispone de mediciones de carga ni de un dimensionamiento validado por usuarios concurrentes. Por tanto, los recursos de la tabla se clasifican como condiciones de software observadas o estimaciones de planificación, y no como consumos medidos o características de una VM contratada.

**Tabla 6.3. Condiciones de ejecución y recomendaciones no medidas**

Entorno | Software necesario | Hardware o condición | Naturaleza del dato
--- | --- | --- | ---
Desarrollo con contenedores | Docker Engine/Desktop y Compose; Node.js para scripts de preparación; editor e IDE | Equipo compatible con contenedores Linux y virtualización | Software utilizado; capacidad no medida
Desarrollo fuera de contenedores | JDK 21, Maven 3.9.11, Node.js 24 compatible con Angular 21 y MySQL 8.4 | Acceso local a la base mediante una configuración de desarrollo explícita | Alternativa descrita; no es el despliegue Compose predeterminado
Servidor Ubuntu propuesto | Docker Engine y Compose; proxy TLS y dominio si se publica permanentemente | 2 vCPU, 4 GB de RAM y 10 GB de disco libre como punto de partida | Estimación orientativa, sin prueba de capacidad
Dispositivo cliente | Navegador actual con JavaScript, cookies y acceso al servidor | Pantalla de escritorio o móvil y conectividad; sin requisitos de CPU o RAM medidos | Interfaz responsive comprobada; sin umbral de hardware certificado

## 6.2 Base de datos

### 6.2.1 Motor de base de datos

El sistema ejecutado utiliza MySQL 8.4.7 y el motor de almacenamiento InnoDB. La elección responde a la necesidad de relacionar clientes, cuentas, compras, obligaciones y pagos con claves foráneas, restricciones de unicidad y transacciones. El modelo de InnoDB permite combinar lecturas consistentes con bloqueos para operaciones que modifican saldos (Oracle, s. f.). La selección es coherente con un monolito transaccional y evita incorporar una base distinta para cada contexto.

Spring Boot configura el DataSource y el pool HikariCP a partir de DB_URL, DB_USER y DB_PASSWORD. Spring Data JPA y Hibernate forman parte del conjunto de dependencias; el código de acceso implementado utiliza directamente EntityManager en el repositorio Data. No se declararon interfaces JpaRepository por entidad. Hibernate opera con ddl-auto: validate y open-in-view: false: comprueba el esquema existente y no mantiene el contexto abierto durante la representación de vistas.

Flyway ejecuta V1__initial.sql y V2__additional_integrity.sql. La primera migración crea las tablas, las relaciones, los índices y los artículos iniciales; la segunda agrega restricciones NOT NULL y CHECK a columnas seleccionadas. El historial flyway_schema_history confirma la aplicación de ambas versiones. No se editan migraciones ya aplicadas para introducir cambios nuevos. En la ejecución se registró una advertencia de Flyway sobre MySQL 8.4; las migraciones y la validación JPA concluyeron satisfactoriamente, sin que ello constituya una certificación exhaustiva de compatibilidad.

Las compras y los pagos se coordinan con @Transactional. El pool se configura con TRANSACTION_READ_COMMITTED; Data.lock utiliza PESSIMISTIC_WRITE y refresca la entidad después de obtener el bloqueo. Esto evita validar una compra con un saldo que hubiera sido cargado antes de esperar a una transacción concurrente. El bloqueo no pertenece al motor matemático: es una medida de consistencia de la capa de persistencia.

**Tabla 6.4. Migraciones observadas en la base ejecutada**

Versión | Descripción almacenada | success
--- | --- | ---
1 | initial | 1
2 | additional integrity | 1

### 6.2.2 Modelo entidad-relación implementado

La estructura comprobada contiene dieciocho tablas de aplicación y una tabla técnica de Flyway. El modelo se contrastó con V1 y V2 y con consultas a information_schema.columns y key_column_usage. Las exportaciones de la estructura real se conservan en docs/evidencias/esquema-real.tsv y relaciones-reales.tsv; las consultas utilizadas para este capítulo se incluyen en informe-cap6-consultas.sql.

La vista general agrupa las entidades por finalidad. Las vistas específicas identifican atributos principales, claves primarias y foráneas y multiplicidades. Una FK no única permite varios registros dependientes; la unicidad de credit_accounts.customer_id limita a una cuenta por cliente, y la de payment_allocations.obligation_id limita a una asignación de pago por obligación. Las relaciones cuyos campos aceptan NULL no se consideran obligatorias: la notación 1:N de las figuras resume la multiplicidad máxima de registros vinculados, y la opcionalidad se precisa en el texto y en las restricciones reales. Por ejemplo, customers.user_id es opcional, mientras purchases.account_id y payments.account_id son NOT NULL después de V2.

El conjunto de roles se representa en users.role mediante valores cerrados y un CHECK; no existe una tabla roles. La imagen de catálogo se conserva como products.image_url, sin tabla product_images. Las cuotas y obligaciones se unifican en payment_obligations. Las condiciones contractuales de la compra se conservan en purchases.terms_json, en lugar de una tabla purchase_credit_terms separada. Estas decisiones reducen duplicaciones y mantienen las funciones requeridas, sin afirmar que se reprodujo literalmente el diseño del primer hito.

Nota. Elaboración propia. La tabla técnica flyway_schema_history no forma parte del dominio comercial. Las relaciones completas se precisan en las vistas siguientes.

**Figura 6.5. Modelo general simplificado de las entidades de aplicación**

![Modelo general simplificado de las entidades de aplicación](../diagramas/capitulo6/er-general.png)

Nota. Elaboración propia. La tabla técnica flyway_schema_history no forma parte del dominio comercial. Las relaciones completas se precisan en las vistas siguientes.

Nota. Elaboración propia. PK identifica clave primaria; FK, referencia; UK, unicidad. El vínculo del cliente con users es opcional; otras FK también admiten NULL según el esquema.

**Figura 6.6. Entidades de identidad, establecimientos y clientes**

![Entidades de identidad, establecimientos y clientes](../diagramas/capitulo6/er-identidad.png)

Nota. Elaboración propia. PK identifica clave primaria; FK, referencia; UK, unicidad. El vínculo del cliente con users es opcional; otras FK también admiten NULL según el esquema.

Nota. Elaboración propia. Las relaciones 1:N expresan multiplicidad máxima. purchases.account_id y store_id son obligatorios; otras FK permiten NULL. terms_json contiene la instantánea contractual.

**Figura 6.7. Entidades del crédito, catálogo y compra**

![Entidades del crédito, catálogo y compra](../diagramas/capitulo6/er-credito-ventas.png)

Nota. Elaboración propia. Las relaciones 1:N expresan multiplicidad máxima. purchases.account_id y store_id son obligatorios; otras FK permiten NULL. terms_json contiene la instantánea contractual.

Nota. Elaboración propia. Una obligación admite como máximo una asignación, y una cuenta varios pagos y cierres. La unicidad cuenta/corte evita repetir un cierre.

**Figura 6.8. Entidades de pagos, obligaciones e históricos**

![Entidades de pagos, obligaciones e históricos](../diagramas/capitulo6/er-pagos-historicos.png)

Nota. Elaboración propia. Una obligación admite como máximo una asignación, y una cuenta varios pagos y cierres. La unicidad cuenta/corte evita repetir un cierre.

Nota. Elaboración propia. support_tickets.user_id referencia users. help_articles e interest_rate_limits no declaran relaciones foráneas.

**Figura 6.9. Entidades auxiliares de soporte y política de tasas**

![Entidades auxiliares de soporte y política de tasas](../diagramas/capitulo6/er-soporte-politica.png)

Nota. Elaboración propia. support_tickets.user_id referencia users. help_articles e interest_rate_limits no declaran relaciones foráneas.

### 6.2.3 Descripción de las tablas implementadas

La tabla siguiente resume la finalidad de las tablas existentes; no reproduce el diccionario completo de columnas del Capítulo 5. El diccionario de ese capítulo debe actualizarse con la estructura implementada, especialmente las entidades de sesión, membresía, versiones crediticias, asignación de pagos y cierres. Las relaciones de compra y pago no se reducen a una única fila de deuda: se separan los hechos contratados, sus obligaciones y la cancelación posterior.

**Tabla 6.5. Tablas existentes y responsabilidad en el sistema**

Nombre de tabla | Finalidad | Módulo asociado
--- | --- | ---
users | Identidad, rol, hash de contraseña y estado del usuario | IAM
auth_sessions | Identificador de token, vencimiento y revocación | IAM
stores | Datos y estado del establecimiento | Stores
store_memberships | Asignación de administradores por establecimiento | IAM / Stores
customers | Identificación, contacto, consentimiento y vínculo opcional con usuario | Customers
credit_accounts | Cuenta del cliente, moneda y capital utilizado | Accounts
credit_terms | Versiones de línea, calendario y tasas del cliente | Accounts / Finance
products | Catálogo, precios contado/lista, moneda, imagen y modalidad | Catalog
purchases | Compra y condiciones financieras históricas autocontenidas | Sales
purchase_items | Productos, cantidades, nombres y precios históricos | Sales
payment_obligations | Cronograma, capital, interés, importe, fecha y estado de cada obligación | Finance / Accounts
payments | Recepción de dinero, conceptos y saldo de capital posterior | Payments
payment_allocations | Desglose del pago por obligación cancelada | Payments
billing_cycles | Instantáneas de compras y obligaciones por cuenta/corte | Reporting
interest_rate_limits | Límites administrados por moneda, concepto, vigencia y fuente | Finance / Stores
audit_logs | Responsable, acción, recurso y fecha de operaciones registradas | Shared
support_tickets | Solicitudes almacenadas para revisión del equipo | Support
help_articles | Contenido de ayuda editable por la plataforma | Support
flyway_schema_history | Metadatos técnicos de las migraciones aplicadas | Infraestructura

### 6.2.4 Persistencia de las operaciones financieras

El caso documentado corresponde a la compra 8, cuenta 9 y pago 5, identificados en la base de demostración mediante consultas ejecutadas. La fecha operativa de compra fue el 06/10/2026 a las 10:38, con capital de S/ 164,00, tasa nominal anual de 24 % capitalizable cada 30 días, corte el día 15 a las 23:59 y pago el día 25. El financiamiento se contrató en tres cuotas. Las fechas de octubre y diciembre corresponden al reloj del perfil demo; no representan la fecha real del equipo en que se obtuvieron las evidencias.

El proceso inicia en users, stores y store_memberships para determinar identidad y autorización. customers identifica al deudor y credit_accounts mantiene la moneda y la línea utilizada. credit_terms aporta la versión vigente al contratar; products proporciona los datos del catálogo. La transacción inserta purchases y purchase_items, guarda las condiciones de esa compra y genera tres filas en payment_obligations. Los importes almacenados utilizan DECIMAL(24,10), aunque las cantidades monetarias de negocio se calculan y presentan con dos decimales.

**Listado 6.1. Consulta de la compra persistida**

```sql
SELECT id,store_id,account_id,purchased_at,financed,capitalized,grace_interest,cutoff,period_zero FROM purchases WHERE id=8;
```

**Tabla 6.6. Valores obtenidos de la compra seleccionada**

Campo | Valor almacenado
--- | ---
id / store_id / account_id | 8 / 7 / 9
purchased_at | 2026-10-06 10:38:00.000000
financed | 164.00
grace_interest | 2.07
capitalized | 166.07
cutoff | 2026-10-15 23:59:00.000000
period_zero | 2026-10-25

purchase_items conserva cada producto y su cantidad, además del precio contado, el precio de lista al crédito y el precio unitario utilizado. FinancingPolicy adopta el contado como base del principal para no duplicar intereses que pudieran estar incorporados en la lista. Por ello, los dos precios permanecen independientes y el subtotal contractual no se recalcula con el catálogo actualizado. En el caso ejecutado, dos unidades de arroz a S/ 52,00 y una de gas a S/ 60,00 forman el capital de S/ 164,00.

**Listado 6.2. Consulta del detalle histórico de la compra**

```sql
SELECT purchase_id,product_id,product_name,quantity,cash_price,credit_price,unit_price,subtotal FROM purchase_items WHERE purchase_id=8 ORDER BY id;
```

**Tabla 6.7. Detalle real de los ítems financiados**

Producto | Cant. | Contado | Lista crédito | Base unitaria | Subtotal
--- | --- | --- | --- | --- | ---
Arroz extra | 2 | 52.00 | 55.00 | 52.00 | 104.00
Balón de gas | 1 | 60.00 | 63.00 | 60.00 | 60.00

La gracia total abarca 19 días comerciales. Su interés redondeado es S/ 2,07 y se incorpora al capital utilizado de las cuotas, que pasa a S/ 166,07. El periodo cero es el 25/10/2026; la primera cuota vence un mes después. No existe una tabla independiente de periodos de gracia: purchases conserva grace_interest, capitalized y period_zero; purchased_at y period_zero permiten identificar sus fechas, y las condiciones históricas permiten reproducir el cálculo.

payment_obligations representa simultáneamente el cronograma y las obligaciones. opening y closing conservan saldos del cronograma original, interest el compensatorio, principal la amortización y amount el importe contratado. Estos saldos de cronograma no se reescriben después de pagar: el indicador paid y las asignaciones registran la cancelación. La tabla siguiente muestra los valores reales de las tres filas, con las columnas monetarias presentadas a dos decimales.

**Listado 6.3. Consulta del cronograma almacenado**

```sql
SELECT id,number,due_date,opening,interest,principal,amount,closing,CAST(paid AS UNSIGNED) AS paid FROM payment_obligations WHERE purchase_id=8 ORDER BY number;
```

**Tabla 6.8. Cronograma real de la compra**

N.º | Vencimiento | Saldo inicial | Interés | Capital | Cuota | Saldo final
--- | --- | --- | --- | --- | --- | ---
1 | 2026-11-25 | 166.07 | 3.32 | 54.27 | 57.59 | 111.80
2 | 2026-12-25 | 111.80 | 2.24 | 55.35 | 57.59 | 56.45
3 | 2027-01-25 | 56.45 | 1.13 | 56.45 | 57.58 | 0.00

El total contratado asciende a S/ 172,76. La última cuota se ajusta a S/ 57,58 para amortizar todo el saldo de S/ 56,45 y cerrar en cero. Al consultar la deuda el 06/12/2026, solo la primera cuota de S/ 57,59 era exigible; sus 11 días comerciales de atraso, con TEA moratoria de prueba de 35 %, generaron S/ 0,53 de mora. La cotización calculada no crea una fila diaria de intereses: la mora cancelada se materializa en payments.penalty y payment_allocations.penalty cuando se registra el pago.

PaymentService valida la recepción exacta de S/ 58,12, guarda el pago y crea una asignación para la primera obligación. La recepción se descompone en mora S/ 0,53, compensatorio S/ 3,32 y capital S/ 54,27. Se marca esa obligación como pagada y se resta únicamente el capital de credit_accounts.used. Las cuotas futuras permanecen pendientes, y el capital utilizado pasa de S/ 166,07 a S/ 111,80. El sistema registra el medio, la fecha operativa y el usuario responsable, pero no ejecuta un cobro bancario.

**Listado 6.4. Consulta del pago y de su asignación**

```sql
SELECT id,account_id,paid_at,received,penalty,interest,principal,remaining_capital,method FROM payments WHERE id=5;
SELECT payment_id,obligation_id,penalty,interest,principal FROM payment_allocations WHERE payment_id=5;
```

**Tabla 6.9. Pago efectivamente registrado y desglose**

Dato | Resultado
--- | ---
Pago / cuenta | 5 / 9
Fecha de pago | 2026-12-06
Monto recibido | 58.12
Mora / compensatorio / capital | 0.53 / 3.32 / 54.27
Capital pendiente posterior | 111.80
Medio almacenado | CASH (efectivo)
payment_allocations: payment_id / obligation_id | 5 / 17

**Tabla 6.10. Estado persistido de las obligaciones después del pago**

Obligación id | Cuota | paid convertido a entero
--- | --- | ---
17 | 1 | 1
18 | 2 | 0
19 | 3 | 0

**Listado 6.5. Consulta del capital utilizado después de pagar**

```sql
SELECT id,store_id,customer_id,currency,used FROM credit_accounts WHERE id=9;
```

**Tabla 6.11. Saldo de la cuenta consultada**

Cuenta | Moneda | used
--- | --- | ---
9 | PEN | 111.80

Las consultas de este apartado son lecturas y no alteran los registros. Sus resultados originales se conservan en docs/evidencias/informe-cap6-datos-reales.json; el archivo SQL asociado permite repetirlas con los mismos identificadores. Las imágenes existentes del cronograma y del pago complementan estas tablas, pero las tablas editables reflejan directamente los datos de MySQL. No se han recreado pantallas artificiales como evidencia.

### 6.2.5 Conservación de las condiciones crediticias históricas

La observación del profesor exige que una modificación posterior de la tasa del cliente no altere compras previas. La implementación utiliza dos mecanismos complementarios. CreditService.version crea una fila nueva en credit_terms al modificar condiciones; CreditService.latest selecciona la versión más reciente para nuevas operaciones. Al contratar, SalesService.purchase serializa el objeto Terms en purchases.terms_json, junto con la moneda, el corte, el periodo cero, el capital, la gracia y el plazo registrados en sus columnas.

Terms contiene moneda, límite, plazo máximo, día y hora de corte, día de pago y ambas tasas con porcentaje, tipo, periodicidad y capitalización. SalesService.snapshot reconstruye ese objeto desde la compra. PaymentService.penalty consulta la instantánea de la compra vinculada a la obligación y no CreditService.latest. De este modo, la mora sigue utilizando la tasa pactada, incluso cuando el cliente obtiene condiciones nuevas.

terms_json es una columna LONGTEXT con contenido JSON serializado, no una columna MySQL JSON ni una firma criptográfica. La conservación histórica se garantiza por los flujos de aplicación que no reescriben la compra ni las versiones anteriores. No se implementaron triggers de inmutabilidad, sellado criptográfico o protección frente a un administrador que modifique directamente la base.

**Listado 6.6. Consulta ejecutada de la tasa contractual histórica**

```sql
SELECT id,JSON_UNQUOTE(JSON_EXTRACT(terms_json,'$.compensatory.type')) AS rate_type, JSON_EXTRACT(terms_json,'$.compensatory.percent') AS rate_percent,JSON_EXTRACT(terms_json,'$.compensatory.periodDays') AS period_days,JSON_EXTRACT(terms_json,'$.compensatory.capitalizationDays') AS capitalization_days,JSON_EXTRACT(terms_json,'$.penalty.percent') AS penalty_percent FROM purchases WHERE id=8;
```

**Tabla 6.12. Condiciones pactadas leídas desde terms_json**

Id | Tipo compensatorio | Porcentaje | Periodo (días) | Capitalización (días) | Mora (%)
--- | --- | --- | --- | --- | ---
8 | NOMINAL | 24.0 | 360 | 30 | 35.0

La conservación frente a un cambio posterior también está respaldada por el caso ejecutado completeAcademicPurchaseAndLatePaymentArePersistedAndIdempotent, en backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java. Después de comprar con TNA 24 % y mora TEA 35 %, el caso agrega condiciones efectivas anuales de 99 % para ambos conceptos y vuelve a liquidar la compra original. Las aserciones comprueban que la mora permanece en S/ 0,53 y el total en S/ 58,12; tras pagar, el capital futuro es S/ 111,80. El resultado satisfactorio está registrado en el reporte JUnit. Los valores de 99 % pertenecen a esa base efímera de integración; no se atribuyen a la cuenta de demostración consultada en las tablas SQL de este apartado.

**Tabla 6.13. Contraste verificado de la prueba de conservación histórica**

Momento | Condición compensatoria | Condición moratoria | Resultado de la compra original
--- | --- | --- | ---
Contratación | TNA 24 %, capitalización de 30 días | TEA 35 % | Capital capitalizado 166,07
Nueva versión del cliente | TEA 99 % | TEA 99 % | La instantánea anterior se conserva
Liquidación de la compra anterior | Se utiliza la condición contractual | Se utiliza TEA 35 % | Mora 0,53; exigible 58,12; capital posterior 111,80

### 6.2.6 Integridad y seguridad de los datos

Las claves primarias identifican los registros; las foráneas relacionan cuentas, compras, obligaciones y pagos. Las restricciones únicas incluyen correo de usuario, membresía tienda/usuario, documento por tienda y tipo, código de producto por tienda, clave de operación por tienda, número de obligación por compra, obligación cancelada y cuenta/corte. Los CHECK verifican, entre otros valores, importes no negativos, capital financiado positivo y rangos de plazo y calendario. Los índices por cuenta, fecha, vencimiento y vigencia apoyan las consultas de operación.

V2 establece NOT NULL en columnas seleccionadas; no todas las FK del esquema son obligatorias. Tampoco se definieron claves foráneas compuestas que impidan por sí solas toda combinación de identificadores de tiendas distintas. El backend completa estas garantías con Access y con las comprobaciones de pertenencia de cuenta, cliente y producto en los servicios. Una restricción relacional no sustituye la autorización, y la autorización no debe presentarse como una restricción nativa de MySQL.

SalesService y PaymentService bloquean la cuenta antes de modificar la línea. Cada petición financiera exige Idempotency-Key; si ya existe, se compara el hash SHA-256 del cuerpo serializado con el guardado y se devuelve la operación previa o se rechaza la reutilización con datos diferentes. La unicidad de la base constituye una segunda barrera. La asignación única por obligación, la liquidación completa y la prohibición de saldo negativo complementan el control de pagos.

Los históricos se conservan mediante bajas lógicas de los maestros, condiciones versionadas e instantáneas de cierres. CycleService y CycleScheduler generan cierres idempotentes; la programación se ejecuta cada minuto en America/Lima y la acción manual utiliza el reloj operativo. Los cierres nuevos incluyen cuotas de compras anteriores con vencimiento en el periodo. Un cierre tardío conserva el estado al generarse y no reconstruye automáticamente todos los estados que existían en fechas pasadas; una nueva versión del algoritmo no reescribe los cierres ya almacenados.

El volumen persistente evita perder registros al recrear los contenedores sin eliminar el volumen. Se dispone de scripts de copia de seguridad y se ejecutó un volcado local, pero no se ensayó su restauración. La producción requiere definir y comprobar restauración, TLS permanente, supervisión y gestión de secretos. No se implementó cifrado propio de columnas ni se afirma una certificación integral de seguridad. Las consultas finales registraron cero saldos inconsistentes y cero compras u obligaciones cruzadas entre tiendas en los datos comprobados.

## 6.3 Código fuente

### 6.3.1 Lenguajes de programación y tecnologías

El frontend se desarrolla en TypeScript y plantillas HTML con estilos CSS; el backend utiliza Java y las migraciones utilizan SQL. El conjunto permite separar la interacción del navegador de las reglas contractuales y del almacenamiento. Angular proporciona componentes y formularios; Spring Boot configura la API, la seguridad y la persistencia; MySQL mantiene las relaciones transaccionales. La potenciación financiera se apoya en big-math, mientras las fórmulas y la política de redondeo permanecen identificables en clases propias.

Las versiones de la tabla se obtuvieron de frontend/package.json, su archivo lock, backend/pom.xml, las dependencias resueltas registradas en los reportes JUnit y los Dockerfiles. Se distingue la versión del framework Angular de la de sus herramientas CLI/build. La versión Java objetivo es 21 y la ejecución final de las pruebas documentadas fue 21.0.9; no se sustituye ese dato por la versión del JDK instalado en el anfitrión.

**Tabla 6.14. Tecnologías y versiones verificadas en el proyecto**

Área | Tecnología | Versión | Finalidad dentro del sistema
--- | --- | --- | ---
Frontend | Angular | 21.2.26 | Componentes autónomos, formularios y presentación
Compilación frontend | Angular CLI / build | 21.2.31 | Construcción y servidor de desarrollo
Lenguaje frontend | TypeScript | 5.9.3 | Código tipado de componentes y servicios
Estilos | Tailwind CSS / PostCSS | 4.1.17 | Procesamiento de estilos, junto con CSS propio
Fuentes | @fontsource/inter | 5.2.8 | Distribución local de tipografía
Asincronía | RxJS | 7.8.2 | HttpClient y conversión de observables
Construcción | Node.js | 24.13.1 en Docker | Instalación y compilación del frontend
Backend | Java | 21; ejecución 21.0.9 | Reglas y motor financiero
Backend | Spring Boot | 3.5.7 | Arranque y configuración del monolito
API HTTP | Spring Web MVC | 6.2.12 | Controladores REST y validación de solicitudes
Seguridad | Spring Security | 6.5.6 | Filtros, CSRF, JWT y autorización
Persistencia | Spring Data JPA | 3.5.5 | Conjunto de integración de persistencia
Persistencia | Hibernate ORM | 6.6.33.Final | Mapeo de entidades y operaciones JPA
Conexiones | HikariCP | 6.3.3 | Pool con READ_COMMITTED
Base de datos | MySQL | 8.4.7 | Almacenamiento relacional InnoDB
Acceso MySQL | Connector/J | 9.4.0 | Controlador JDBC
Migraciones | Flyway | 11.7.2 | Versionado y aplicación de SQL
Matemática decimal | big-math | 2.3.2 | Potencias fraccionarias BigDecimal
API documentada | Springdoc OpenAPI | 2.8.14 | Especificación y Swagger UI
Pruebas Java | JUnit Jupiter | 5.12.2 | Pruebas unitarias e integración
Herramientas de prueba | Mockito | 5.17.0 | Dependencia de spring-boot-starter-test
Base efímera de integración | Testcontainers | 1.21.3 | MySQL real para pruebas aisladas
Pruebas de navegador | Playwright | 1.56.1 | Recorridos E2E y capturas reales
Construcción Java | Maven | 3.9.11 | Resolución y compilación reproducible
Infraestructura | Nginx | 1.28.0 | Servidor estático y proxy inverso
Infraestructura | Docker / Compose | Engine 29.5.2; Compose v5.1.3 observados | Servicios, redes, volumen y salud

Las dependencias Java administradas se fijan mediante el BOM de Spring Boot; las versiones de big-math, Springdoc y Testcontainers se declaran en el POM. package-lock.json conserva la resolución del frontend. La inclusión de Mockito no significa que los calculadores dependan de objetos simulados: sus pruebas llaman directamente a clases puras. La documentación de API y las herramientas de pruebas se enumeran por su función técnica; este apartado no desarrolla la sección de validación y pruebas del informe.

### 6.3.2 Estructura general del proyecto

**Listado 6.7. Árbol simplificado de archivos realmente existentes**

```text
fiadoya/                         # raíz actual del repositorio
├── frontend/
│   ├── src/app/
│   │   ├── iam/                 # autenticación
│   │   ├── sales/               # punto de venta
│   │   ├── accounts/            # cuenta y pagos
│   │   ├── reporting/           # rendimiento
│   │   ├── core/                # API y definición de formularios
│   │   └── shared/              # editor y ayuda reutilizable
│   ├── e2e/                    # recorridos Playwright
│   ├── package.json / package-lock.json
│   ├── angular.json / tsconfig.json
│   ├── Dockerfile / nginx.conf
│   └── playwright.config.ts
├── backend/
│   ├── src/main/java/pe/fiadoya/
│   │   ├── iam/ stores/ customers/ catalog/
│   │   ├── sales/ finance/ payments/ accounts/
│   │   └── reporting/ support/ shared/
│   ├── src/main/resources/
│   │   ├── application.yml
│   │   └── db/migration/        # V1 y V2
│   ├── src/test/java/pe/fiadoya/
│   ├── pom.xml
│   └── Dockerfile
├── infrastructure/              # índice de infraestructura
├── docs/                        # informe, modelos y evidencias
├── scripts/                     # preparación, demo, SQL y copias
├── tests/                       # índice de pruebas
├── docker-compose.yml / docker-compose.test.yml
├── .env.example / .gitignore
└── README.md / PROGRESS.md
```

frontend concentra la presentación y sus recorridos de navegador. backend contiene el dominio financiero, la coordinación transaccional, la API y las entidades. La configuración ejecutable de despliegue está en la raíz y en los Dockerfiles; infrastructure contiene un índice explicativo y no una plataforma de infraestructura adicional. docs reúne el material técnico y las evidencias; scripts contiene preparación de variables, datos ficticios, consultas y copias de seguridad. tests actúa como índice, mientras las pruebas ejecutables residen junto a backend y frontend.

El directorio privado recibido se denomina reference, no references. Se excluye del control de versiones junto con las extracciones de sus documentos. Las carpetas node_modules, target, dist, .local y los archivos .env tampoco integran el código a entregar. El árbol omite estos elementos para identificar las fuentes mantenidas, sin presentar compilados o credenciales como parte del repositorio público.

### 6.3.3 Arquitectura y componentes del frontend

main.ts inicia AppComponent con bootstrapApplication, registra la localización es-PE y configura HttpClient con las cookies y cabeceras XSRF utilizadas por el servidor. Los componentes se declaran standalone y utilizan imports explícitos. AppComponent orquesta vistas mediante la propiedad page y el método navigate; conserva el comercio seleccionado y adapta el menú de acuerdo con el permiso del usuario en ese comercio. Los permisos del menú son una ayuda de interacción, no una barrera de autorización del servidor.

AuthComponent registra e inicia sesión después de obtener CSRF; AppComponent consulta /auth/me al iniciar para recuperar la identidad. No se almacena el JWT en localStorage ni se implementa un servicio de autenticación separado. PointOfSaleComponent construye ítems, invalida simulaciones cuando cambian datos y solicita la confirmación con una clave de idempotencia. AccountComponent consulta cuenta y liquidación, registra pagos completos y presenta estados históricos. YieldComponent solicita el rendimiento contractual de una compra.

Los formularios utilizan FormsModule y ngModel. EditorField describe claves, tipos, opciones y ayudas; form-definitions.ts concentra la configuración de comercio, producto y cliente, además de las funciones customerPayload y flattenCustomer. EditorComponent devuelve un Record de valores; varias respuestas se manejan con any o arreglos de objetos. No se implementó un conjunto de modelos de dominio TypeScript exhaustivamente tipados ni un almacén NgRx. FieldComponent presenta ayuda reutilizable mediante contenido proyectado y details/summary; su descripción funcional completa corresponde al apartado 6.4, no desarrollado aquí.

ApiService ofrece get, post y put mediante HttpClient y firstValueFrom. Cuando una compra o pago incluye clave, se envía Idempotency-Key. Los componentes notifican con ChangeDetectorRef.markForCheck al terminar sus procedimientos asíncronos y se reinician las selecciones dependientes al cambiar de comercio. Las cifras mostradas con Intl.NumberFormat o Number no sustituyen la aritmética contractual de BigDecimal del backend. La organización por componentes y sus plantillas corresponde a la unidad de presentación descrita por Angular (s. f.).

Nota. Elaboración propia. Las dependencias mostradas resumen AppComponent, componentes autónomos, ApiService y formularios compartidos; no representan rutas Angular configuradas.

**Figura 6.10. Componentes principales del frontend implementado**

![Componentes principales del frontend implementado](../diagramas/capitulo6/componentes-frontend.png)

Nota. Elaboración propia. Las dependencias mostradas resumen AppComponent, componentes autónomos, ApiService y formularios compartidos; no representan rutas Angular configuradas.

### 6.3.4 Arquitectura y componentes del backend

FiadoYaApplication inicia Spring Boot y habilita la programación de tareas. Los controladores se agrupan por contexto y exponen DTO validados. SalesController delega simulación y compra en SalesService; PaymentController delega cotización y pago en PaymentService; AccountController reúne el estado de cuenta. StoreController, CustomerController y ProductController mantienen maestros y condiciones. DashboardController y ReportController producen indicadores, cierres, rendimiento, auditoría y exportaciones. SupportController y PlatformSettingsController atienden soporte y configuración, respectivamente.

Los servicios de aplicación preservan el orden de negocio. CreditService selecciona o agrega condiciones; SalesService comprueba pertenencia, moneda, modalidad, plazo, tasas y crédito antes de persistir; PaymentService identifica obligaciones exigibles, calcula mora histórica y actualiza el saldo; CycleService conserva instantáneas por corte. OperationalClock devuelve fecha y hora de America/Lima y permite una sustitución únicamente en perfil demo; el reloj de seguridad de sesiones sigue utilizando Instant.now y no el reloj financiero simulado.

Model.java declara dieciocho clases estáticas anidadas con @Entity y @Table. Data utiliza EntityManager.persist, find y consultas JPQL con parámetros posicionales; también centraliza el bloqueo y refresco de cuentas. La agrupación de entidades en un archivo y el repositorio genérico son decisiones de esta implementación y no deben describirse como dieciocho repositorios Spring Data independientes. La capa de cálculo no importa controladores ni entidades JPA.

La seguridad se configura en iam/infrastructure/SecurityConfig.java y la autorización de recursos en iam/application/Access.java. Errors, en shared/api, convierte errores de entrada, recurso inexistente, falta de autorización y conflictos relacionales en respuestas controladas. Las restricciones de los DTO y las comprobaciones de aplicación complementan las restricciones SQL; no se asume que una validación visual pueda garantizar consistencia por sí misma.

Nota. Elaboración propia. La capa de cálculo es independiente de Spring MVC y de Data. Las operaciones de mantenimiento simples permanecen en controladores transaccionales.

**Figura 6.11. Componentes y dependencias principales del backend**

![Componentes y dependencias principales del backend](../diagramas/capitulo6/componentes-backend.png)

Nota. Elaboración propia. La capa de cálculo es independiente de Spring MVC y de Data. Las operaciones de mantenimiento simples permanecen en controladores transaccionales.

### 6.3.5 Implementación del motor financiero

El motor se localiza en backend/src/main/java/pe/fiadoya/finance/domain. FinanceEngine contiene tipos inmutables record, enumeraciones y funciones de fachada; FinancialCalculationService coordina los calculadores. El cálculo usa MathContext de 34 cifras significativas con HALF_UP y redondeo monetario a dos decimales en FinanceEngine.money. Las tasas de entrada representan porcentajes y se transforman en fracciones decimales; TEA, TEM y TED son equivalencias de 360, 30 y 1 día comercial. La biblioteca big-math resuelve la potencia fraccionaria sin convertir dinero o tasas a float o double como representación principal.

Los fragmentos siguientes se extraen de los métodos reales; no constituyen pseudocódigo ni versiones reescritas para el informe. Las referencias al Capítulo 4 corresponden al pseudocódigo corregido de docs/pseudocodigo-financiero.md. El informe parcial requiere actualizar el periodo cero, la fecha de mora y la base de financiamiento para evitar contradicciones con estos métodos.

#### Conversión de tasas nominales y efectivas

InterestRateConverter.effectiveRate recibe Rate y targetDays. percent es el porcentaje original; D, su periodo en días; c, la capitalización nominal; y d, el periodo objetivo. Para una tasa efectiva se usa directamente su periodo; para una nominal, el periodo se divide entre su capitalización y se obtiene la tasa efectiva de cada subperiodo. La validación de Rate exige D entre 1 y 360 y, para nominales, c positivo que divida exactamente a D.

i(d) = (1 + i(D))^(d/D) − 1

i(d) = (1 + j/(D/c))^(d/c) − 1

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java`. Método: `effectiveRate`.

**Listado 6.8. Conversión porcentual y potencia decimal**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java`. Método: `effectiveRate`.

```java
public BigDecimal effectiveRate(Rate rate, int targetDays) {
  if (targetDays < 0) throw new IllegalArgumentException("Días negativos");
  BigDecimal decimalRate = rate.percent().movePointLeft(2);
  int sourceDays =
      rate.type() == RateType.EFFECTIVE ? rate.periodDays() : rate.capitalizationDays();
  BigDecimal periodicRate =
      rate.type() == RateType.EFFECTIVE
          ? decimalRate
          : decimalRate.divide(
              BigDecimal.valueOf(rate.periodDays() / rate.capitalizationDays()), MC);
  BigDecimal exponent = BigDecimal.valueOf(targetDays).divide(BigDecimal.valueOf(sourceDays), MC);
  return BigDecimalMath.pow(BigDecimal.ONE.add(periodicRate), exponent, MC)
      .subtract(BigDecimal.ONE, MC);
}
```

El método divide el porcentaje entre 100 mediante movePointLeft(2), determina periodicRate y calcula el exponente con la misma precisión. El resultado es una tasa decimal, no un importe redondeado a centavos. Una TNA de 24 % capitalizable mensualmente produce TEM de 0,02; una tasa nominal trimestral de 6 % con capitalización de 30 días produce la misma TEM. Una tasa efectiva mensual de 2 % se convierte a TEA aproximada de 26,8241795 %. Este algoritmo se aplica tanto al interés compensatorio como al moratorio y corresponde al apartado 4.1.

#### Cálculo de días comerciales bajo 30/360

CommercialDayCalculator.between aplica una convención explícita: cada fecha de fin de mes, incluido febrero, se normaliza al día 30; en otros casos se usa el menor entre el día y 30. Y y M representan año y mes, y D* el día normalizado. La salida es un entero con signo; los calculadores de mora y gracia deciden cómo tratar valores negativos. Esta variante académica no debe confundirse con días naturales ni con todas las variantes 30E/360 o ISDA.

d = 360(Y₂ − Y₁) + 30(M₂ − M₁) + D₂* − D₁*

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`. Método: `between`.

**Listado 6.9. Diferencia comercial y normalización de finales de mes**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`. Método: `between`.

```java
public int between(LocalDate start, LocalDate end) {
  int startDay = normalizedDay(start), endDay = normalizedDay(end);
  return 360 * (end.getYear() - start.getYear())
      + 30 * (end.getMonthValue() - start.getMonthValue())
      + endDay
      - startDay;
}
```

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`. Método: `normalizedDay`.

**Listado 6.10. Normalización explícita del día comercial**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`. Método: `normalizedDay`.

```java
private int normalizedDay(LocalDate date) {
  return date.getDayOfMonth() == date.lengthOfMonth() ? 30 : Math.min(date.getDayOfMonth(), 30);
}
```

Del 25/11/2026 al 06/12/2026 se obtienen 11 días comerciales. Del 28/02/2026 al 31/03/2026 se obtienen 30, aunque los días naturales sean distintos. La convención está centralizada, por lo que gracia, mora y rendimiento no aplican tratamientos diferentes de febrero. Su referencia corresponde al apartado 4.2.

#### Determinación del ciclo de corte y la fecha de pago

BillingCycleCalculator.calculate compara la fecha-hora local de compra con el corte del mes. La igualdad exacta permanece en el ciclo actual; una compra posterior desplaza el corte al mes siguiente. El día de pago se limita al último del mes y se traslada un mes si precede a la fecha del corte. FinanceEngine.day usa YearMonth, no una suma fija de treinta días calendario.

compra ≤ corte ⇒ ciclo actual; compra > corte ⇒ siguiente mes

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java`. Método: `calculate`.

**Listado 6.11. Asignación de corte y fecha de pago**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java`. Método: `calculate`.

```java
public Cycle calculate(LocalDateTime purchase, Terms terms) {
  YearMonth month = YearMonth.from(purchase);
  LocalDateTime cutoff = day(month, terms.cutoffDay()).atTime(terms.cutoffTime());
  if (purchase.isAfter(cutoff)) {
    month = month.plusMonths(1);
    cutoff = day(month, terms.cutoffDay()).atTime(terms.cutoffTime());
  }
  LocalDate paymentDate = day(month, terms.paymentDay());
  if (paymentDate.isBefore(cutoff.toLocalDate()))
    paymentDate = day(month.plusMonths(1), terms.paymentDay());
  return new Cycle(cutoff, paymentDate);
}
```

La compra del 06/10/2026 pertenece al corte del 15/10/2026 y al pago del 25/10/2026. Una compra exactamente a las 23:59:00 del día 15 conserva ese ciclo; un segundo después pertenece al corte siguiente. Si se ingresa 23:59 sin segundos, el valor representa 23:59:00. La implementación y el apartado 4.2 distinguen así calendario, instante de corte y días comerciales.

#### Periodo de gracia total y capitalización

GracePeriodCalculator.calculate obtiene los días entre compra y pago del ciclo. P es el principal; d_g, la duración de gracia; i(d_g), la tasa efectiva equivalente; I_g, el interés de gracia; y P_g, el capital después de incorporarlo. La fórmula financiera continua y el criterio monetario del código se expresan separadamente para hacer visible el redondeo.

P_g = P(1 + TEA)^(d_g/360)

I_g = redondear(P·i(d_g), 2); P_g = P + I_g

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java`. Método: `calculate`.

**Listado 6.12. Cálculo de gracia y capital monetario**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java`. Método: `calculate`.

```java
public Grace calculate(BigDecimal principal, LocalDate purchase, LocalDate end, Rate rate) {
  int days = new CommercialDayCalculator().between(purchase, end);
  if (days < 0) throw new IllegalArgumentException("Fin de gracia anterior a compra");
  BigDecimal interest =
      money(principal.multiply(new InterestRateConverter().effectiveRate(rate, days), MC));
  return new Grace(days, interest, principal.add(interest));
}
```

El método rechaza un final de gracia anterior a la compra. Primero calcula y redondea el interés; después lo agrega al principal, que ya tiene dos decimales. Con P=164,00 y 19 días de gracia se obtiene I_g=2,07 y P_g=166,07. FinancialCalculationService utiliza ese capital para cuotas y fija periodZero en el 25/10/2026. Para pago único, la gracia no se incorpora a la línea como capital: se registra como compensatorio de la obligación. La correspondencia matemática es el apartado 4.3.

#### Cuota por método francés vencido simple ordinario

FrenchAmortizationCalculator.installment recibe el capital ya capitalizado, la tasa mensual decimal y el número de cuotas. C representa la cuota base; i es TEM; n es el plazo; y P_g, el capital. El método diferencia accumulatedFactor, numerator y denominator para mantener reconocible la fórmula. Cuando i=0 utiliza división simple y evita un denominador nulo.

C = P_g · [i(1+i)^n]/[(1+i)^n − 1]

i = 0 ⇒ C = P_g/n

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`. Método: `installment`.

**Listado 6.13. Cálculo de cuota francesa y caso de tasa cero**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`. Método: `installment`.

```java
public BigDecimal installment(BigDecimal capital, BigDecimal monthlyRate, int months) {
  if (months < 1) throw new IllegalArgumentException("Número de cuotas positivo");
  if (monthlyRate.signum() == 0) return money(capital.divide(BigDecimal.valueOf(months), MC));
  BigDecimal accumulatedFactor = BigDecimal.ONE.add(monthlyRate).pow(months, MC);
  BigDecimal numerator = monthlyRate.multiply(accumulatedFactor, MC);
  BigDecimal denominator = accumulatedFactor.subtract(BigDecimal.ONE);
  return money(capital.multiply(numerator, MC).divide(denominator, MC));
}
```

Con P_g=166,07, TEM=0,02 y n=3 se obtiene una cuota base redondeada de S/ 57,59. El cálculo de esta cuota corresponde al apartado 4.4; el ajuste de la última no se fuerza en la fórmula de C, sino al generar el cronograma. El plazo se valida tanto como entero positivo en el calculador como frente al máximo crediticio en el coordinador.

#### Generación del cronograma y ajuste final

FrenchAmortizationCalculator.schedule calcula por periodo el interés I_k, la amortización A_k y el saldo S_k a partir de S_(k−1). Las fechas se obtienen a partir del mes de fin de gracia más el número de cuota y del día de pago pactado; la primera vence un mes después del periodo cero. Los periodos financieros son de treinta días, aunque febrero y los demás meses tengan diferente duración natural.

I_k = redondear(S_(k−1)·TEM,2); A_k = C−I_k; S_k = S_(k−1)−A_k

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`. Método: `schedule`.

**Listado 6.14. Cronograma francés con amortización de todo el saldo final**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`. Método: `schedule`.

```java
public List<Row> schedule(
    BigDecimal capital, BigDecimal monthlyRate, int months, LocalDate graceEnd, int paymentDay) {
  BigDecimal fixedInstallment = installment(capital, monthlyRate, months), balance = capital;
  List<Row> rows = new ArrayList<>();
  for (int number = 1; number <= months; number++) {
    BigDecimal interest = money(balance.multiply(monthlyRate, MC));
    BigDecimal amortization =
        number == months ? balance : fixedInstallment.subtract(interest).min(balance);
    if (amortization.signum() < 0)
      throw new IllegalArgumentException("Cuota insuficiente para amortizar");
    BigDecimal closing = money(balance.subtract(amortization));
    LocalDate dueDate = day(YearMonth.from(graceEnd).plusMonths(number), paymentDay);
    rows.add(
        new Row(
            number,
            dueDate,
            balance,
            interest,
            amortization,
            amortization.add(interest),
            closing));
    balance = closing;
  }
  return List.copyOf(rows);
}
```

El interés se redondea cada periodo; en cuotas intermedias, la amortización es la cuota base menos interés, limitada al saldo. En la última, la amortización se sustituye por todo el saldo pendiente y la cuota se calcula como amortización más interés. Así se evita dejar residuos por redondeo. El ejemplo produce amortizaciones 54,27; 55,35; 56,45, con cuotas 57,59; 57,59; 57,58 y saldo final cero. Sus fechas son 25/11/2026, 25/12/2026 y 25/01/2027. El procedimiento corresponde a los apartados 4.4 y 4.7.

#### Interés compensatorio para pago a fin de mes

CompensatoryInterestCalculator.calculate calcula el compensatorio de una compra de pago único usando la tasa equivalente para los días comerciales financiados. P es el principal y d la diferencia entre compra y pago del ciclo. La modalidad genera una obligación por P+I_c; no genera n cuotas francesas ni capitaliza el interés como principal de esa cuenta.

I_c = redondear(P·[(1+TEA)^(d/360)−1],2)

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java`. Método: `calculate`.

**Listado 6.15. Compensatorio de la obligación de pago único**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java`. Método: `calculate`.

```java
public BigDecimal calculate(BigDecimal principal, Rate rate, int days) {
  return money(principal.multiply(new InterestRateConverter().effectiveRate(rate, days), MC));
}
```

El convertidor admite tasa nominal o efectiva y devuelve una tasa decimal; el calculador la multiplica por el capital y aplica money. Para S/ 164,00 durante 19 días, con la tasa del ejemplo, el interés es S/ 2,07 y el pago único sería S/ 166,07. Días cero o tasa cero generan interés cero. La modalidad se coordina en FinancialCalculationService y corresponde al apartado 4.5.

#### Intereses moratorios por obligación vencida

LateInterestCalculator.calculate recibe el importe de una obligación, su vencimiento, el pago real y la tasa moratoria histórica. M es la obligación vencida, que incluye el capital y compensatorio de esa cuota, conforme al enunciado académico. d_m es la diferencia comercial no negativa. La equivalencia se aplica a una tasa nominal o efectiva mediante el mismo convertidor.

d_m = max(0, días30/360(vencimiento,pago))

I_m = redondear(M·[(1+TEA_m)^(d_m/360)−1],2)

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java`. Método: `calculate`.

**Listado 6.16. Mora con días no negativos y tasa equivalente histórica**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java`. Método: `calculate`.

```java
public BigDecimal calculate(
    BigDecimal overdueAmount, LocalDate dueDate, LocalDate paymentDate, Rate penaltyRate) {
  int lateDays = Math.max(0, new CommercialDayCalculator().between(dueDate, paymentDate));
  return money(
      overdueAmount.multiply(
          new InterestRateConverter().effectiveRate(penaltyRate, lateDays), MC));
}
```

PaymentService.penalty obtiene la tasa de SalesService.snapshot de la compra vinculada. Si la obligación ya está pagada devuelve cero; quote selecciona solo obligaciones exigibles. Con M=57,59, vencimiento 25/11/2026 y pago 06/12/2026, d_m=11 y la TEA moratoria de prueba de 35 % producen I_m=0,53. Las cuotas del 25/12 y 25/01 no generan mora al 06/12. La tasa utilizada es un dato académico y no una tasa normativa certificada. El algoritmo corresponde al apartado 4.6.

#### Prelación e imputación de pagos

PaymentAllocationCalculator.allocate exige que recibido coincida con mora más compensatorio más capital y rechaza conceptos negativos. R representa el recibido; M, la mora; I, el compensatorio; y A, la amortización. Como el flujo ordinario es de cancelación completa, cada concepto se cubre íntegramente; la prelación permanece explícita mediante las restas sucesivas.

R = M + I + A; remanente = ((R−M)−I)−A = 0

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java`. Método: `allocate`.

**Listado 6.17. Validación del recibido y orden de imputación**

Archivo: `backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java`. Método: `allocate`.

```java
public Allocation allocate(
    BigDecimal received, BigDecimal penalty, BigDecimal interest, BigDecimal principal) {
  if (penalty.signum() < 0
      || interest.signum() < 0
      || principal.signum() < 0
      || received.compareTo(penalty.add(interest).add(principal)) != 0)
    throw new IllegalArgumentException("Pago exacto requerido; no se permiten pagos parciales");
  BigDecimal remaining = received.subtract(penalty);
  remaining = remaining.subtract(interest);
  remaining = remaining.subtract(principal);
  return new Allocation(penalty, interest, principal, remaining);
}
```

En el caso documentado, 58,12 se distribuye como 0,53 de mora, 3,32 de compensatorio y 54,27 de capital. Un recibido de 58,00 se rechaza. PaymentService guarda el desglose por obligación y disminuye el capital utilizado en 54,27, no en 58,12. La diferencia entre pago parcial exigible y prepago se mantiene como limitación explícita del alcance. El procedimiento corresponde al apartado 4.8.

#### Validación del límite de crédito y base financiada

Esta validación pertenece a SalesService.prepare y no a un calculador matemático puro. L es el límite; U el capital utilizado actual; y P_c el capital que consume la nueva compra, equivalente a P_g en cuotas y P en pago único. La política exige U+P_c≤L; por ello la gracia capitalizada también consume línea. Los intereses futuros y la mora se presentan por separado y no aumentan U.

Disponible = L−U; admitir compra si U+P_c ≤ L

Archivo: `backend/src/main/java/pe/fiadoya/sales/application/SalesService.java`. Método: `prepare`.

**Listado 6.18. Comparación del capital de la operación contra la línea**

Archivo: `backend/src/main/java/pe/fiadoya/sales/application/SalesService.java`. Método: `prepare`.

```java
Schedule schedule =
    FinanceEngine.simulate(
        FinanceEngine.money(principal), clock.now(), terms, input.mode(), input.months());
if (account.used.add(schedule.capitalized()).compareTo(terms.creditLimit()) > 0)
  throw new IllegalArgumentException("La compra y su gracia exceden el crédito disponible");
```

Archivo: `backend/src/main/java/pe/fiadoya/shared/infrastructure/Data.java`. Método: `lock`.

**Listado 6.19. Bloqueo y refresco de la cuenta**

Archivo: `backend/src/main/java/pe/fiadoya/shared/infrastructure/Data.java`. Método: `lock`.

```java
public <T> T lock(Class<T> type, Long id) {
  T e = entityManager.find(type, id, LockModeType.PESSIMISTIC_WRITE);
  if (e == null) throw new NoSuchElementException("Recurso no encontrado");
  // Authorization can have loaded this entity before the lock. Refresh after acquiring
  // it so access concurrent transaction never validates against the old credit balance.
  entityManager.refresh(e, LockModeType.PESSIMISTIC_WRITE);
  return e;
}
```

La línea se comprueba después de obtener las condiciones y de calcular la gracia, y el registro real se ejecuta con la cuenta bloqueada y refrescada. Para L=200,00 y U=0, una compra capitalizada de 166,07 puede admitirse; una segunda simultánea no puede elevar el uso a 332,14. La operación de prueba concurrente acepta una y rechaza la otra. FinancingPolicy.unitPrincipal centraliza el precio contado y los ítems conservan ambos precios históricos. Esta regla amplía el pseudocódigo consolidado del apartado 4.8 con validaciones transaccionales que no se deben ocultar en la interfaz.

#### Coordinación y rendimiento contractual complementario

FinancialCalculationService.calculate valida capital y plazo, determina ciclo y gracia, convierte la tasa a TEM y selecciona francés o pago único; devuelve un Schedule autocontenido con TEA, TEM, TED y filas. FinanceEngine.simulate actúa únicamente como fachada. El método no registra una compra ni libera línea: esas responsabilidades pertenecen a servicios de aplicación.

Como indicador complementario del curso, EffectiveYieldCalculator.annualYield, en backend/src/main/java/pe/fiadoya/reporting/domain/EffectiveYieldCalculator.java, resuelve por bisección la tasa anual que iguala el desembolso con las cuotas fechadas. Expande el intervalo antes de iterar para no limitar artificialmente rendimientos elevados. P es el principal, F_k cada cuota y d_k los días comerciales desde la compra. El indicador excluye costos y mora y no representa la rentabilidad global del comercio. No se infieren utilidades sin datos de costos.

−P + Σ[F_k/(1+r)^(d_k/360)] = 0

### 6.3.6 Flujo de ejecución de una compra a crédito

El recorrido comienza en PointOfSaleComponent.simulate, que envía la selección a POST /api/stores/{storeId}/sales/simulate. El servidor devuelve gracia, tasas equivalentes y cronograma; esa respuesta permite revisar los términos antes de registrar. Al confirmar, PointOfSaleComponent.confirm llama a ApiService.post sobre /sales con la misma selección y una clave generada mediante crypto.randomUUID. Los precios enviados por una interfaz no se aceptan como autoridad: SalesService vuelve a obtenerlos desde products.

SalesController.purchase valida el DTO y delega a SalesService.purchase. El servicio verifica acceso, bloquea y refresca la cuenta y consulta una operación previa con la misma clave. prepare obtiene la versión crediticia vigente, valida cliente y productos activos, pertenencia, monedas y modalidad, calcula los subtotales según FinancingPolicy e invoca FinanceEngine.simulate, que delega a FinancialCalculationService. Este coordinador enlaza BillingCycleCalculator, GracePeriodCalculator, InterestRateConverter y el calculador correspondiente a la modalidad.

Luego se comparan capital utilizado y límite, y se verifican los límites de tasas configurados por moneda y vigencia. La transacción guarda purchases con terms_json, purchase_items y payment_obligations; incrementa credit_accounts.used por el capital de la operación y registra audit_logs. Data materializa las inserciones y el seguimiento de entidades de JPA produce la actualización del saldo. La confirmación transaccional precede a la respuesta de compra con ID. El componente limpia la selección y actualiza los datos visibles. Simular por sí solo no inserta una compra.

Nota. Elaboración propia. Se omiten detalles de transporte repetidos; la autorización y el recálculo del servidor preceden al registro financiero.

**Figura 6.12. Secuencia de confirmación y persistencia de una compra**

![Secuencia de confirmación y persistencia de una compra](../diagramas/capitulo6/secuencia-compra.png)

Nota. Elaboración propia. Se omiten detalles de transporte repetidos; la autorización y el recálculo del servidor preceden al registro financiero.

### 6.3.7 Flujo de ejecución de una liquidación y pago

AccountComponent.load obtiene la cuenta y GET /api/stores/{storeId}/accounts/{id}/quote. PaymentService.quote selecciona todas las obligaciones no pagadas con due_date menor o igual a la fecha operativa, ordenadas por vencimiento e ID. Para cada una, penalty recupera la compra, reconstruye sus condiciones históricas y aplica LateInterestCalculator. La respuesta separa mora, compensatorio, capital y total; no incluye mora de cuotas futuras.

Cuando el administrador confirma la recepción, AccountComponent.pay envía accountId, received y method a POST /payments, con su Idempotency-Key. PaymentController valida el DTO. PaymentService.pay comprueba autorización, obtiene el bloqueo y refresca la cuenta; si la clave ya existe, compara el hash antes de retornar la operación anterior. Para una nueva solicitud, vuelve a ejecutar quote bajo la transacción y exige que el importe recibido coincida exactamente con la liquidación. No se acepta ciegamente una cotización anterior del navegador.

PaymentAllocationCalculator valida la suma y realiza la imputación en orden mora, compensatorio y capital. El servicio inserta payments y una payment_allocations por obligación, marca paid=true y disminuye account.used únicamente por capital amortizado; una comprobación impide saldo negativo. El pago conserva fecha, medio, responsable y saldo posterior. Finalmente, se agrega auditoría y se confirma la transacción. La respuesta informa el ID de pago y el capital pendiente y la interfaz vuelve a consultar la cuenta.

En el flujo académico no se permiten pagos parciales de lo exigible ni excedentes. Una operación sin obligaciones exigibles se rechaza con un mensaje que diferencia el prepago como procedimiento distinto. Esta restricción de implementación no se presenta como una interpretación integral de los derechos legales del consumidor.

Nota. Elaboración propia. El importe se recalcula después de bloquear la cuenta. La cotización no cancela obligaciones; el pago confirmado sí las modifica.

**Figura 6.13. Secuencia de liquidación, recepción y actualización del saldo**

![Secuencia de liquidación, recepción y actualización del saldo](../diagramas/capitulo6/secuencia-pago.png)

Nota. Elaboración propia. El importe se recalcula después de bloquear la cuenta. La cotización no cancela obligaciones; el pago confirmado sí las modifica.

### 6.3.8 Documentación de la API

Springdoc OpenAPI 2.8.14 genera la especificación de los controladores en /v3/api-docs y Swagger UI en /swagger-ui/index.html. El proxy reenvía ambas rutas a la API. La documentación permite inspeccionar estructuras y operaciones, pero no elimina las comprobaciones de sesión, CSRF, membresía ni titularidad. Las operaciones de escritura siguen requiriendo la autenticación y las cabeceras configuradas; no se añadió una personalización específica de Swagger para automatizar todo el intercambio de CSRF.

La tabla utiliza P para administrador de plataforma, A para administrador con membresía en la tienda y C para titular de la cuenta. Las expresiones P/A no autorizan a cualquier administrador de otra tienda. Las rutas se presentan completas, con parámetros entre llaves, tal como se exponen en los controladores.

**Tabla 6.15. Endpoints principales expuestos por la implementación**

Método HTTP | Endpoint | Descripción | Rol autorizado
--- | --- | --- | ---
GET | /api/auth/csrf | Obtiene token CSRF | Público
POST | /api/auth/register | Registra un usuario CUSTOMER | Público; CSRF requerido
POST | /api/auth/login | Inicia sesión y emite cookie | Público; CSRF requerido
GET | /api/auth/me | Identidad y membresías propias | Autenticado
POST | /api/auth/logout | Revoca sesiones del usuario | Autenticado; CSRF
GET / POST | /api/stores | Lista accesos / crea comercio | Autenticado / P
POST | /api/stores/{storeId}/admins/{userId} | Asigna administrador | P
GET | /api/stores/{storeId}/customers | Lista clientes según alcance | P / A; C solo el propio
POST / PUT | /api/stores/{storeId}/customers; /api/stores/{storeId}/customers/{id} | Crea o modifica cliente y condiciones | P / A
GET / POST / PUT | /api/stores/{storeId}/products; /api/stores/{storeId}/products/{id} | Consulta y mantenimiento de catálogo | Lectura autorizada; escritura P / A
POST | /api/stores/{storeId}/sales/simulate | Calcula simulación sin registrar | P / A
POST | /api/stores/{storeId}/sales | Registra compra con Idempotency-Key | P / A
GET | /api/stores/{storeId}/purchases/{id} | Compra, condiciones, ítems y cronograma | P / A / C titular
GET | /api/stores/{storeId}/accounts/{id} | Cuenta, obligaciones y movimientos | P / A / C titular
GET | /api/stores/{storeId}/accounts/{id}/quote | Liquidación de lo exigible | P / A / C titular
POST | /api/stores/{storeId}/payments | Registra pago con Idempotency-Key | P / A
GET | /api/stores/{storeId}/accounts/{id}/export.csv | Exporta obligaciones | P / A / C titular
POST | /api/stores/{storeId}/cycles/close | Genera cierres pendientes | P / A
GET | /api/stores/{storeId}/purchases/{id}/yield | Rendimiento contractual y flujos | P / A / C titular
GET | /v3/api-docs; /swagger-ui/index.html | Especificación y documentación visual | Público según SecurityConfig

Nota. Captura real del aplicativo. Recorte superior de docs/evidencias/14-swagger.png. La tabla precedente conserva los endpoints en texto editable.

**Figura 6.14. Swagger UI obtenido del aplicativo ejecutado**

![Swagger UI obtenido del aplicativo ejecutado](../evidencias/informe-swagger-recorte.png)

Nota. Captura real del aplicativo. Recorte superior de docs/evidencias/14-swagger.png. La tabla precedente conserva los endpoints en texto editable.

### 6.3.9 Trazabilidad entre el informe y el código fuente

La matriz vincula los apartados del pseudocódigo corregido con los archivos y métodos implementados. Las rutas se expresan respecto de la raíz del repositorio y se verificaron contra archivos existentes. La clase financiera permite explicar la fórmula sin recorrer controladores; SalesService y Data deben consultarse cuando la pregunta se refiera a registro, autorización o concurrencia. La guía complementaria detalla ejemplos y comandos de ejecución individual, sin incorporar aquí una sección 6.5.

La correspondencia entre variables, fórmulas, persistencia y resultados sustenta el análisis del instrumento financiero solicitado por la rúbrica ABET. La separación del cálculo, la autorización y las transacciones aporta evidencia de aplicación de conocimientos matemáticos y de ingeniería para ICACIT. Esta correspondencia no asigna un puntaje ni sustituye la evaluación individual; no se inventan mediciones de costos, esfuerzo o participación (Universidad Peruana de Ciencias Aplicadas, s. f.-a, s. f.-b).

**Tabla 6.16. Localización de los algoritmos para la sustentación**

Apartado del informe | Algoritmo | Archivo fuente | Clase y método | Archivo de prueba
--- | --- | --- | --- | ---
4.1 | Conversión nominal y efectiva | backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java | InterestRateConverter.effectiveRate | backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java
4.2 | Días comerciales | backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java | CommercialDayCalculator.between; normalizedDay | backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java
4.2 | Corte y fecha de pago | backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java | BillingCycleCalculator.calculate | backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java
4.3 | Gracia y capitalización | backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java | GracePeriodCalculator.calculate | backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java
4.4 | Cuota francesa | backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java | FrenchAmortizationCalculator.installment | backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java
4.4 / 4.7 | Cronograma y ajuste final | backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java | FrenchAmortizationCalculator.schedule | backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java

**Tabla 6.16 (continuación). Localización de los algoritmos para la sustentación**

Apartado del informe | Algoritmo | Archivo fuente | Clase y método | Archivo de prueba
--- | --- | --- | --- | ---
4.5 | Compensatorio de pago único | backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java | CompensatoryInterestCalculator.calculate | backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java
4.6 | Interés moratorio | backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java | LateInterestCalculator.calculate | backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java
4.8 | Prelación de pagos | backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java | PaymentAllocationCalculator.allocate | backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java
4.8 | Coordinación financiera | backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java | FinancialCalculationService.calculate | backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java
4.8 | Límite y concurrencia | backend/src/main/java/pe/fiadoya/sales/application/SalesService.java; backend/src/main/java/pe/fiadoya/shared/infrastructure/Data.java | SalesService.prepare / purchase; Data.lock | backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java

#### Referencias del capítulo

Angular. (s. f.). *Anatomy of components*. Recuperado el 24 de noviembre de 2026, de https://angular.dev/guide/components

C4 model. (s. f.). *Diagrams*. Recuperado el 24 de noviembre de 2026, de https://c4model.com/diagrams

Grupo 4. (2026). *FiadoYa* [Informe parcial del curso SI642, Universidad Peruana de Ciencias Aplicadas]. Documento académico interno, archivo Plantilla Finanzas.docx (3).pdf.

Instrucciones para la exposición del trabajo final de la semana 15. (s. f.). [Documento del curso SI642, archivo Instrucciones_presentacion_final_Semana_15.pdf].

Oracle. (s. f.). *InnoDB transaction model*. MySQL 8.4 Reference Manual. Recuperado el 24 de noviembre de 2026, de https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html

Retroalimentación al Grupo 4 de la sección 7658. (s. f.). [Documento de evaluación del curso SI642, archivo Grupo_4_7658 (1).pdf].

Spring. (s. f.). *OAuth 2.0 Resource Server JWT*. Spring Security. Recuperado el 24 de noviembre de 2026, de https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html

Universidad Peruana de Ciencias Aplicadas. (2026). *Enunciado del trabajo final del curso SI642 Finanzas e Ingeniería Económica, ciclo 2026-20* [Documento del curso].

Universidad Peruana de Ciencias Aplicadas. (s. f.-a). *Rúbrica de evaluación final ABET del curso SI642* [Matriz de evaluación académica interna].

Universidad Peruana de Ciencias Aplicadas. (s. f.-b). *Rúbrica de evaluación final ICACIT del curso SI642* [Matriz de evaluación académica interna].

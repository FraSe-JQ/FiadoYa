# FiadoYa — Documentación consolidada del producto desarrollado

Este documento reúne íntegramente los Markdown del producto, su arquitectura, implementación, operación y sustentación. Incluye el capítulo técnico completo y los documentos de apoyo. Las síntesis y las guías se conservan porque cumplen funciones diferentes; sus contenidos comunes pueden aparecer en más de una sección.

## Cómo consultar el consolidado

El índice permite saltar a cada documento integrado. El apartado «Descripción técnica integral» contiene la exposición más detallada de conectividad, base de datos y código. Las observaciones del primer hito explican las diferencias entre el diseño inicial y el sistema implementado. Los resultados y versiones corresponden a las verificaciones documentadas el 24 de noviembre de 2026; no representan una nueva ejecución de pruebas ni una comprobación actual del túnel.

Los diagramas Mermaid incluidos a continuación y las secuencias se pueden editar en este mismo archivo. Las figuras académicas PNG/SVG y las capturas reales conservan enlaces relativos al repositorio: para visualizar esas imágenes se debe mantener la carpeta `docs/` junto al archivo. Las arquitecturas y los detalles técnicos también están expresados en texto y Mermaid.

## Panorama del producto

FiadoYa administra crédito comercial multitienda para pequeños establecimientos. Integra registro y autenticación, gestión de comercios, membresías, clientes y catálogo, condiciones crediticias versionadas, venta multiproducto, simulación, cronogramas, pagos, consulta de cuentas, cierres, reportes, rendimiento contractual, CSV, auditoría y soporte almacenado. El administrador de plataforma gestiona la configuración global; el administrador de comercio opera sus tiendas; el cliente consulta sus propias cuentas.

La presentación se ejecuta en Angular 21; Nginx entrega la aplicación y reenvía las solicitudes; Spring Boot sobre Java 21 aplica autorización, transacciones y cálculos; MySQL 8.4.7 conserva las operaciones. El backend es un monolito modular. Los calculadores financieros utilizan BigDecimal y permanecen separados de HTTP y de JPA. Las compras conservan las condiciones pactadas en `terms_json`.

El entorno ejecutado es Docker Desktop local, con acceso temporal mediante Cloudflare Tunnel documentado durante la demostración. La VM Ubuntu es una alternativa preparada. El único puerto publicado por Compose es `127.0.0.1:4200`; el backend y MySQL se comunican por redes internas. No se incluyen inventarios, impuestos, facturación electrónica, cobros bancarios ni integraciones con RENIEC/SUNAT. El flujo de pago liquida exactamente todas las obligaciones exigibles; el prepago es una funcionalidad distinta pendiente.

## Arquitecturas editables dentro del Markdown

### Vista general y contenedores

```mermaid
flowchart LR
  U["Plataforma / administrador de comercio / cliente"] --> B["Navegador: Angular 21"]
  B -->|"REST / JSON; cookies y CSRF"| N["Nginx: estáticos y proxy inverso"]
  N -->|"HTML, CSS y JavaScript"| B
  N -->|"HTTP: red web"| A["API Spring Boot / Java 21"]
  A --> S["Servicios de aplicación y autorización"]
  S --> F["Motor financiero puro / BigDecimal"]
  S --> D["Data / EntityManager / Model"]
  D -->|"JDBC / JPA"| M[("MySQL 8.4.7 / InnoDB")]
  M --- V["Volumen mysql_data"]
```

Angular se ejecuta en el navegador. Nginx, la API y MySQL se ejecutan como servicios de Compose. Los contenedores lógicos de una vista C4 y los contenedores Docker son conceptos diferentes. No existe acceso directo del navegador a MySQL.

### Despliegue local y acceso temporal documentado

```mermaid
flowchart TB
  E["Navegador externo"] -->|HTTPS| CF["Cloudflare: acceso temporal de demostración"]
  CF --> T["cloudflared en el anfitrión"]
  L["Navegador local"] -->|"http://localhost:4200"| P
  T -->|"HTTP localhost:4200"| P
  subgraph HOST["Equipo Windows / Docker Desktop: entorno ejecutado"]
    P["127.0.0.1:4200 → frontend Nginx :80"]
    P -->|"Red web"| API["backend :8080; sin puerto publicado"]
    API -->|"Red database interna"| DB[("mysql :3306; sin puerto publicado")]
    DB --- VOL["mysql_data persistente"]
  end
```

El diagrama describe la configuración documentada; no garantiza que una URL temporal siga disponible. La alternativa de VM Ubuntu se desarrolla en la guía de despliegue, sin presentarla como infraestructura aprovisionada.

### Organización lógica del código

```mermaid
flowchart TB
  APP["AppComponent: sesión, comercio y vista"] --> UI["Auth / PointOfSale / Account / Yield"]
  UI --> SH["Editor / Field / definiciones de formularios"]
  UI --> HTTP["ApiService / HttpClient"]
  HTTP --> CTRL["Controladores REST por contexto"]
  CTRL --> IAM["SecurityConfig / Access: sesión, rol y pertenencia"]
  CTRL --> AS["SalesService / PaymentService / CreditService / CycleService"]
  AS --> FIN["FinancialCalculationService y calculadores puros"]
  AS --> DATA["Data / entidades de Model"]
  IAM --> DATA
  DATA --> MYSQL[("MySQL")]
```

La navegación del frontend utiliza `page` y `navigate`, sin rutas Angular configuradas. Los mantenimientos sencillos incluyen transacciones en controladores; ventas y pagos disponen de servicios de aplicación. No se presupone una arquitectura hexagonal completa ni repositorios JpaRepository por entidad.

### Modelo entidad-relación completo

```mermaid
erDiagram
  audit_logs {
    bigint id PK
    bigint actor_id FK
    bigint store_id FK
    varchar_255_ action
    varchar_255_ resource
    datetime_6_ occurred_at
  }
  auth_sessions {
    bigint id PK
    bigint user_id FK
    varchar_255_ token_id UK
    datetime_6_ expires_at
    bit_1_ revoked
  }
  billing_cycles {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    datetime_6_ cutoff
    datetime_6_ generated_at
    longtext snapshot_json
  }
  credit_accounts {
    bigint id PK
    bigint store_id FK
    bigint customer_id UK
    varchar_255_ currency
    decimal_24_10_ used
  }
  credit_terms {
    bigint id PK
    bigint account_id FK
    varchar_255_ currency
    decimal_24_10_ credit_limit
    int max_months
    int cutoff_day
    time_6_ cutoff_time
    int payment_day
    decimal_24_10_ compensatory_percent
    varchar_255_ compensatory_type
    int compensatory_period
    int compensatory_capitalization
    decimal_24_10_ penalty_percent
    varchar_255_ penalty_type
    int penalty_period
    int penalty_capitalization
    datetime_6_ created_at
  }
  customers {
    bigint id PK
    bigint store_id FK
    bigint user_id FK
    varchar_255_ document_type
    varchar_255_ document_number
    varchar_255_ first_name
    varchar_255_ last_name
    varchar_255_ email
    varchar_255_ phone
    varchar_255_ address
    bit_1_ consent
    bit_1_ active
  }
  flyway_schema_history {
    int installed_rank PK
    varchar_50_ version
    varchar_200_ description
    varchar_20_ type
    varchar_1000_ script
    int checksum
    varchar_100_ installed_by
    timestamp installed_on
    int execution_time
    tinyint_1_ success
  }
  help_articles {
    bigint id PK
    varchar_255_ title
    longtext content
  }
  interest_rate_limits {
    bigint id PK
    varchar_255_ currency
    varchar_255_ kind
    decimal_24_10_ max_tea_percent
    date valid_from
    date valid_until
    varchar_255_ source
  }
  payment_allocations {
    bigint id PK
    bigint payment_id FK
    bigint obligation_id UK
    decimal_24_10_ penalty
    decimal_24_10_ interest
    decimal_24_10_ principal
  }
  payment_obligations {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint purchase_id FK
    int number
    date due_date
    decimal_24_10_ opening
    decimal_24_10_ interest
    decimal_24_10_ principal
    decimal_24_10_ amount
    decimal_24_10_ closing
    bit_1_ paid
  }
  payments {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint actor_id FK
    varchar_255_ request_key
    varchar_255_ request_hash
    date paid_at
    decimal_24_10_ received
    decimal_24_10_ penalty
    decimal_24_10_ interest
    decimal_24_10_ principal
    decimal_24_10_ remaining_capital
    varchar_255_ method
  }
  products {
    bigint id PK
    bigint store_id FK
    varchar_255_ code
    varchar_255_ name
    varchar_255_ description
    varchar_255_ supplier
    varchar_255_ brand
    varchar_255_ unit
    varchar_1000_ image_url
    decimal_24_10_ cash_price
    decimal_24_10_ credit_price
    varchar_255_ currency
    varchar_255_ mode
    bit_1_ active
  }
  purchase_items {
    bigint id PK
    bigint purchase_id FK
    bigint product_id FK
    varchar_255_ product_name
    decimal_24_10_ quantity
    decimal_24_10_ cash_price
    decimal_24_10_ credit_price
    decimal_24_10_ unit_price
    decimal_24_10_ subtotal
  }
  purchases {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint actor_id FK
    varchar_255_ request_key
    varchar_255_ request_hash
    datetime_6_ purchased_at
    varchar_255_ mode
    int months
    varchar_255_ currency
    decimal_24_10_ financed
    decimal_24_10_ capitalized
    decimal_24_10_ grace_interest
    datetime_6_ cutoff
    date period_zero
    longtext terms_json
  }
  store_memberships {
    bigint id PK
    bigint store_id FK
    bigint user_id FK
  }
  stores {
    bigint id PK
    varchar_255_ name
    varchar_255_ business_type
    varchar_255_ address
    varchar_255_ phone
    bit_1_ active
  }
  support_tickets {
    bigint id PK
    bigint user_id FK
    varchar_255_ subject
    longtext message
    datetime_6_ created_at
  }
  users {
    bigint id PK
    varchar_255_ email UK
    varchar_255_ password_hash
    varchar_255_ name
    varchar_255_ role
    bit_1_ active
  }
  users |o--o{ audit_logs : actor_id
  stores |o--o{ audit_logs : store_id
  users |o--o{ auth_sessions : user_id
  credit_accounts |o--o{ billing_cycles : account_id
  stores |o--o{ billing_cycles : store_id
  customers |o--o| credit_accounts : customer_id
  stores |o--o{ credit_accounts : store_id
  credit_accounts |o--o{ credit_terms : account_id
  stores |o--o{ customers : store_id
  users |o--o{ customers : user_id
  payment_obligations |o--o| payment_allocations : obligation_id
  payments |o--o{ payment_allocations : payment_id
  credit_accounts |o--o{ payment_obligations : account_id
  purchases |o--o{ payment_obligations : purchase_id
  stores |o--o{ payment_obligations : store_id
  credit_accounts ||--o{ payments : account_id
  users |o--o{ payments : actor_id
  stores ||--o{ payments : store_id
  stores |o--o{ products : store_id
  products |o--o{ purchase_items : product_id
  purchases |o--o{ purchase_items : purchase_id
  credit_accounts ||--o{ purchases : account_id
  users |o--o{ purchases : actor_id
  stores ||--o{ purchases : store_id
  stores |o--o{ store_memberships : store_id
  users |o--o{ store_memberships : user_id
  users |o--o{ support_tickets : user_id
```

Las relaciones de esta exportación deben interpretarse junto con la columna «Permite NULL» del diccionario y las precisiones de integridad del capítulo técnico; las multiplicidades máximas no convierten todas las FK en obligatorias.

### Secuencia de autenticación

```mermaid
sequenceDiagram
 participant P0 as Navegador Angular
 participant P1 as API / Security
 participant P2 as AuthController
 participant P3 as Data / JPA
 participant P4 as MySQL
 P0->>P1: GET /api/auth/csrf
 P1->>P0: Token CSRF y cookie XSRF-TOKEN
 P0->>P2: POST /auth/login + CSRF
 P2->>P3: Buscar usuario por correo
 P3->>P4: SELECT users
 P4->>P3: Fila de usuario
 P3->>P2: Usuario y hash almacenado
 P2->>P3: Registrar sesión tras BCrypt.matches
 P3->>P4: INSERT auth_sessions / audit_logs
 P2->>P0: JWT en cookie HttpOnly; expira en 1 hora
 P0->>P1: GET /auth/me + cookie
 P1->>P3: Validar token, sesión activa y usuario
 P1->>P0: Identidad y tiendas administradas
```

### Secuencia de compra

```mermaid
sequenceDiagram
 participant P0 as PointOfSale ApiService
 participant P1 as SalesController
 participant P2 as SalesService
 participant P3 as Motor financiero
 participant P4 as Data / MySQL
 P0->>P1: POST /stores/{storeId}/sales + clave
 P1->>P2: purchase(storeId, sale, key)
 P2->>P4: Autorizar, bloquear y refrescar cuenta
 P2->>P4: Comprobar clave y condiciones vigentes
 P2->>P2: Validar productos, moneda y modalidad
 P2->>P3: calculate(P, fecha, terms, mode, n)
 P3->>P2: Gracia, capital y cronograma
 P2->>P2: Comprobar límite de crédito y tasas
 P2->>P4: Guardar compra y condiciones históricas
 P2->>P4: Guardar ítems y obligaciones
 P2->>P4: Actualizar usado y auditoría; COMMIT
 P1->>P0: Compra registrada con ID
```

### Secuencia de liquidación y pago

```mermaid
sequenceDiagram
 participant P0 as AccountComponent ApiService
 participant P1 as PaymentController
 participant P2 as PaymentService
 participant P3 as Calculadores
 participant P4 as Data / MySQL
 P0->>P1: GET /accounts/{id}/quote
 P1->>P2: quote(storeId, accountId)
 P2->>P4: Leer obligaciones exigibles e historia
 P2->>P3: Mora por obligación vencida
 P1->>P0: Liquidación: mora + interés + capital
 P0->>P1: POST /payments + clave y recepción
 P1->>P2: pay(storeId, input, key)
 P2->>P4: Autorizar, bloquear y refrescar cuenta
 P2->>P2: Recalcular deuda y exigir importe exacto
 P2->>P3: allocate(recibido, mora, interés, capital)
 P2->>P4: Pago, asignaciones y obligaciones pagadas
 P2->>P4: Reducir usado; auditoría y COMMIT
 P1->>P0: ID de pago y capital pendiente
```

## Índice de documentación integrada

1. [Definición del producto](#fuente-01)
2. [Producto, instalación y acceso](#fuente-02)
3. [Requerimientos funcionales y restricciones](#fuente-03)
4. [Manual de usuario](#fuente-04)
5. [Diseño de la interfaz](#fuente-05)
6. [Arquitectura implementada](#fuente-06)
7. [Descripción técnica integral: conectividad, base de datos y código](#fuente-07)
8. [Diccionario completo de la base de datos](#fuente-08)
9. [Modelo financiero](#fuente-09)
10. [Pseudocódigo financiero](#fuente-10)
11. [Recorridos completos de compra y pago](#fuente-11)
12. [Decisiones técnicas y diferencias con el primer hito](#fuente-12)
13. [Matriz de trazabilidad de requisitos](#fuente-13)
14. [Guía de sustentación del código](#fuente-14)
15. [Guía detallada de sustentación de algoritmos](#fuente-15)
16. [Guía de demostración](#fuente-16)
17. [Operación y despliegue](#fuente-17)
18. [Organización de infraestructura](#fuente-18)
19. [Plan de pruebas](#fuente-19)
20. [Organización de pruebas](#fuente-20)
21. [Resultados de pruebas ejecutadas](#fuente-21)
22. [Disponibilidad y pendientes de evidencias](#fuente-22)
23. [Observaciones para actualizar el primer hito](#fuente-23)
24. [Síntesis de conectividad](#fuente-24)
25. [Síntesis de base de datos](#fuente-25)
26. [Síntesis de código fuente](#fuente-26)
27. [Estado del desarrollo y limitaciones](#fuente-27)
28. [Registro de apoyo de inteligencia artificial](#fuente-28)

---

<a id="fuente-01"></a>

## 1. Definición del producto

Documento integrado: `PRODUCT.md`.

### Product
<!-- impeccable:product-schema 1 -->
#### Platform
web
#### Users
Administradores de pequeños comercios peruanos, administrador de plataforma y clientes con acceso a sus propias cuentas.
#### Product Purpose
Administrar crédito comercial multitienda con cálculos verificables y persistencia real, para SI642, UPC, Grupo 4, 2026-20.
#### Operating Context
Registro de clientes y productos, venta, simulación, cronograma, consulta de deuda y liquidación completa. Demostración académica local.
#### Capabilities and Constraints
Angular 21, Java 21, Spring Boot, MySQL 8.4. Sin inventarios, impuestos ni facturación electrónica. Base 30/360, BigDecimal, ayuda por campo, aislamiento por establecimiento.
#### Brand Commitments
Nombre FiadoYa; paleta azul #1E3A8A, verde #059669, fondo #F8FAFC; Inter o Roboto; interfaz sobria, responsive, sin animaciones innecesarias.
#### Evidence on Hand
Seis documentos en reference/. No existen canales reales de soporte proporcionados.
#### Product Principles
Conservar historia financiera. Autorizar en servidor. Explicar cada dato. Mostrar capital e intereses por separado.

---

<a id="fuente-02"></a>

## 2. Producto, instalación y acceso

Documento integrado: `README.md`.

### FiadoYa

Aplicación de crédito comercial multitienda para SI642 — Finanzas e Ingeniería Económica, UPC, 2026-20, sección 7658, Grupo 4.

Administra comercios, clientes, condiciones versionadas, catálogo, ventas multiproducto, método francés con gracia total, pago único, mora y liquidación completa. Incluye portal del cliente, ayuda por campo, reportes, rendimiento contractual, CSV, auditoría y cierres idempotentes.

#### Iniciar localmente

Requisitos: Docker Desktop/Engine con Compose y Node.js 24 para generar el entorno y la demostración.

```sh
node scripts/setup-env.cjs
docker compose up --build -d
docker compose ps
node scripts/demo-seed.cjs
```

Abrir [FiadoYa local](http://localhost:4200) y [Swagger](http://localhost:4200/swagger-ui/index.html). Las credenciales de plataforma se generan en `.env`; las de los usuarios ficticios se guardan en `.local/demo-credentials.json`. Ambos archivos son locales e ignorados por Git. No se imprimen ni se publican contraseñas.

La carga demo agrega dos comercios de giros distintos, administradores separados, cuatro cuentas, cinco productos, cuatro compras y un pago. Para reproducir la mora, la plataforma puede ajustar el reloj desde Configuración en el perfil `demo`. El reloj es global al proceso y se reinicia al reiniciar la API.

`docker compose down` conserva el volumen de datos. No utilizar `down -v` si se requiere conservar el historial. MySQL y la API no publican puertos; solo se expone Nginx en `127.0.0.1:4200`.

#### Tecnologías fijadas

| Componente | Versión |
|---|---|
| Angular | 21.2.26 |
| Angular CLI / build | 21.2.31 |
| TypeScript | 5.9.3 |
| Tailwind CSS | 4.1.17 |
| Node de compilación Docker | 24.13.1 |
| Java objetivo y contenedores | 21 |
| Spring Boot | 3.5.7 |
| big-math | 2.3.2 |
| Springdoc OpenAPI | 2.8.14 |
| MySQL | 8.4.7 |
| Maven | 3.9.11 |
| Testcontainers | 1.21.3 |
| Playwright | 1.56.1 |
| Nginx | 1.28.0 |

Las dependencias administradas de Spring Security, Spring Data JPA, Flyway, JUnit 5, Mockito y MySQL Connector/J quedan fijadas por el BOM de Spring Boot en [pom.xml](../backend/pom.xml). El frontend conserva `package-lock.json`. El backend utiliza JWT con expiración, sesiones persistidas, cookie HttpOnly, CSRF y BCrypt; la autorización multitienda ocurre en el servidor.

#### Arquitectura y código

El monorepo contiene `frontend/`, `backend/`, `infrastructure/`, `docs/`, `scripts/` y `tests/`. El backend es un monolito modular de tres capas. Los nueve calculadores/coordinadores financieros están en [finance/domain](../backend/src/main/java/pe/fiadoya/finance/domain) y son independientes de Spring y MySQL.

- [Guía de sustentación del código](#fuente-14): rutas, métodos, fórmulas, ejemplos y pruebas individuales.
- [Modelo financiero](#fuente-09) y [pseudocódigo corregido](#fuente-10).
- [Arquitectura](#fuente-06), [modelo de datos](#fuente-08) y [recorrido de compra/pago](#fuente-11).
- [Matriz de trazabilidad](#fuente-13), [decisiones técnicas](#fuente-12) y [registro de apoyo IA](#fuente-28).
- [Documentación del informe](#fuente-24), [base de datos](#fuente-25) y [código fuente](#fuente-26).
- [Manual](#fuente-04), [demostración](#fuente-16) y [despliegue Ubuntu](#fuente-17).

#### Verificación

Pruebas backend con Java 21 y MySQL efímero real:

```sh
docker compose -f docker-compose.test.yml run --rm tests
```

Con Maven y Java instalados:

```sh
mvn -f backend/pom.xml test -Dapi.version=1.44
mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test
```

En PowerShell se escribe `'-Dapi.version=1.44'` entre comillas. La segunda instrucción ejecuta el algoritmo aislado sin Spring ni MySQL.

Pruebas de navegador sobre la demostración local:

```sh
cd frontend
npm ci
npm run build -- --configuration production
npx playwright install chromium
npx playwright test
```

Las E2E crean un comercio ficticio nuevo por ejecución. No se deben ejecutar contra producción. Los resultados realmente obtenidos están en [resultados-pruebas](#fuente-21), las capturas en [evidencias](evidencias) y el estado de trabajo en [PROGRESS.md](#fuente-27).

#### Alcance y limitaciones

El precio contado constituye la base de financiamiento; el precio lista crédito se conserva independientemente. Los cálculos usan BigDecimal, precisión 34, base comercial 30/360 explícita y redondeo monetario HALF_UP. Los intereses de prueba no son tasas normativas verificadas.

El flujo ordinario exige el pago exacto de todas las obligaciones exigibles. El procedimiento legal de prepago es distinto y no está implementado. No se declara cumplimiento legal integral. Los límites de tasas requieren una fuente y vigencia verificadas. No se incluyen stock, impuestos, facturación ni conexión a RENIEC/SUNAT.

El despliegue remoto Ubuntu está preparado y documentado, pero no ha sido realizado. El soporte guarda solicitudes; no inventa ni envía mensajes a canales externos. Los datos humanos del registro IA, la validación legal y los materiales finales de presentación deben ser completados por el equipo.

---

<a id="fuente-03"></a>

## 3. Requerimientos funcionales y restricciones

Documento integrado: `docs/requerimientos.md`.

### Requerimientos y fuentes

FiadoYa corresponde al curso SI642, UPC, ciclo 2026-20, sección 7658, Grupo 4. El objetivo es sustituir el registro manual del crédito comercial. El comercio es el usuario operativo principal.

Se analizaron los seis archivos originales disponibles en `reference/`: enunciado de ocho páginas, retroalimentación del Grupo 4, instrucciones de exposición, informe parcial y las rúbricas ABET e ICACIT. Los documentos privados y sus extracciones no se incorporan a Git. El directorio recibido se denomina reference, no references.

La prioridad adoptada es enunciado, retroalimentación, instrucciones del segundo hito, rúbricas e informe parcial. Los requisitos verificables son:

| Identificador | Resultado requerido | Implementación |
|---|---|---|
| IAM-01 | Registro público de cliente; autenticación y cierre de sesión | iam |
| TEN-01 | Autorización por rol, tienda y titularidad | Access |
| STO-01 | Alta, edición, baja lógica y administradores | StoreController |
| CUS-01 | Clientes y condiciones versionadas | CustomerController, CreditService |
| CAT-01 | Catálogo, dos precios y modalidad | ProductController |
| SAL-01 | Venta multiproducto, simulación, bloqueo y transacción | SalesService |
| FIN-01 | Tasas nominales/efectivas compensatorias y moratorias | finance/domain |
| FIN-02 | Gracia, francés, pago único y mora | calculadores identificables |
| PAY-01 | Liquidación completa, prelación y no duplicación | PaymentService |
| ACC-01 | Capital, intereses, obligaciones, compras y pagos | AccountController |
| CYC-01 | Cierre programado idempotente e histórico | CycleService, CycleScheduler |
| REP-01 | Cartera, proyección, rendimiento y CSV | reporting, ReportController |
| HLP-01 | Ayuda por todos los campos y soporte persistido | FieldComponent, EditorComponent |
| OPS-01 | Docker, migraciones, salud y volumen persistente | docker-compose.yml |

No se incluyen stock, impuestos, facturación electrónica ni integración RENIEC/SUNAT. La validación documental es exclusivamente de formato. Los procedimientos legales de prepago requieren una ampliación explícita y validación especializada.

---

<a id="fuente-04"></a>

## 4. Manual de usuario

Documento integrado: `docs/manual-usuario.md`.

### Manual de usuario

1. El usuario se registra con nombre, correo y contraseña de 10–72 caracteres. El registro público crea un cliente; no concede permisos administrativos.
2. La plataforma registra el establecimiento y asigna un administrador existente desde Configuración. No se requiere volver a registrar la cuenta del administrador.
3. El administrador selecciona el comercio, registra productos y mantiene precio contado, lista crédito, moneda y modalidad. La baja lógica se realiza desmarcando Activo.
4. En Clientes se registran identificación y condiciones de crédito. Cada signo ? explica finalidad, formato, ejemplo y restricciones del campo. DNI/RUC se validan por formato, sin consultar registros oficiales.
5. La vinculación con un usuario requiere ID registrado, correo coincidente y consentimiento. El mismo usuario puede consultar cuentas en varios comercios.
6. En Nueva venta se selecciona el cliente, se agregan productos, se indican cantidades y se simula. La pantalla muestra crédito disponible, tasa, gracia y cronograma. La confirmación registra la compra de forma atómica.
7. Cuentas y pagos presenta capital, intereses, deuda vencida, obligaciones, compras, pagos y cierres. El CSV descarga el detalle del cronograma.
8. La liquidación muestra todas las obligaciones exigibles en la fecha operativa. El administrador verifica la recepción exacta, selecciona el medio de pago y confirma. El sistema no realiza un cobro bancario ni permite liquidaciones parciales.
9. Reportes muestra cartera, proyección de cobros, rendimiento contractual y auditoría. Las monedas se consultan separadamente.
10. Ayuda y soporte permite consultar instrucciones y registrar solicitudes. No existe envío automático a correo o WhatsApp. La plataforma puede editar los artículos.
11. Salir revoca las sesiones activas del usuario. La sesión también expira después de una hora.

En demostración, la plataforma ajusta la fecha desde Configuración; el banner identifica el entorno y la fecha simulada. El reloj no modifica las fechas reales del equipo y se reinicia al reiniciar la API.

---

<a id="fuente-05"></a>

## 5. Diseño de la interfaz

Documento integrado: `DESIGN.md`.

---
name: FiadoYa
description: Consola sobria para operar crédito comercial con claridad.
colors:
  blue: "#1e3a8a"
  green: "#059669"
  text: "#1e293b"
  muted: "#58677d"
  canvas: "#f8fafc"
  surface: "#ffffff"
  line: "#e2e8f0"
  control-line: "#cbd5e1"
  positive: "#047857"
  positive-bg: "#ecfdf5"
  danger: "#b91c1c"
  danger-bg: "#fef2f2"
typography:
  headline:
    fontFamily: "Inter, Arial, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Inter, Arial, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 650
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Inter, Arial, sans-serif"
    fontSize: "0.875rem"
    lineHeight: 1.65
  label:
    fontFamily: "Inter, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
rounded:
  tag: "4px"
  field: "6px"
  control: "7px"
  panel: "9px"
spacing:
  compact: "0.5rem"
  regular: "1rem"
  section: "1.5rem"
components:
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "0.65rem 1rem"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.blue}"
    rounded: "{rounded.control}"
    padding: "0.65rem 1rem"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.field}"
    padding: "0.7rem 0.8rem"
  panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "1.4rem"
  tag:
    backgroundColor: "{colors.positive-bg}"
    textColor: "{colors.positive}"
    rounded: "{rounded.tag}"
    padding: "0.25rem 0.5rem"
---

### Design System: FiadoYa

#### Overview

**Creative North Star: "Consola operativa sobria"**

La dirección fijada por el usuario se materializa en superficies claras, tipografía Inter y jerarquía financiera. La densidad permite consultar importes, condiciones y movimientos sin perder el contexto del comercio activo.

Este registro describe el código implementado; la fuente visual normativa es `frontend/src/styles.css`, junto con los componentes Angular. No registra referencias visuales externas aprobadas.

**Key Characteristics:**
- Superficies blancas sobre fondo frío y separadores finos.
- Azul para acciones y énfasis; verde para identidad y estados positivos.
- Importes alineados y ayudas junto a los campos.

#### Colors

La paleta combina azul profundo y verde con neutros fríos; los valores normativos están en el frontmatter.

##### Primary
- **Azul operativo** (`blue`): acciones principales, identidad, navegación activa y métrica principal.

##### Secondary
- **Verde de identidad** (`green`): parte del logotipo y acentos de presentación.
- **Verde positivo** (`positive`, `positive-bg`): importes recaudados y etiquetas favorables.
- **Rojo de deuda** (`danger`, `danger-bg`): cartera vencida y etiquetas de alerta.

##### Neutral
- **Fondo frío** (`canvas`) y **superficie blanca** (`surface`): separan espacio de trabajo y contenido.
- **Texto principal** (`text`) y **texto secundario** (`muted`): sostienen la jerarquía de lectura.
- **Separador** (`line`) y **borde de control** (`control-line`): delimitan paneles, filas y campos.

##### Named Rules
**The Estado con texto Rule.** Las etiquetas conservan nombres visibles de estado además del color.

#### Typography

**Display Font:** Inter, con Arial y sans-serif de respaldo.
**Body Font:** Inter, con Arial y sans-serif de respaldo.

**Character:** Una sola familia mantiene la continuidad entre formularios y datos. Los títulos usan espaciado ligeramente cerrado; los párrafos priorizan lectura explicativa.

##### Hierarchy
- **Headline:** título principal de página; en móvil pasa a (1.5rem).
- **Title:** cabeceras de panel; subtítulos menores usan (1rem) y peso (650).
- **Body:** párrafos y controles comparten tamaño base; los controles usan interlineado (1.4).
- **Label:** etiquetas persistentes de campos; botones usan peso (600).
- **Financial values:** métricas principales usan (1.6rem), peso (650) y cifras tabulares; tablas usan (0.8rem).

##### Named Rules
**The Cifra alineada Rule.** Las columnas numéricas se alinean a la derecha y emplean cifras tabulares; las métricas también usan cifras tabulares.

#### Layout

La estructura de escritorio reserva una barra lateral fija de (232px), una cabecera de (82px) y contenido con ancho máximo de (1600px). El contenido principal usa separación lateral de (2rem). Los formularios y el punto de venta disponen dos columnas; los indicadores se distribuyen en cuatro.

A (1150px) o menos la barra lateral pasa a (205px), el contenido a (1.3rem) de relleno y la cuadrícula del dashboard a una columna. A (780px) o menos la navegación se oculta lateralmente y se abre mediante botón; la cabecera mide (70px), el contenido usa (1rem), los indicadores quedan en dos columnas y formularios, venta y liquidación se apilan. A partir de (1600px), la columna auxiliar del dashboard crece de (300px) a (340px).

Las tablas conservan columnas y permiten desplazamiento horizontal dentro de su contenedor. La autenticación pasa de dos columnas a una en móvil y reduce su relato a la marca. La impresión retira navegación, cabecera, botones y pie, y evita partir paneles.

#### Elevation & Depth

Las superficies de trabajo son planas: fondo, borde y espacio construyen la jerarquía. Las sombras se reservan para ayuda contextual y navegación móvil superpuesta.

##### Shadow Vocabulary
- **Ayuda contextual:** `0 6px 20px #0f172a26`.
- **Navegación móvil:** `5px 0 20px #0f172a15`.

##### Named Rules
**The Panel plano Rule.** Los paneles de trabajo usan superficie blanca y borde fino; las capas superpuestas concentran las sombras observadas.

#### Shapes

Los controles y paneles son rectángulos suavemente redondeados. Campos, botones, paneles y etiquetas tienen radios propios registrados arriba. Avatares e indicadores de ayuda son circulares. Las tablas separan filas mediante líneas horizontales; los artículos del catálogo mantienen bordes rectos entre filas.

#### Components

##### Buttons

Acciones compactas con texto claro. El botón principal usa azul y texto blanco, altura mínima (42px), tamaño (0.875rem) y peso (600). Al pasar el puntero oscurece a (#172f73). El secundario usa borde de control y fondo blanco; su hover es (#f1f5f9). La acción de texto usa fondo transparente y hover (#eef2ff). El estado deshabilitado usa opacidad (0.55) y cursor de espera.

##### Chips

Etiquetas pequeñas con texto explícito, peso (600) y tamaño (0.675rem). Las variantes positiva, peligro e inactiva cambian fondo y texto sin eliminar la descripción de estado.

##### Cards / Containers

Paneles blancos con borde (1px) y radio de panel; relleno general (1.4rem), reducido a (1rem) en móvil. Las métricas usan relleno (1.25rem); la principal invierte a azul con textos blancos y secundarios claros.

##### Inputs / Fields

Campos blancos con borde de control (1px), altura mínima (44px) y tamaño (0.875rem). La etiqueta permanece encima; una ayuda desplegable junto a ella explica el dato. El foco visible compartido usa contorno azul claro (#60a5fa) de (3px), separado (3px). Los campos deshabilitados usan fondo (#f1f5f9). Los errores y éxitos aparecen en bloques de mensaje con texto, fondo y borde semánticos.

##### Navigation

Botones alineados a la izquierda con texto secundario; hover gris claro (#f1f5f9), selección azul sobre fondo (#edf2fc) y peso (650). En móvil, un botón de cabecera abre la barra lateral por debajo de la cabecera.

##### Financial tables

Cabeceras pequeñas (0.7rem), peso (500), fondo frío y separador inferior. Filas con relleno vertical (1rem), texto principal y detalle secundario. Los importes mantienen alineación derecha y cifras tabulares.

#### Do's and Don'ts

##### Do:
- **Do** conservar el contexto del comercio activo y las etiquetas persistentes de campos.
- **Do** usar cifras tabulares y alineación derecha en columnas monetarias.
- **Do** mantener foco visible y ayuda contextual accesible por teclado.
- **Do** conservar la adaptación a una columna y el desplazamiento interno de tablas en móvil.

##### Don't:
- **Don't** sustituir el estado escrito por un indicador basado solo en color.
- **Don't** convertir los paneles planos de operación en tarjetas con sombras decorativas.
- **Don't** introducir animaciones innecesarias en esta interfaz sobria.

---

<a id="fuente-06"></a>

## 6. Arquitectura implementada

Documento integrado: `docs/arquitectura.md`.

### Arquitectura implementada

La aplicación utiliza tres capas físicas: Angular servido por Nginx, API monolítica Spring Boot y MySQL. El backend se organiza por contextos iam, stores, customers, catalog, sales, finance, payments, accounts, reporting, support y shared. Los calculadores puros se encuentran en finance/domain; la lógica transaccional de ventas y pagos está en application; la exposición HTTP, en api.

La persistencia compartida se implementa mediante JPA, el repositorio Data y las entidades Model. Spring Data JPA proporciona la integración del contexto de persistencia, sin crear repositorios triviales por tabla. Se utiliza un repositorio pequeño y explícito para esta primera implementación. Los controladores de mantenimiento utilizan transacciones para sus operaciones sencillas; ventas y pagos tienen servicios de aplicación propios.

```mermaid
flowchart LR
  Commerce[Administrador del comercio] --> Browser[Angular 21 / navegador]
  Customer[Cliente] --> Browser
  Platform[Administrador de plataforma] --> Browser
  Browser -->|HTTP local / HTTPS en VM propuesta| Nginx[Nginx]
  Nginx -->|REST JSON / cookie JWT + CSRF| API[Spring Boot / Java 21]
  API --> Finance[Motor financiero puro]
  API -->|JDBC / transacciones JPA| DB[(MySQL 8.4.7)]
  DB --- Volume[Volumen mysql_data]
```

Los recursos son autorizados en Access. Los identificadores enviados por el navegador no conceden permisos. La cuenta se bloquea mediante SELECT FOR UPDATE y se refresca después del bloqueo, para evitar el uso de entidades cargadas antes de esperar a otra transacción. Se usa READ_COMMITTED. Las claves de idempotencia se verifican contra un hash de la solicitud y restricciones únicas en la base de datos.

```mermaid
flowchart TB
  subgraph Ubuntu[VM Ubuntu propuesta / equipo Docker local ejecutado]
    Front[frontend: Nginx puerto 80]
    Back[backend: Spring Boot puerto interno 8080]
    MySQL[(mysql: puerto interno 3306)]
    Front -->|red web| Back
    Back -->|red database interna| MySQL
  end
  Client[Navegador] -->|localhost:4200 en demostración| Front
```

El despliegue ejecutado se verifica en docs/evidencias. No se ha desplegado en una VM externa ni se ha contratado infraestructura.

---

<a id="fuente-07"></a>

## 7. Descripción técnica integral: conectividad, base de datos y código

Documento integrado: `docs/informe/Capitulo_6_FiadoYa.md`.

### CAPÍTULO 6: Sistema de información

El análisis del primer hito se materializó en FiadoYa, una aplicación web para administrar cuentas corrientes originadas por créditos comerciales de pequeños establecimientos. La implementación integra registro de usuarios, administración de comercios, clientes y productos, simulación y confirmación de compras, generación de obligaciones, consulta de cuentas y liquidación de pagos. Cada operación financiera se relaciona con registros persistentes y conserva las condiciones pactadas al contratarse.

Este capítulo describe la conectividad, la base de datos y el código fuente del sistema ejecutado. El diseño distingue la interfaz utilizada en el navegador, la API que aplica las reglas del crédito y el almacenamiento relacional. El motor financiero utiliza aritmética decimal y clases independientes de HTTP y de la persistencia; esta separación permite explicar los algoritmos del Capítulo 4 mediante sus fórmulas, métodos y resultados numéricos. El entorno comprobado corresponde a una instalación local con Docker Desktop y acceso temporal mediante Cloudflare Tunnel; la máquina virtual de producción permanece como alternativa de despliegue, no como infraestructura aprovisionada.

#### 6.1 Conectividad

##### 6.1.1 Arquitectura general del sistema

FiadoYa emplea una arquitectura de tres capas físicas. La presentación corresponde a una aplicación Angular que se ejecuta en el navegador; Nginx distribuye los archivos estáticos y actúa como proxy inverso. La capa de aplicación está constituida por un backend Java con Spring Boot, que expone una API REST y concentra la autorización, las operaciones transaccionales y el cálculo financiero. La capa de datos utiliza MySQL 8.4.7 para conservar identidades, condiciones crediticias, compras, cronogramas, pagos e históricos.

Participan tres perfiles: el administrador de plataforma gestiona establecimientos y asignaciones; el administrador de comercio opera los recursos de las tiendas donde tiene membresía; el cliente consulta exclusivamente sus cuentas. Una misma persona puede administrar un comercio y figurar como cliente de otro sin adquirir permisos administrativos en este último. No existe comunicación directa entre el navegador y MySQL: toda consulta o modificación pasa por la API y sus controles de acceso.

La aplicación web constituye el sistema utilizado por los usuarios; el navegador es el programa que interpreta su interfaz; Angular es el código de presentación ejecutado en ese navegador; Nginx es el servidor web; y Spring Boot es la aplicación del servidor. Estas funciones se mantienen separadas, aunque sus componentes se ejecuten en un mismo equipo durante la demostración.

Nota. Elaboración propia. Se representan las responsabilidades y los recorridos definidos en frontend/src, backend/src y docker-compose.yml. Las flechas no implican microservicios.

**Figura 6.1. Arquitectura general implementada de FiadoYa**

![Arquitectura general implementada de FiadoYa](diagramas/capitulo6/arquitectura-general.png)

Nota. Elaboración propia. Se representan las responsabilidades y los recorridos definidos en frontend/src, backend/src y docker-compose.yml. Las flechas no implican microservicios.

##### 6.1.2 Arquitectura lógica

La organización lógica del frontend se basa en componentes autónomos. AppComponent conserva la sesión visible, el comercio activo y la vista seleccionada; los componentes de autenticación, punto de venta, cuenta y rendimiento realizan las interacciones específicas. ApiService centraliza las solicitudes con HttpClient. La dependencia @angular/router está declarada, pero el código no configura provideRouter, Routes ni un router-outlet: la navegación implementada utiliza la propiedad page, el método navigate y condiciones de plantilla. Por ello, las vistas no deben describirse como rutas Angular independientes.

El backend es un monolito modular organizado por los contextos iam, stores, customers, catalog, sales, finance, payments, accounts, reporting, support y shared. Los controladores de api reciben las solicitudes; los servicios de application coordinan operaciones del crédito; finance/domain contiene los calculadores puros; y shared/infrastructure reúne las entidades JPA y el repositorio Data. La separación es pragmática: los mantenimientos sencillos se ejecutan en controladores transaccionales, mientras que compras y pagos disponen de servicios de aplicación propios. No se implementa una arquitectura hexagonal completa ni una separación estricta por puertos y adaptadores.

La Figura de contenedores utiliza la perspectiva C4 para diferenciar unidades de ejecución y almacenamiento, no clases del código. En esta notación, un contenedor lógico no equivale necesariamente a un contenedor Docker: Angular se ejecuta en el navegador, mientras Nginx, la API y MySQL se despliegan como servicios de Compose. La documentación del modelo C4 distingue las vistas de contexto, contenedores y componentes según su nivel de abstracción (C4 model, s. f.).

Nota. Elaboración propia. El frontend Angular se ejecuta en el navegador. Los archivos se sirven desde Nginx; la API y MySQL son procesos separados.

**Figura 6.2. Vista C4 de contenedores lógicos**

![Vista C4 de contenedores lógicos](diagramas/capitulo6/c4-contenedores.png)

Nota. Elaboración propia. El frontend Angular se ejecuta en el navegador. Los archivos se sirven desde Nginx; la API y MySQL son procesos separados.

##### 6.1.3 Arquitectura física

El entorno ejecutado reside en un equipo Windows con Docker Desktop y motor Linux. Docker Compose inicia tres servicios: mysql, backend y frontend. El servicio frontend publica el puerto 80 de Nginx en 127.0.0.1:4200 del equipo anfitrión. La API escucha en el puerto interno 8080 y MySQL en el 3306; ninguno de estos dos servicios publica un puerto hacia el equipo cliente. La aparición de 3306/tcp en docker compose ps indica un puerto del contenedor, no una publicación en la interfaz del anfitrión.

La red web conecta Nginx con la API. La red database, declarada internal: true, permite la comunicación entre el backend y MySQL. El volumen mysql_data se monta en /var/lib/mysql y conserva la información al recrear contenedores sin eliminar el volumen. Los health checks y las condiciones depends_on retrasan el inicio de componentes dependientes hasta que sus servicios necesarios estén disponibles.

Para acceso externo de demostración se ejecutó cloudflared en el equipo anfitrión, apuntando a http://localhost:4200. Cloudflare proporciona una URL HTTPS temporal y transporta las solicitudes hacia Nginx; esta configuración no convierte al equipo en una VM de producción ni representa un despliegue permanente. El proxy conserva el protocolo HTTPS recibido mediante X-Forwarded-Proto y el backend utiliza forward-headers-strategy: framework. En el acceso HTTPS comprobado se emitió la cookie de sesión con Secure; en HTTP local este atributo depende de request.isSecure().

Se prepararon instrucciones para una VM Ubuntu con Docker Compose, pero no se aprovisionó ni se desplegó dicha máquina. El diagrama distingue el entorno efectivamente ejecutado de esa posibilidad de operación futura. No se implementaron Kubernetes, balanceadores, servicios administrados de base de datos ni infraestructura distribuida.

Nota. Elaboración propia. El volumen y las redes corresponden a docker-compose.yml. La alternativa Ubuntu se documentó, pero no se representa como un servidor existente.

**Figura 6.3. Despliegue local ejecutado y acceso temporal**

![Despliegue local ejecutado y acceso temporal](diagramas/capitulo6/despliegue-real.png)

Nota. Elaboración propia. El volumen y las redes corresponden a docker-compose.yml. La alternativa Ubuntu se documentó, pero no se representa como un servidor existente.

##### 6.1.4 Comunicación entre componentes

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

##### 6.1.5 Autenticación, autorización y seguridad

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

![Secuencia real de autenticación y validación de sesión](diagramas/capitulo6/secuencia-autenticacion.png)

Nota. Elaboración propia. Se sintetizan AuthController, SecurityConfig y Data. El token y las contraseñas se omiten de la figura.

##### 6.1.6 Infraestructura y requerimientos de hardware

El entorno observado utiliza Docker Desktop sobre Windows y contenedores Linux. Las compilaciones del backend se realizan con Maven 3.9.11 y Java 21; el frontend se construye con Node.js 24.13.1 dentro de su Dockerfile. La imagen de ejecución del backend contiene el JRE y se ejecuta como un usuario sin privilegios de root creado en ese Dockerfile. El navegador no necesita Java ni MySQL instalados.

La distribución Compose describe la infraestructura de ejecución; la guía de despliegue propone su reproducción en Ubuntu. No se dispone de mediciones de carga ni de un dimensionamiento validado por usuarios concurrentes. Por tanto, los recursos de la tabla se clasifican como condiciones de software observadas o estimaciones de planificación, y no como consumos medidos o características de una VM contratada.

**Tabla 6.3. Condiciones de ejecución y recomendaciones no medidas**

Entorno | Software necesario | Hardware o condición | Naturaleza del dato
--- | --- | --- | ---
Desarrollo con contenedores | Docker Engine/Desktop y Compose; Node.js para scripts de preparación; editor e IDE | Equipo compatible con contenedores Linux y virtualización | Software utilizado; capacidad no medida
Desarrollo fuera de contenedores | JDK 21, Maven 3.9.11, Node.js 24 compatible con Angular 21 y MySQL 8.4 | Acceso local a la base mediante una configuración de desarrollo explícita | Alternativa descrita; no es el despliegue Compose predeterminado
Servidor Ubuntu propuesto | Docker Engine y Compose; proxy TLS y dominio si se publica permanentemente | 2 vCPU, 4 GB de RAM y 10 GB de disco libre como punto de partida | Estimación orientativa, sin prueba de capacidad
Dispositivo cliente | Navegador actual con JavaScript, cookies y acceso al servidor | Pantalla de escritorio o móvil y conectividad; sin requisitos de CPU o RAM medidos | Interfaz responsive comprobada; sin umbral de hardware certificado

#### 6.2 Base de datos

##### 6.2.1 Motor de base de datos

El sistema ejecutado utiliza MySQL 8.4.7 y el motor de almacenamiento InnoDB. La elección responde a la necesidad de relacionar clientes, cuentas, compras, obligaciones y pagos con claves foráneas, restricciones de unicidad y transacciones. El modelo de InnoDB permite combinar lecturas consistentes con bloqueos para operaciones que modifican saldos (Oracle, s. f.). La selección es coherente con un monolito transaccional y evita incorporar una base distinta para cada contexto.

Spring Boot configura el DataSource y el pool HikariCP a partir de DB_URL, DB_USER y DB_PASSWORD. Spring Data JPA y Hibernate forman parte del conjunto de dependencias; el código de acceso implementado utiliza directamente EntityManager en el repositorio Data. No se declararon interfaces JpaRepository por entidad. Hibernate opera con ddl-auto: validate y open-in-view: false: comprueba el esquema existente y no mantiene el contexto abierto durante la representación de vistas.

Flyway ejecuta V1__initial.sql y V2__additional_integrity.sql. La primera migración crea las tablas, las relaciones, los índices y los artículos iniciales; la segunda agrega restricciones NOT NULL y CHECK a columnas seleccionadas. El historial flyway_schema_history confirma la aplicación de ambas versiones. No se editan migraciones ya aplicadas para introducir cambios nuevos. En la ejecución se registró una advertencia de Flyway sobre MySQL 8.4; las migraciones y la validación JPA concluyeron satisfactoriamente, sin que ello constituya una certificación exhaustiva de compatibilidad.

Las compras y los pagos se coordinan con @Transactional. El pool se configura con TRANSACTION_READ_COMMITTED; Data.lock utiliza PESSIMISTIC_WRITE y refresca la entidad después de obtener el bloqueo. Esto evita validar una compra con un saldo que hubiera sido cargado antes de esperar a una transacción concurrente. El bloqueo no pertenece al motor matemático: es una medida de consistencia de la capa de persistencia.

**Tabla 6.4. Migraciones observadas en la base ejecutada**

Versión | Descripción almacenada | success
--- | --- | ---
1 | initial | 1
2 | additional integrity | 1

##### 6.2.2 Modelo entidad-relación implementado

La estructura comprobada contiene dieciocho tablas de aplicación y una tabla técnica de Flyway. El modelo se contrastó con V1 y V2 y con consultas a information_schema.columns y key_column_usage. Las exportaciones de la estructura real se conservan en docs/evidencias/esquema-real.tsv y relaciones-reales.tsv; las consultas utilizadas para este capítulo se incluyen en informe-cap6-consultas.sql.

La vista general agrupa las entidades por finalidad. Las vistas específicas identifican atributos principales, claves primarias y foráneas y multiplicidades. Una FK no única permite varios registros dependientes; la unicidad de credit_accounts.customer_id limita a una cuenta por cliente, y la de payment_allocations.obligation_id limita a una asignación de pago por obligación. Las relaciones cuyos campos aceptan NULL no se consideran obligatorias: la notación 1:N de las figuras resume la multiplicidad máxima de registros vinculados, y la opcionalidad se precisa en el texto y en las restricciones reales. Por ejemplo, customers.user_id es opcional, mientras purchases.account_id y payments.account_id son NOT NULL después de V2.

El conjunto de roles se representa en users.role mediante valores cerrados y un CHECK; no existe una tabla roles. La imagen de catálogo se conserva como products.image_url, sin tabla product_images. Las cuotas y obligaciones se unifican en payment_obligations. Las condiciones contractuales de la compra se conservan en purchases.terms_json, en lugar de una tabla purchase_credit_terms separada. Estas decisiones reducen duplicaciones y mantienen las funciones requeridas, sin afirmar que se reprodujo literalmente el diseño del primer hito.

Nota. Elaboración propia. La tabla técnica flyway_schema_history no forma parte del dominio comercial. Las relaciones completas se precisan en las vistas siguientes.

**Figura 6.5. Modelo general simplificado de las entidades de aplicación**

![Modelo general simplificado de las entidades de aplicación](diagramas/capitulo6/er-general.png)

Nota. Elaboración propia. La tabla técnica flyway_schema_history no forma parte del dominio comercial. Las relaciones completas se precisan en las vistas siguientes.

Nota. Elaboración propia. PK identifica clave primaria; FK, referencia; UK, unicidad. El vínculo del cliente con users es opcional; otras FK también admiten NULL según el esquema.

**Figura 6.6. Entidades de identidad, establecimientos y clientes**

![Entidades de identidad, establecimientos y clientes](diagramas/capitulo6/er-identidad.png)

Nota. Elaboración propia. PK identifica clave primaria; FK, referencia; UK, unicidad. El vínculo del cliente con users es opcional; otras FK también admiten NULL según el esquema.

Nota. Elaboración propia. Las relaciones 1:N expresan multiplicidad máxima. purchases.account_id y store_id son obligatorios; otras FK permiten NULL. terms_json contiene la instantánea contractual.

**Figura 6.7. Entidades del crédito, catálogo y compra**

![Entidades del crédito, catálogo y compra](diagramas/capitulo6/er-credito-ventas.png)

Nota. Elaboración propia. Las relaciones 1:N expresan multiplicidad máxima. purchases.account_id y store_id son obligatorios; otras FK permiten NULL. terms_json contiene la instantánea contractual.

Nota. Elaboración propia. Una obligación admite como máximo una asignación, y una cuenta varios pagos y cierres. La unicidad cuenta/corte evita repetir un cierre.

**Figura 6.8. Entidades de pagos, obligaciones e históricos**

![Entidades de pagos, obligaciones e históricos](diagramas/capitulo6/er-pagos-historicos.png)

Nota. Elaboración propia. Una obligación admite como máximo una asignación, y una cuenta varios pagos y cierres. La unicidad cuenta/corte evita repetir un cierre.

Nota. Elaboración propia. support_tickets.user_id referencia users. help_articles e interest_rate_limits no declaran relaciones foráneas.

**Figura 6.9. Entidades auxiliares de soporte y política de tasas**

![Entidades auxiliares de soporte y política de tasas](diagramas/capitulo6/er-soporte-politica.png)

Nota. Elaboración propia. support_tickets.user_id referencia users. help_articles e interest_rate_limits no declaran relaciones foráneas.

##### 6.2.3 Descripción de las tablas implementadas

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

##### 6.2.4 Persistencia de las operaciones financieras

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

##### 6.2.5 Conservación de las condiciones crediticias históricas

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

##### 6.2.6 Integridad y seguridad de los datos

Las claves primarias identifican los registros; las foráneas relacionan cuentas, compras, obligaciones y pagos. Las restricciones únicas incluyen correo de usuario, membresía tienda/usuario, documento por tienda y tipo, código de producto por tienda, clave de operación por tienda, número de obligación por compra, obligación cancelada y cuenta/corte. Los CHECK verifican, entre otros valores, importes no negativos, capital financiado positivo y rangos de plazo y calendario. Los índices por cuenta, fecha, vencimiento y vigencia apoyan las consultas de operación.

V2 establece NOT NULL en columnas seleccionadas; no todas las FK del esquema son obligatorias. Tampoco se definieron claves foráneas compuestas que impidan por sí solas toda combinación de identificadores de tiendas distintas. El backend completa estas garantías con Access y con las comprobaciones de pertenencia de cuenta, cliente y producto en los servicios. Una restricción relacional no sustituye la autorización, y la autorización no debe presentarse como una restricción nativa de MySQL.

SalesService y PaymentService bloquean la cuenta antes de modificar la línea. Cada petición financiera exige Idempotency-Key; si ya existe, se compara el hash SHA-256 del cuerpo serializado con el guardado y se devuelve la operación previa o se rechaza la reutilización con datos diferentes. La unicidad de la base constituye una segunda barrera. La asignación única por obligación, la liquidación completa y la prohibición de saldo negativo complementan el control de pagos.

Los históricos se conservan mediante bajas lógicas de los maestros, condiciones versionadas e instantáneas de cierres. CycleService y CycleScheduler generan cierres idempotentes; la programación se ejecuta cada minuto en America/Lima y la acción manual utiliza el reloj operativo. Los cierres nuevos incluyen cuotas de compras anteriores con vencimiento en el periodo. Un cierre tardío conserva el estado al generarse y no reconstruye automáticamente todos los estados que existían en fechas pasadas; una nueva versión del algoritmo no reescribe los cierres ya almacenados.

El volumen persistente evita perder registros al recrear los contenedores sin eliminar el volumen. Se dispone de scripts de copia de seguridad y se ejecutó un volcado local, pero no se ensayó su restauración. La producción requiere definir y comprobar restauración, TLS permanente, supervisión y gestión de secretos. No se implementó cifrado propio de columnas ni se afirma una certificación integral de seguridad. Las consultas finales registraron cero saldos inconsistentes y cero compras u obligaciones cruzadas entre tiendas en los datos comprobados.

#### 6.3 Código fuente

##### 6.3.1 Lenguajes de programación y tecnologías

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

##### 6.3.2 Estructura general del proyecto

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

##### 6.3.3 Arquitectura y componentes del frontend

main.ts inicia AppComponent con bootstrapApplication, registra la localización es-PE y configura HttpClient con las cookies y cabeceras XSRF utilizadas por el servidor. Los componentes se declaran standalone y utilizan imports explícitos. AppComponent orquesta vistas mediante la propiedad page y el método navigate; conserva el comercio seleccionado y adapta el menú de acuerdo con el permiso del usuario en ese comercio. Los permisos del menú son una ayuda de interacción, no una barrera de autorización del servidor.

AuthComponent registra e inicia sesión después de obtener CSRF; AppComponent consulta /auth/me al iniciar para recuperar la identidad. No se almacena el JWT en localStorage ni se implementa un servicio de autenticación separado. PointOfSaleComponent construye ítems, invalida simulaciones cuando cambian datos y solicita la confirmación con una clave de idempotencia. AccountComponent consulta cuenta y liquidación, registra pagos completos y presenta estados históricos. YieldComponent solicita el rendimiento contractual de una compra.

Los formularios utilizan FormsModule y ngModel. EditorField describe claves, tipos, opciones y ayudas; form-definitions.ts concentra la configuración de comercio, producto y cliente, además de las funciones customerPayload y flattenCustomer. EditorComponent devuelve un Record de valores; varias respuestas se manejan con any o arreglos de objetos. No se implementó un conjunto de modelos de dominio TypeScript exhaustivamente tipados ni un almacén NgRx. FieldComponent presenta ayuda reutilizable mediante contenido proyectado y details/summary; su descripción funcional completa corresponde al apartado 6.4, no desarrollado aquí.

ApiService ofrece get, post y put mediante HttpClient y firstValueFrom. Cuando una compra o pago incluye clave, se envía Idempotency-Key. Los componentes notifican con ChangeDetectorRef.markForCheck al terminar sus procedimientos asíncronos y se reinician las selecciones dependientes al cambiar de comercio. Las cifras mostradas con Intl.NumberFormat o Number no sustituyen la aritmética contractual de BigDecimal del backend. La organización por componentes y sus plantillas corresponde a la unidad de presentación descrita por Angular (s. f.).

Nota. Elaboración propia. Las dependencias mostradas resumen AppComponent, componentes autónomos, ApiService y formularios compartidos; no representan rutas Angular configuradas.

**Figura 6.10. Componentes principales del frontend implementado**

![Componentes principales del frontend implementado](diagramas/capitulo6/componentes-frontend.png)

Nota. Elaboración propia. Las dependencias mostradas resumen AppComponent, componentes autónomos, ApiService y formularios compartidos; no representan rutas Angular configuradas.

##### 6.3.4 Arquitectura y componentes del backend

FiadoYaApplication inicia Spring Boot y habilita la programación de tareas. Los controladores se agrupan por contexto y exponen DTO validados. SalesController delega simulación y compra en SalesService; PaymentController delega cotización y pago en PaymentService; AccountController reúne el estado de cuenta. StoreController, CustomerController y ProductController mantienen maestros y condiciones. DashboardController y ReportController producen indicadores, cierres, rendimiento, auditoría y exportaciones. SupportController y PlatformSettingsController atienden soporte y configuración, respectivamente.

Los servicios de aplicación preservan el orden de negocio. CreditService selecciona o agrega condiciones; SalesService comprueba pertenencia, moneda, modalidad, plazo, tasas y crédito antes de persistir; PaymentService identifica obligaciones exigibles, calcula mora histórica y actualiza el saldo; CycleService conserva instantáneas por corte. OperationalClock devuelve fecha y hora de America/Lima y permite una sustitución únicamente en perfil demo; el reloj de seguridad de sesiones sigue utilizando Instant.now y no el reloj financiero simulado.

Model.java declara dieciocho clases estáticas anidadas con @Entity y @Table. Data utiliza EntityManager.persist, find y consultas JPQL con parámetros posicionales; también centraliza el bloqueo y refresco de cuentas. La agrupación de entidades en un archivo y el repositorio genérico son decisiones de esta implementación y no deben describirse como dieciocho repositorios Spring Data independientes. La capa de cálculo no importa controladores ni entidades JPA.

La seguridad se configura en iam/infrastructure/SecurityConfig.java y la autorización de recursos en iam/application/Access.java. Errors, en shared/api, convierte errores de entrada, recurso inexistente, falta de autorización y conflictos relacionales en respuestas controladas. Las restricciones de los DTO y las comprobaciones de aplicación complementan las restricciones SQL; no se asume que una validación visual pueda garantizar consistencia por sí misma.

Nota. Elaboración propia. La capa de cálculo es independiente de Spring MVC y de Data. Las operaciones de mantenimiento simples permanecen en controladores transaccionales.

**Figura 6.11. Componentes y dependencias principales del backend**

![Componentes y dependencias principales del backend](diagramas/capitulo6/componentes-backend.png)

Nota. Elaboración propia. La capa de cálculo es independiente de Spring MVC y de Data. Las operaciones de mantenimiento simples permanecen en controladores transaccionales.

##### 6.3.5 Implementación del motor financiero

El motor se localiza en backend/src/main/java/pe/fiadoya/finance/domain. FinanceEngine contiene tipos inmutables record, enumeraciones y funciones de fachada; FinancialCalculationService coordina los calculadores. El cálculo usa MathContext de 34 cifras significativas con HALF_UP y redondeo monetario a dos decimales en FinanceEngine.money. Las tasas de entrada representan porcentajes y se transforman en fracciones decimales; TEA, TEM y TED son equivalencias de 360, 30 y 1 día comercial. La biblioteca big-math resuelve la potencia fraccionaria sin convertir dinero o tasas a float o double como representación principal.

Los fragmentos siguientes se extraen de los métodos reales; no constituyen pseudocódigo ni versiones reescritas para el informe. Las referencias al Capítulo 4 corresponden al pseudocódigo corregido de docs/pseudocodigo-financiero.md. El informe parcial requiere actualizar el periodo cero, la fecha de mora y la base de financiamiento para evitar contradicciones con estos métodos.

###### Conversión de tasas nominales y efectivas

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

###### Cálculo de días comerciales bajo 30/360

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

###### Determinación del ciclo de corte y la fecha de pago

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

###### Periodo de gracia total y capitalización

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

###### Cuota por método francés vencido simple ordinario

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

###### Generación del cronograma y ajuste final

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

###### Interés compensatorio para pago a fin de mes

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

###### Intereses moratorios por obligación vencida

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

###### Prelación e imputación de pagos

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

###### Validación del límite de crédito y base financiada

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

###### Coordinación y rendimiento contractual complementario

FinancialCalculationService.calculate valida capital y plazo, determina ciclo y gracia, convierte la tasa a TEM y selecciona francés o pago único; devuelve un Schedule autocontenido con TEA, TEM, TED y filas. FinanceEngine.simulate actúa únicamente como fachada. El método no registra una compra ni libera línea: esas responsabilidades pertenecen a servicios de aplicación.

Como indicador complementario del curso, EffectiveYieldCalculator.annualYield, en backend/src/main/java/pe/fiadoya/reporting/domain/EffectiveYieldCalculator.java, resuelve por bisección la tasa anual que iguala el desembolso con las cuotas fechadas. Expande el intervalo antes de iterar para no limitar artificialmente rendimientos elevados. P es el principal, F_k cada cuota y d_k los días comerciales desde la compra. El indicador excluye costos y mora y no representa la rentabilidad global del comercio. No se infieren utilidades sin datos de costos.

−P + Σ[F_k/(1+r)^(d_k/360)] = 0

##### 6.3.6 Flujo de ejecución de una compra a crédito

El recorrido comienza en PointOfSaleComponent.simulate, que envía la selección a POST /api/stores/{storeId}/sales/simulate. El servidor devuelve gracia, tasas equivalentes y cronograma; esa respuesta permite revisar los términos antes de registrar. Al confirmar, PointOfSaleComponent.confirm llama a ApiService.post sobre /sales con la misma selección y una clave generada mediante crypto.randomUUID. Los precios enviados por una interfaz no se aceptan como autoridad: SalesService vuelve a obtenerlos desde products.

SalesController.purchase valida el DTO y delega a SalesService.purchase. El servicio verifica acceso, bloquea y refresca la cuenta y consulta una operación previa con la misma clave. prepare obtiene la versión crediticia vigente, valida cliente y productos activos, pertenencia, monedas y modalidad, calcula los subtotales según FinancingPolicy e invoca FinanceEngine.simulate, que delega a FinancialCalculationService. Este coordinador enlaza BillingCycleCalculator, GracePeriodCalculator, InterestRateConverter y el calculador correspondiente a la modalidad.

Luego se comparan capital utilizado y límite, y se verifican los límites de tasas configurados por moneda y vigencia. La transacción guarda purchases con terms_json, purchase_items y payment_obligations; incrementa credit_accounts.used por el capital de la operación y registra audit_logs. Data materializa las inserciones y el seguimiento de entidades de JPA produce la actualización del saldo. La confirmación transaccional precede a la respuesta de compra con ID. El componente limpia la selección y actualiza los datos visibles. Simular por sí solo no inserta una compra.

Nota. Elaboración propia. Se omiten detalles de transporte repetidos; la autorización y el recálculo del servidor preceden al registro financiero.

**Figura 6.12. Secuencia de confirmación y persistencia de una compra**

![Secuencia de confirmación y persistencia de una compra](diagramas/capitulo6/secuencia-compra.png)

Nota. Elaboración propia. Se omiten detalles de transporte repetidos; la autorización y el recálculo del servidor preceden al registro financiero.

##### 6.3.7 Flujo de ejecución de una liquidación y pago

AccountComponent.load obtiene la cuenta y GET /api/stores/{storeId}/accounts/{id}/quote. PaymentService.quote selecciona todas las obligaciones no pagadas con due_date menor o igual a la fecha operativa, ordenadas por vencimiento e ID. Para cada una, penalty recupera la compra, reconstruye sus condiciones históricas y aplica LateInterestCalculator. La respuesta separa mora, compensatorio, capital y total; no incluye mora de cuotas futuras.

Cuando el administrador confirma la recepción, AccountComponent.pay envía accountId, received y method a POST /payments, con su Idempotency-Key. PaymentController valida el DTO. PaymentService.pay comprueba autorización, obtiene el bloqueo y refresca la cuenta; si la clave ya existe, compara el hash antes de retornar la operación anterior. Para una nueva solicitud, vuelve a ejecutar quote bajo la transacción y exige que el importe recibido coincida exactamente con la liquidación. No se acepta ciegamente una cotización anterior del navegador.

PaymentAllocationCalculator valida la suma y realiza la imputación en orden mora, compensatorio y capital. El servicio inserta payments y una payment_allocations por obligación, marca paid=true y disminuye account.used únicamente por capital amortizado; una comprobación impide saldo negativo. El pago conserva fecha, medio, responsable y saldo posterior. Finalmente, se agrega auditoría y se confirma la transacción. La respuesta informa el ID de pago y el capital pendiente y la interfaz vuelve a consultar la cuenta.

En el flujo académico no se permiten pagos parciales de lo exigible ni excedentes. Una operación sin obligaciones exigibles se rechaza con un mensaje que diferencia el prepago como procedimiento distinto. Esta restricción de implementación no se presenta como una interpretación integral de los derechos legales del consumidor.

Nota. Elaboración propia. El importe se recalcula después de bloquear la cuenta. La cotización no cancela obligaciones; el pago confirmado sí las modifica.

**Figura 6.13. Secuencia de liquidación, recepción y actualización del saldo**

![Secuencia de liquidación, recepción y actualización del saldo](diagramas/capitulo6/secuencia-pago.png)

Nota. Elaboración propia. El importe se recalcula después de bloquear la cuenta. La cotización no cancela obligaciones; el pago confirmado sí las modifica.

##### 6.3.8 Documentación de la API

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

![Swagger UI obtenido del aplicativo ejecutado](evidencias/informe-swagger-recorte.png)

Nota. Captura real del aplicativo. Recorte superior de docs/evidencias/14-swagger.png. La tabla precedente conserva los endpoints en texto editable.

##### 6.3.9 Trazabilidad entre el informe y el código fuente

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

###### Referencias del capítulo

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

---

<a id="fuente-08"></a>

## 8. Diccionario completo de la base de datos

Documento integrado: `docs/modelo-base-de-datos.md`.

### Modelo definitivo de base de datos

Este diccionario y el diagrama se generan consultando information_schema de la instancia MySQL ejecutada, mediante scripts/collect-evidence.cjs. Los resultados originales se conservan en docs/evidencias/esquema-real.tsv y relaciones-reales.tsv. Flyway aplica V1 y V2; Hibernate valida las entidades.

#### audit_logs

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
actor_id | bigint | Sí | MUL
store_id | bigint | Sí | MUL
action | varchar(255) | Sí | —
resource | varchar(255) | Sí | —
occurred_at | datetime(6) | Sí | —
#### auth_sessions

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
user_id | bigint | Sí | MUL
token_id | varchar(255) | Sí | UNI
expires_at | datetime(6) | Sí | MUL
revoked | bit(1) | No | —
#### billing_cycles

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
account_id | bigint | Sí | MUL
cutoff | datetime(6) | Sí | —
generated_at | datetime(6) | Sí | —
snapshot_json | longtext | Sí | —
#### credit_accounts

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
customer_id | bigint | Sí | UNI
currency | varchar(255) | Sí | —
used | decimal(24,10) | Sí | —
#### credit_terms

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
account_id | bigint | Sí | MUL
currency | varchar(255) | Sí | —
credit_limit | decimal(24,10) | Sí | —
max_months | int | No | —
cutoff_day | int | No | —
cutoff_time | time(6) | Sí | —
payment_day | int | No | —
compensatory_percent | decimal(24,10) | Sí | —
compensatory_type | varchar(255) | Sí | —
compensatory_period | int | No | —
compensatory_capitalization | int | No | —
penalty_percent | decimal(24,10) | Sí | —
penalty_type | varchar(255) | Sí | —
penalty_period | int | No | —
penalty_capitalization | int | No | —
created_at | datetime(6) | Sí | —
#### customers

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
user_id | bigint | Sí | MUL
document_type | varchar(255) | Sí | —
document_number | varchar(255) | Sí | —
first_name | varchar(255) | Sí | —
last_name | varchar(255) | Sí | —
email | varchar(255) | Sí | —
phone | varchar(255) | Sí | —
address | varchar(255) | Sí | —
consent | bit(1) | No | —
active | bit(1) | No | —
#### flyway_schema_history

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
installed_rank | int | No | PRI
version | varchar(50) | Sí | —
description | varchar(200) | No | —
type | varchar(20) | No | —
script | varchar(1000) | No | —
checksum | int | Sí | —
installed_by | varchar(100) | No | —
installed_on | timestamp | No | —
execution_time | int | No | —
success | tinyint(1) | No | MUL
#### help_articles

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
title | varchar(255) | Sí | —
content | longtext | Sí | —
#### interest_rate_limits

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
currency | varchar(255) | Sí | MUL
kind | varchar(255) | Sí | —
max_tea_percent | decimal(24,10) | Sí | —
valid_from | date | Sí | —
valid_until | date | Sí | —
source | varchar(255) | Sí | —
#### payment_allocations

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
payment_id | bigint | Sí | MUL
obligation_id | bigint | Sí | UNI
penalty | decimal(24,10) | Sí | —
interest | decimal(24,10) | Sí | —
principal | decimal(24,10) | Sí | —
#### payment_obligations

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
account_id | bigint | Sí | MUL
purchase_id | bigint | Sí | MUL
number | int | No | —
due_date | date | Sí | —
opening | decimal(24,10) | Sí | —
interest | decimal(24,10) | Sí | —
principal | decimal(24,10) | Sí | —
amount | decimal(24,10) | Sí | —
closing | decimal(24,10) | Sí | —
paid | bit(1) | No | —
#### payments

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | No | MUL
account_id | bigint | No | MUL
actor_id | bigint | Sí | MUL
request_key | varchar(255) | No | —
request_hash | varchar(255) | Sí | —
paid_at | date | Sí | —
received | decimal(24,10) | Sí | —
penalty | decimal(24,10) | Sí | —
interest | decimal(24,10) | Sí | —
principal | decimal(24,10) | Sí | —
remaining_capital | decimal(24,10) | Sí | —
method | varchar(255) | Sí | —
#### products

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
code | varchar(255) | Sí | —
name | varchar(255) | Sí | —
description | varchar(255) | Sí | —
supplier | varchar(255) | Sí | —
brand | varchar(255) | Sí | —
unit | varchar(255) | Sí | —
image_url | varchar(1000) | Sí | —
cash_price | decimal(24,10) | Sí | —
credit_price | decimal(24,10) | Sí | —
currency | varchar(255) | Sí | —
mode | varchar(255) | Sí | —
active | bit(1) | No | —
#### purchase_items

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
purchase_id | bigint | Sí | MUL
product_id | bigint | Sí | MUL
product_name | varchar(255) | Sí | —
quantity | decimal(24,10) | Sí | —
cash_price | decimal(24,10) | Sí | —
credit_price | decimal(24,10) | Sí | —
unit_price | decimal(24,10) | Sí | —
subtotal | decimal(24,10) | Sí | —
#### purchases

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | No | MUL
account_id | bigint | No | MUL
actor_id | bigint | Sí | MUL
request_key | varchar(255) | No | —
request_hash | varchar(255) | Sí | —
purchased_at | datetime(6) | Sí | —
mode | varchar(255) | Sí | —
months | int | No | —
currency | varchar(255) | Sí | —
financed | decimal(24,10) | Sí | —
capitalized | decimal(24,10) | Sí | —
grace_interest | decimal(24,10) | Sí | —
cutoff | datetime(6) | Sí | —
period_zero | date | Sí | —
terms_json | longtext | No | —
#### store_memberships

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
store_id | bigint | Sí | MUL
user_id | bigint | Sí | MUL
#### stores

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
name | varchar(255) | No | —
business_type | varchar(255) | No | —
address | varchar(255) | Sí | —
phone | varchar(255) | Sí | —
active | bit(1) | No | —
#### support_tickets

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
user_id | bigint | Sí | MUL
subject | varchar(255) | Sí | —
message | longtext | Sí | —
created_at | datetime(6) | Sí | —
#### users

Columna | Tipo real | Permite NULL | Clave
---|---|---|---
id | bigint | No | PRI
email | varchar(255) | No | UNI
password_hash | varchar(255) | No | —
name | varchar(255) | Sí | —
role | varchar(255) | No | —
active | bit(1) | No | —

#### Persistencia e integridad

Las compras mantienen condiciones históricas completas en terms_json y precios originales en purchase_items. credit_terms mantiene versiones append-only de condiciones actuales. Los cronogramas son payment_obligations; los pagos se descomponen en payment_allocations, con unicidad de obligación cancelada. billing_cycles conserva instantáneas por cuenta/corte. Roles se modelan como valores cerrados en users.role; cada producto tiene una imagen URL. No se requiere duplicar cuotas, roles o imágenes en tablas adicionales.

Las claves únicas de operación incluyen tienda y request_key. Las membresías y documentos se validan por tienda. Las claves foráneas complementan la autorización del backend; no reemplazan las comprobaciones de Access. READ_COMMITTED, bloqueo pesimista y refresco de cuenta protegen los saldos concurrentes. No se borran operaciones financieras.

Las restricciones CHECK, índices y claves compuestas se consultan en [migraciones Flyway](../backend/src/main/resources/db/migration). El procedimiento SQL de comprobación se encuentra en [sql-evidence.sql](../scripts/sql-evidence.sql).

#### Diagrama entidad-relación

```mermaid
erDiagram
  audit_logs {
    bigint id PK
    bigint actor_id FK
    bigint store_id FK
    varchar_255_ action
    varchar_255_ resource
    datetime_6_ occurred_at
  }
  auth_sessions {
    bigint id PK
    bigint user_id FK
    varchar_255_ token_id UK
    datetime_6_ expires_at
    bit_1_ revoked
  }
  billing_cycles {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    datetime_6_ cutoff
    datetime_6_ generated_at
    longtext snapshot_json
  }
  credit_accounts {
    bigint id PK
    bigint store_id FK
    bigint customer_id UK
    varchar_255_ currency
    decimal_24_10_ used
  }
  credit_terms {
    bigint id PK
    bigint account_id FK
    varchar_255_ currency
    decimal_24_10_ credit_limit
    int max_months
    int cutoff_day
    time_6_ cutoff_time
    int payment_day
    decimal_24_10_ compensatory_percent
    varchar_255_ compensatory_type
    int compensatory_period
    int compensatory_capitalization
    decimal_24_10_ penalty_percent
    varchar_255_ penalty_type
    int penalty_period
    int penalty_capitalization
    datetime_6_ created_at
  }
  customers {
    bigint id PK
    bigint store_id FK
    bigint user_id FK
    varchar_255_ document_type
    varchar_255_ document_number
    varchar_255_ first_name
    varchar_255_ last_name
    varchar_255_ email
    varchar_255_ phone
    varchar_255_ address
    bit_1_ consent
    bit_1_ active
  }
  flyway_schema_history {
    int installed_rank PK
    varchar_50_ version
    varchar_200_ description
    varchar_20_ type
    varchar_1000_ script
    int checksum
    varchar_100_ installed_by
    timestamp installed_on
    int execution_time
    tinyint_1_ success
  }
  help_articles {
    bigint id PK
    varchar_255_ title
    longtext content
  }
  interest_rate_limits {
    bigint id PK
    varchar_255_ currency
    varchar_255_ kind
    decimal_24_10_ max_tea_percent
    date valid_from
    date valid_until
    varchar_255_ source
  }
  payment_allocations {
    bigint id PK
    bigint payment_id FK
    bigint obligation_id UK
    decimal_24_10_ penalty
    decimal_24_10_ interest
    decimal_24_10_ principal
  }
  payment_obligations {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint purchase_id FK
    int number
    date due_date
    decimal_24_10_ opening
    decimal_24_10_ interest
    decimal_24_10_ principal
    decimal_24_10_ amount
    decimal_24_10_ closing
    bit_1_ paid
  }
  payments {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint actor_id FK
    varchar_255_ request_key
    varchar_255_ request_hash
    date paid_at
    decimal_24_10_ received
    decimal_24_10_ penalty
    decimal_24_10_ interest
    decimal_24_10_ principal
    decimal_24_10_ remaining_capital
    varchar_255_ method
  }
  products {
    bigint id PK
    bigint store_id FK
    varchar_255_ code
    varchar_255_ name
    varchar_255_ description
    varchar_255_ supplier
    varchar_255_ brand
    varchar_255_ unit
    varchar_1000_ image_url
    decimal_24_10_ cash_price
    decimal_24_10_ credit_price
    varchar_255_ currency
    varchar_255_ mode
    bit_1_ active
  }
  purchase_items {
    bigint id PK
    bigint purchase_id FK
    bigint product_id FK
    varchar_255_ product_name
    decimal_24_10_ quantity
    decimal_24_10_ cash_price
    decimal_24_10_ credit_price
    decimal_24_10_ unit_price
    decimal_24_10_ subtotal
  }
  purchases {
    bigint id PK
    bigint store_id FK
    bigint account_id FK
    bigint actor_id FK
    varchar_255_ request_key
    varchar_255_ request_hash
    datetime_6_ purchased_at
    varchar_255_ mode
    int months
    varchar_255_ currency
    decimal_24_10_ financed
    decimal_24_10_ capitalized
    decimal_24_10_ grace_interest
    datetime_6_ cutoff
    date period_zero
    longtext terms_json
  }
  store_memberships {
    bigint id PK
    bigint store_id FK
    bigint user_id FK
  }
  stores {
    bigint id PK
    varchar_255_ name
    varchar_255_ business_type
    varchar_255_ address
    varchar_255_ phone
    bit_1_ active
  }
  support_tickets {
    bigint id PK
    bigint user_id FK
    varchar_255_ subject
    longtext message
    datetime_6_ created_at
  }
  users {
    bigint id PK
    varchar_255_ email UK
    varchar_255_ password_hash
    varchar_255_ name
    varchar_255_ role
    bit_1_ active
  }
  users |o--o{ audit_logs : actor_id
  stores |o--o{ audit_logs : store_id
  users |o--o{ auth_sessions : user_id
  credit_accounts |o--o{ billing_cycles : account_id
  stores |o--o{ billing_cycles : store_id
  customers |o--o| credit_accounts : customer_id
  stores |o--o{ credit_accounts : store_id
  credit_accounts |o--o{ credit_terms : account_id
  stores |o--o{ customers : store_id
  users |o--o{ customers : user_id
  payment_obligations |o--o| payment_allocations : obligation_id
  payments |o--o{ payment_allocations : payment_id
  credit_accounts |o--o{ payment_obligations : account_id
  purchases |o--o{ payment_obligations : purchase_id
  stores |o--o{ payment_obligations : store_id
  credit_accounts ||--o{ payments : account_id
  users |o--o{ payments : actor_id
  stores ||--o{ payments : store_id
  stores |o--o{ products : store_id
  products |o--o{ purchase_items : product_id
  purchases |o--o{ purchase_items : purchase_id
  credit_accounts ||--o{ purchases : account_id
  users |o--o{ purchases : actor_id
  stores ||--o{ purchases : store_id
  stores |o--o{ store_memberships : store_id
  users |o--o{ store_memberships : user_id
  users |o--o{ support_tickets : user_id
```

---

<a id="fuente-09"></a>

## 9. Modelo financiero

Documento integrado: `docs/modelo-financiero.md`.

### Modelo financiero

#### Convenciones y glosario

El precio contado es el valor del producto sin financiamiento. El precio de lista al crédito es un dato comercial independiente; no constituye automáticamente el principal de una nueva operación con intereses. La política FinancingPolicy utiliza el precio contado como capital P y conserva ambos precios en el ítem histórico. El capital de las pruebas se determina explícitamente mediante productos cuyos precios suman S/ 164,00.

La línea de crédito es el máximo capital pendiente autorizado. Crédito utilizado = capital pendiente original + gracia capitalizada pendiente. Crédito disponible = límite - utilizado. No consumen línea los intereses compensatorios futuros ni la mora. La amortización libera únicamente capital. El estado de cuenta reúne compras, obligaciones y pagos sin confundir capital con total exigible.

Los importes se representan con BigDecimal. MathContext de 34 cifras significativas y HALF_UP; importes monetarios a 2 decimales. Las tasas porcentuales se dividen entre 100. Las tasas equivalentes se conservan con más de 7 decimales; la presentación no alimenta el cálculo.

La convención es **30E/360 con todos los finales de mes normalizados a 30, incluido febrero**. Cada fecha aporta día 30 si es fin de mes; en otro caso se usa min(día,30). La diferencia es 360*(año2-año1)+30*(mes2-mes1)+día2-día1. Por ejemplo, 28/02/2026 a 31/03/2026 = 30 días comerciales. Es una convención académica explícita; no equivale a días naturales ni se afirma que sea idéntica a toda variante europea/ISDA. La hora opera en America/Lima y determina el ciclo, no fracciones de día financiero.

#### 4.1 Conversión de tasas

Efectiva de D días: i(d)=(1+i(D))^(d/D)-1. Nominal j de D días con capitalización cada c días: m=D/c; i(d)=(1+j/m)^(d/c)-1. D y c deben ser compatibles, enteros y positivos; c divide a D. TEA=i(360), TEM=i(30), TED=i(1). El mismo algoritmo convierte tasas compensatorias y moratorias. La biblioteca big-math ejecuta la potenciación decimal; las fórmulas permanecen visibles en InterestRateConverter.

#### 4.2 Ciclo y calendario

Compra <= fecha-hora de corte pertenece al ciclo actual. Una compra posterior pertenece al siguiente mes. Se limita el día de corte al último del mes. Se obtiene el día de pago del mes del corte y, si precede al corte, del siguiente mes. Las cuotas siguientes usan YearMonth y el día mensual pactado; no se suman literalmente 30 días calendario. El límite de corte 23:59 corresponde a 23:59:00 cuando no se especifican segundos.

#### 4.3 Gracia total

d=days30_360(compra,pagoCiclo); Igracia=round(P*i(d),2); Pg=P+Igracia. Para cuotas, el periodo cero es el final de gracia y la primera cuota vence un mes después. Para pago único no se capitaliza gracia en la línea: el interés se muestra como compensatorio de la obligación.

#### 4.4 Método francés

C=Pg*[TEM*(1+TEM)^n]/[(1+TEM)^n-1]. Para TEM=0: C=Pg/n. Cada periodo utiliza interés=round(saldoInicial*TEM,2), amortización=C-interés y saldoFinal=saldoInicial-amortización. La última amortización equivale a todo el saldo inicial y la cuota final se ajusta. Se impide amortización negativa.

#### 4.5 Pago único

Icomp=round(P*((1+TEA)^(d/360)-1),2); monto=P+Icomp. Se registra una obligación con fecha de pago del ciclo y se conserva la tasa pactada.

#### 4.6 Mora

dMora=max(0,days30_360(vencimiento,pagoReal)); Imora=round(M*((1+TEAm)^(dMora/360)-1),2). M es el importe de la obligación vencida, incluyendo su compensatorio, conforme al enunciado académico. No se aplican intereses moratorios a cuotas futuras ni a obligaciones pagadas. La tasa proviene de termsJson de la compra, nunca de la versión actual del cliente.

#### 4.7 Cronograma y cierre

Cada obligación conserva número, fecha, saldo inicial, interés, capital, cuota, saldo final y estado. El cierre persiste una instantánea JSON por cuenta y corte; una restricción única evita duplicaciones. El proceso programado corre cada minuto y recupera cortes pendientes de compras. La acción manual permite la demostración con reloj simulado.

#### 4.8 Pago y rendimiento

La liquidación ordinaria comprende **todas** las obligaciones pendientes con vencimiento <= fecha operativa. Se exige importe exacto, sin pagos parciales ni excesos. PaymentAllocationCalculator aplica mora, compensatorio y capital en ese orden; se registra cada concepto y cada obligación cancelada. El prepago de capital es un procedimiento distinto que no está implementado.

El rendimiento contractual se obtiene resolviendo -P+Σ(Ck/(1+r)^(dk/360))=0 mediante bisección decimal con expansión del intervalo para no limitar artificialmente tasas elevadas. Los flujos se sitúan en las fechas contratadas y el desembolso en la compra. No se incorporan costos, ingresos de venta al contado ni mora; no se deduce rentabilidad global. El cálculo requiere flujos posteriores al desembolso.

#### Casos de control

TNA 24% mensual: TEM 2%; P=164,00; gracia=19 días; Pg=166,07. Cuotas 57,59; 57,59; 57,58; total 172,76. Vencimientos 25/11/2026, 25/12/2026 y 25/01/2027. Periodo cero 25/10/2026. Pago 06/12/2026: 11 días comerciales, mora a TEA 35% = 0,53; liquidación 58,12; capital futuro 111,80. La tasa moratoria es exclusivamente un dato de prueba.

---

<a id="fuente-10"></a>

## 10. Pseudocódigo financiero

Documento integrado: `docs/pseudocodigo-financiero.md`.

### Capítulo 4 — pseudocódigo corregido

#### 4.1 Conversión y normalización de tasas

```text
CONVERTIR(tasaPorcentual, tipo, D, c, d):
  validar porcentaje >= 0, D entre 1 y 360, d >= 0
  tasaDecimal = tasaPorcentual / 100
  SI tipo = EFECTIVA: retornar (1+tasaDecimal)^(d/D)-1
  validar c > 0 Y D mod c = 0
  m = D/c
  retornar (1+tasaDecimal/m)^(d/c)-1
```

#### 4.2 Evaluación de compra, corte y pago

```text
mes = mesCalendario(fechaHoraCompra)
corte = fechaLimitadaAlFinDeMes(mes,diaCorte) + horaCorte
SI compra > corte: mes = mes+1; recalcular corte
pago = fechaLimitadaAlFinDeMes(mes,diaPago)
SI pago < fecha(corte): pago = fechaLimitadaAlFinDeMes(mes+1,diaPago)
d = diferenciaComercial(compra.fecha,pago)
```

#### 4.3 Periodo de gracia y capitalización

```text
interesGracia = redondear(P*CONVERTIR(tasaCompensatoria,d),2,HALF_UP)
Pg = P+interesGracia
periodoCero = pagoDelCiclo
```

#### 4.4 Cuotas por método francés

```text
TEM = CONVERTIR(tasaCompensatoria,30)
SI TEM=0: C=redondear(Pg/n,2)
SINO: C=redondear(Pg*TEM*(1+TEM)^n/((1+TEM)^n-1),2)
saldo=Pg
PARA k=1..n:
  fechaVencimiento=diaPactadoDelMes(periodoCero.mes+k)
  interes=redondear(saldo*TEM,2)
  amortizacion=SI k=n ENTONCES saldo SINO min(C-interes,saldo)
  validar amortizacion>=0
  cuota=amortizacion+interes
  saldoFinal=saldo-amortizacion
  agregarFila(k,fechaVencimiento,saldo,interes,amortizacion,cuota,saldoFinal)
  saldo=saldoFinal
```

#### 4.5 Interés compensatorio de pago único

```text
I=redondear(P*CONVERTIR(tasaCompensatoria,diasCompraPago),2)
obligacion=(pagoDelCiclo,capital=P,interes=I,importe=P+I)
```

#### 4.6 Interés moratorio

```text
diasMora=max(0,diferenciaComercial(vencimiento,fechaRealPago))
tasaMora=condicionesHistoricasDeCompra.penalty
mora=redondear(obligacionPendiente.importe*CONVERTIR(tasaMora,diasMora),2)
```

#### 4.7 Listado y cronograma

Las filas se generan en orden de cuota. Las compras se listan por fecha e identificador. Cada cierre guarda las compras del corte y sus obligaciones como instantánea; una clave única cuenta/corte evita repetición.

#### 4.8 Proceso consolidado

```text
REGISTRAR_COMPRA(usuario,tienda,cuenta,items,modalidad,n,clave):
  iniciar transaccion
  autorizar usuario,tienda,cuenta
  bloquear Y refrescar cuenta
  SI existe clave: verificar hash; retornar compra existente
  leer condiciones vigentes
  validar cliente activo, productos de tienda, monedas, modalidad y cantidades
  P=sum(redondear(precioContadoHistorico*cantidad,2))
  calcular ciclo, gracia, tasas equivalentes y obligaciones
  validar plazo, limite vigente de tasas y usado+capitalCapitalizado<=limite
  guardar compra con condiciones historicas y sus items
  guardar obligaciones; incrementar usado; guardar auditoria
  confirmar transaccion; retornar compra

REGISTRAR_PAGO(usuario,tienda,cuenta,recibido,medio,clave):
  iniciar transaccion; autorizar; bloquear Y refrescar cuenta
  SI existe clave: verificar hash; retornar pago existente
  fechaRealPago=relojOperativoLima
  obtener todas las obligaciones pendientes con vencimiento<=fechaRealPago
  calcular mora con tasa historica por obligacion
  exigir recibido=sum(mora+compensatorio+capital), mayor a cero
  imputar mora, despues compensatorio, despues capital
  guardar pago y asignaciones; marcar obligaciones pagadas
  disminuir usado por capital amortizado; impedir saldo negativo
  guardar auditoria; confirmar transaccion; retornar pago
```

---

<a id="fuente-11"></a>

## 11. Recorridos completos de compra y pago

Documento integrado: `docs/trazabilidad-operaciones.md`.

### Recorrido completo de las operaciones

#### Compra

El usuario confirma en `PointOfSaleComponent.confirm`, en [point-of-sale.component.ts](../frontend/src/app/sales/point-of-sale.component.ts). El componente envía identificadores, cantidades, modalidad y plazo mediante [ApiService.post](../frontend/src/app/core/api.service.ts), con `Idempotency-Key`. El precio y las condiciones financieras definitivas se obtienen del servidor.

`POST /api/stores/{storeId}/sales` llega a [SalesController.purchase](../backend/src/main/java/pe/fiadoya/sales/api/SalesController.java). Bean Validation valida el DTO; Spring Security comprueba JWT, sesión y CSRF. [SalesService.purchase](../backend/src/main/java/pe/fiadoya/sales/application/SalesService.java) autoriza tienda y cuenta, bloquea/refresca la cuenta, comprueba la clave, valida productos y condiciones, aplica [FinancingPolicy](../backend/src/main/java/pe/fiadoya/sales/domain/FinancingPolicy.java) e invoca el motor puro.

[FinancialCalculationService.calculate](../backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java) coordina tasas, ciclo, gracia, interés y cronograma. La capa de aplicación registra `purchases`, `purchase_items`, `payment_obligations`, actualiza `credit_accounts.used` y agrega `audit_logs` mediante [Data](../backend/src/main/java/pe/fiadoya/shared/infrastructure/Data.java). Una transacción confirma todo o revierte todo. La respuesta contiene la compra con su ID; Angular actualiza las cuentas y comunica el registro.

```mermaid
sequenceDiagram
  actor Comercio
  participant UI as PointOfSaleComponent
  participant HTTP as ApiService
  participant API as SalesController
  participant App as SalesService
  participant Math as FinancialCalculationService
  participant Repo as Data/JPA
  participant DB as MySQL
  Comercio->>UI: Confirmar simulación
  UI->>HTTP: post(payload, Idempotency-Key)
  HTTP->>API: POST /stores/{storeId}/sales + cookie + CSRF
  API->>App: purchase(storeId, request, key)
  App->>Repo: Autorizar; bloquear y refrescar cuenta
  Repo->>DB: SELECT FOR UPDATE
  App->>App: Validar productos, moneda, plazo, tasa y línea
  App->>Math: calculate(principal, fecha, condiciones, modalidad, plazo)
  Math-->>App: capital, gracia y cronograma
  App->>Repo: Guardar compra, ítems, obligaciones, saldo y auditoría
  Repo->>DB: INSERT/UPDATE + COMMIT
  API-->>HTTP: Compra registrada con ID
  HTTP-->>UI: Mostrar confirmación y actualizar recursos
```

#### Liquidación y pago

[AccountComponent.load](../frontend/src/app/accounts/account.component.ts) consulta `GET /api/stores/{storeId}/accounts/{id}/quote`. [PaymentController.quote](../backend/src/main/java/pe/fiadoya/payments/api/PaymentController.java) delega a [PaymentService.quote](../backend/src/main/java/pe/fiadoya/payments/application/PaymentService.java). Se consultan obligaciones no pagadas con vencimiento hasta la fecha operativa y se calcula mora usando la instantánea de la compra.

Después de confirmar la recepción del dinero, `AccountComponent.pay` envía `POST /api/stores/{storeId}/payments`. `PaymentService.pay` vuelve a calcular la liquidación bajo bloqueo de cuenta: la cotización visible no se acepta ciegamente como monto definitivo. [PaymentAllocationCalculator.allocate](../backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java) exige importe exacto y descompone mora, compensatorio y capital.

Se insertan `payments` y `payment_allocations`, se marcan obligaciones pagadas, se disminuye la línea utilizada por el capital amortizado y se registra auditoría. La respuesta incluye pago, componentes y saldo posterior. La clave de operación se conserva durante reintentos de transporte y las restricciones únicas impiden cancelaciones duplicadas.

```mermaid
sequenceDiagram
  actor Comercio
  participant UI as AccountComponent
  participant HTTP as ApiService
  participant API as PaymentController
  participant App as PaymentService
  participant Math as LateInterest / PaymentAllocation
  participant DB as Data/JPA y MySQL
  UI->>HTTP: Consultar quote
  HTTP->>API: GET /accounts/{id}/quote
  API->>App: quote(storeId, accountId)
  App->>DB: Obligaciones exigibles y condiciones históricas
  App->>Math: Mora por obligación vencida
  API-->>UI: Desglose de liquidación
  Comercio->>UI: Confirmar recepción exacta
  UI->>HTTP: post(payment, Idempotency-Key)
  HTTP->>API: POST /payments + cookie + CSRF
  API->>App: pay(storeId, input, key)
  App->>DB: Bloquear/refrescar cuenta; revisar clave
  App->>App: Recalcular deuda exigible
  App->>Math: allocate(recibido,mora,interés,capital)
  Math-->>App: Imputación completa
  App->>DB: Pago, asignaciones, obligaciones pagadas y saldo + COMMIT
  API-->>UI: ID de pago y capital pendiente
```

---

<a id="fuente-12"></a>

## 12. Decisiones técnicas y diferencias con el primer hito

Documento integrado: `docs/decisiones-tecnicas.md`.

### Decisiones técnicas y contradicciones

| Tema | Evidencia y decisión | Consecuencia |
|---|---|---|
| Fuentes privadas | Se mantiene reference/, como fue recibido; también se ignora references/ | Ninguna referencia académica ni extracción se publica |
| Periodo cero | El informe parcial muestra 06/10 con capital que recién existe al fin de gracia | Se corrige a 25/10/2026 |
| Fecha de mora | Una entrada del informe dice 06/11 aunque la validación dice 06/12 y exige 11 días | Se usa 06/12/2026; no se altera la fórmula |
| Precio base | El informe utiliza lista crédito y también calcula intereses explícitos | FinancingPolicy utiliza contado; ambos precios se conservan. El caso académico aporta 164 explícitamente |
| Día comercial | El enunciado fija 360/30 pero no una variante detallada | Se normalizan todos los finales de mes a 30 y se prueba febrero |
| Corte | Se compara fecha-hora, no únicamente el día | Igualdad exacta incluida en ciclo actual |
| Línea | Se distingue capital capitalizado de compensatorio futuro y mora | Se libera línea al amortizar capital |
| Historia | La observación del profesor exige tasas pactadas por compra | credit_terms append-only y purchases.terms_json autocontenido |
| Tablas lógicas | Roles cerrados como enum textual; imagen única en products.image_url; cronogramas integrados en payment_obligations | Se evita duplicar tablas sin necesidad; las FK y restricciones están en Flyway |
| Sesión | JWT firmado en cookie HttpOnly, sesión persistida y CSRF | No se guarda JWT en localStorage; logout revoca sesiones del usuario |
| Roles mixtos | Un administrador puede ser cliente de un comercio que no administra | La membresía se comprueba por comercio; sin ella solo puede consultar su propia cuenta. La interfaz adapta el menú al comercio activo |
| Concurrencia | Una prueba detectó entidad cargada antes del bloqueo | Data.lock refresca bajo bloqueo y se utiliza READ_COMMITTED |
| Frontend | Angular 21 utiliza detección zoneless | Los componentes notifican con ChangeDetectorRef.markForCheck al terminar operaciones asíncronas |
| Proxy | Nginx podía conservar IP anterior al recrear backend | Resolución DNS de Docker con renovación cada 10 segundos |
| Persistencia | JPA usa entidades explícitas y repositorio Data | No se generan interfaces vacías por tabla; servicios transaccionales separados del cálculo |
| Cierre | Instantáneas inmutables por cuenta/corte | El cierre es idempotente; el reloj demo es global al proceso y se reinicia al reiniciar API |

#### Alcance normativo

La Ley 31143 regula protección frente a usura y modifica normas sobre intereses. Se incorpora una administración de límites por moneda, concepto, fuente y vigencia; no se fija una tasa normativa permanente. La selección y verificación de la fuente corresponde al responsable del despliegue.

La prohibición de pagos parciales corresponde al flujo académico de deudas exigibles y no equivale a negar el derecho de prepago. No se implementa reestructuración por prepago ni se declara cumplimiento integral para explotación comercial. La gracia capitalizada y la base de mora se conservan por exigencia del enunciado y requieren evaluación legal antes de uso real. No se extrapola automáticamente la normativa SBS de entidades supervisadas a cualquier comercio.

Fuentes primarias consultadas el 24/11/2026:
- [Ley 31143, Diario Oficial El Peruano](https://busquedas.elperuano.pe/dispositivo/NL/1936151-1/).
- [Código de Protección y Defensa del Consumidor](https://busquedas.elperuano.pe/dispositivo/NL/538113-1).
- [SBS: derechos durante la vigencia del crédito](https://www.sbs.gob.pe/usuarios/aprende-con-la-sbs/durantelavigenciadelcredito).
- [Compatibilidad oficial de Angular](https://angular.dev/reference/versions).
- [Requisitos de Spring Boot 3.5](https://docs.spring.io/spring-boot/3.5/system-requirements.html).

Estas referencias sustentan las limitaciones y decisiones; no constituyen un dictamen de cumplimiento ni validación de valores normativos actuales.

---

<a id="fuente-13"></a>

## 13. Matriz de trazabilidad de requisitos

Documento integrado: `docs/matriz-trazabilidad.md`.

### Matriz de trazabilidad

Requisito / observación | Módulo y archivo real | Prueba / evidencia
---|---|---
Registro, acceso y roles | iam/api/AuthController.java; iam/infrastructure/SecurityConfig.java | WorkflowIntegrationTest.publicRegistrationCannotEscalateRoleAndLoginLogoutWorks; E2E
Multitienda y privacidad | iam/application/Access.java | WorkflowIntegrationTest.anotherStoreAndAnotherCustomerCannotReadAccount
Comercios y administradores | stores/api/StoreController.java | E2E; demo-seed
Clientes y condiciones | customers/api/CustomerController.java; accounts/application/CreditService.java | E2E; cambio de tasas en integración
Productos y dos precios | catalog/api/ProductController.java; sales/domain/FinancingPolicy.java | E2E; compra de múltiples ítems
Ayuda en TODOS los campos, profesor | frontend/src/app/shared/field.component.ts; core/form-definitions.ts | 05-ayuda-por-campo.png; comprobación de cobertura de campos
Tasas pactadas por compra, profesor | sales/application/SalesService.java; purchases.terms_json | completeAcademicPurchaseAndLatePaymentArePersistedAndIdempotent
Pseudocódigo coherente, profesor | docs/pseudocodigo-financiero.md; finance/domain | Pruebas individuales por calculador
Línea de crédito y concurrencia | shared/infrastructure/Data.java; SalesService.java | concurrentPurchasesCannotExceedCreditLimit
Mora nominal o efectiva, profesor | finance/domain/InterestRateConverter.java; LateInterestCalculator.java | LateInterestCalculatorTest
Pago y prelación | payments/application/PaymentService.java; PaymentAllocationCalculator.java | integración y E2E; 09-pago-saldo.png
Persistencia de todo el proceso | shared/infrastructure/Model.java; db/migration | Testcontainers; sql-evidence.sql; evidencia SQL
Cierre y listado al corte | reporting/application/CycleService.java; CycleScheduler.java | generación demo; prueba de idempotencia de cierre
Rendimiento, ABET logro del curso | reporting/domain/EffectiveYieldCalculator.java; frontend/reporting/yield.component.ts | flujos contractuales y prueba de rendimiento
Conectividad, semana15 | docker-compose.yml; frontend/nginx.conf | compose ps y construcción real
Identificar, formular y resolver, ABET/ICACIT A/E | requerimientos.md; modelo-financiero.md; guia-sustentacion-codigo.md | casos numéricos, pruebas y decisiones documentadas
Gestión y decisiones económicas, ICACIT L | PROGRESS.md; decisiones-tecnicas.md; rendimiento contractual | registro real de avances; no se inventan esfuerzo, costos o reuniones
Legal, usura, observación docente | decisiones-tecnicas.md; interest_rate_limits | fuentes oficiales y limitaciones explícitas; validación legal pendiente
Registro de apoyo IA, enunciado | registro-apoyo-ia.md | declaración de implementación asistida; datos humanos por completar

---

<a id="fuente-14"></a>

## 14. Guía de sustentación del código

Documento integrado: `docs/guia-sustentacion-codigo.md`.

### Guía de sustentación del código fuente

El proyecto se organiza en frontend (presentación), backend (API, aplicación, dominio y persistencia), infrastructure (referencias de despliegue), scripts (demostración y evidencia), tests (índice) y docs (informe). El módulo matemático puro no inicia Spring ni consulta MySQL.

#### Tabla de trazabilidad del Capítulo 4

Apartado del informe | Fórmula | Archivo fuente | Clase | Método | Archivo de prueba
---|---|---|---|---|---
4.1 | i(d)=(1+i)^(d/D)-1; nominal (1+j/(D/c))^(d/c)-1 | [InterestRateConverter.java](../backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java) | InterestRateConverter | effectiveRate | [InterestRateConverterTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java)
4.2 | 360 Δaño + 30 Δmes + Δdía normalizado | [CommercialDayCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java) | CommercialDayCalculator | between | [CommercialDayCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java)
4.2 | compra <= corte; pago >= fecha del corte | [BillingCycleCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java) | BillingCycleCalculator | calculate | [BillingCycleCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java)
4.3 | Pg=P+round(P*i(d),2) | [GracePeriodCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java) | GracePeriodCalculator | calculate | [GracePeriodCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java)
4.4 y 4.7 | C=Pg*i*(1+i)^n/((1+i)^n-1) | [FrenchAmortizationCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java) | FrenchAmortizationCalculator | installment; schedule | [FrenchAmortizationCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java)
4.5 | I=P*i(d) | [CompensatoryInterestCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java) | CompensatoryInterestCalculator | calculate | [CompensatoryInterestCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java)
4.6 | M*((1+TEAm)^(max(0,d)/360)-1) | [LateInterestCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java) | LateInterestCalculator | calculate | [LateInterestCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java)
4.8 | recibido=mora+interés+capital | [PaymentAllocationCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java) | PaymentAllocationCalculator | allocate | [PaymentAllocationCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java)
4.8 | coordinación de 4.1–4.7 | [FinancialCalculationService.java](../backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java) | FinancialCalculationService | calculate | [FinancialCalculationServiceTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java)

#### InterestRateConverter

El apartado 4.1 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java`, método `effectiveRate`. La fórmula es i(d)=(1+i)^(d/D)-1; nominal (1+j/(D/c))^(d/c)-1. Ejemplo explícito: 24% TNA mensual → TEM 0.02. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=InterestRateConverterTest test`; no requiere base de datos ni levantar la aplicación.

#### CommercialDayCalculator

El apartado 4.2 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`, método `between`. La fórmula es 360 Δaño + 30 Δmes + Δdía normalizado. Ejemplo explícito: 25/11/2026 a 06/12/2026 → 11 días. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=CommercialDayCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### BillingCycleCalculator

El apartado 4.2 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java`, método `calculate`. La fórmula es compra <= corte; pago >= fecha del corte. Ejemplo explícito: 06/10/2026 → corte 15/10, pago 25/10. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=BillingCycleCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### GracePeriodCalculator

El apartado 4.3 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java`, método `calculate`. La fórmula es Pg=P+round(P*i(d),2). Ejemplo explícito: 164.00, 19 días → 166.07. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=GracePeriodCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### FrenchAmortizationCalculator

El apartado 4.4 y 4.7 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`, método `installment; schedule`. La fórmula es C=Pg*i*(1+i)^n/((1+i)^n-1). Ejemplo explícito: 166.07, TEM .02, n=3 → 57.59,57.59,57.58. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### CompensatoryInterestCalculator

El apartado 4.5 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java`, método `calculate`. La fórmula es I=P*i(d). Ejemplo explícito: 164.00, 19 días, TNA24% mensual → 2.07. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=CompensatoryInterestCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### LateInterestCalculator

El apartado 4.6 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java`, método `calculate`. La fórmula es M*((1+TEAm)^(max(0,d)/360)-1). Ejemplo explícito: 57.59, TEAm35%, 11 días → 0.53. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=LateInterestCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### PaymentAllocationCalculator

El apartado 4.8 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java`, método `allocate`. La fórmula es recibido=mora+interés+capital. Ejemplo explícito: 58.12 → .53 mora,3.32 interés,54.27 capital. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=PaymentAllocationCalculatorTest test`; no requiere base de datos ni levantar la aplicación.

#### FinancialCalculationService

El apartado 4.8 se localiza directamente en `backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java`, método `calculate`. La fórmula es coordinación de 4.1–4.7. Ejemplo explícito: 164.00 → total172.76 y saldo final0.00. La explicación de entradas, unidades, periodicidad, convención de días, precisión y casos especiales se encuentra en el JavaDoc del método.

La prueba individual se ejecuta con `mvn -f backend/pom.xml -Dtest=FinancialCalculationServiceTest test`; no requiere base de datos ni levantar la aplicación.

#### Preguntas técnicas para la exposición

**¿Por qué BigDecimal?** Evita usar representación binaria aproximada como tipo principal de dinero y tasas. La precisión intermedia es 34 y los importes se redondean con HALF_UP a 2 decimales. big-math ejecuta la potencia fraccionaria, mientras la conversión y la fórmula permanecen visibles.

**¿Por qué la primera cuota no vence el 25/10?** Ese día termina la gracia total y constituye el periodo cero. El método francés vencido comienza un periodo mensual después, el 25/11.

**¿Por qué la última cuota es distinta?** Los intereses y cuotas se redondean por periodo. La última amortiza todo el saldo pendiente, por lo que garantiza cero sin dejar residuos.

**¿Por qué no se usa precio lista como principal?** FinancingPolicy centraliza el precio contado como base y conserva lista crédito como referencia independiente; se evita financiar intereses ya incluidos. El caso de control define 164 explícitamente.

**¿Qué cambia si se actualiza la tasa del cliente?** Se agrega una nueva versión en credit_terms. La compra conserva termsJson; la mora utiliza esa instantánea. WorkflowIntegrationTest cambia tasas y comprueba que la liquidación sigue siendo 58.12.

**¿Cómo se impide exceder el límite con dos compras simultáneas?** Se bloquea y refresca la cuenta dentro de una transacción; solo una operación puede validar y actualizar ese saldo a la vez. La prueba concurrente utiliza dos hilos y un límite de 200 frente a compras capitalizadas de 166.07.

**¿Dónde se evita pagar dos veces?** El servicio compara clave y hash de solicitud, bloquea la cuenta y cancela obligaciones completas. La base añade unicidad de clave por tienda y de obligación en payment_allocations.

**¿Qué limita el alcance legal?** La prohibición académica de pagos parciales no reemplaza el derecho de prepago. No se implementa el procedimiento legal de prepago ni se declara cumplimiento integral. Las tasas de prueba no son límites normativos.

**¿Qué es rendimiento contractual?** La tasa que iguala el desembolso con las cuotas fechadas bajo 30/360. No es utilidad, porque no se registran costos del negocio.

**¿Qué hizo la IA?** La participación se encuentra en registro-apoyo-ia.md. El grupo debe completar el puente humano y el porcentaje respecto del trabajo total sin inventar actividades.

Los recorridos completos de ventas y pagos se explican en [trazabilidad-operaciones.md](#fuente-11). Los resultados ejecutados se reportan en [resultados-pruebas.md](#fuente-21).

**¿Ser administrador en una tienda permite leer clientes de otra?** No. `Access.managesStore` exige una membresía en el comercio consultado. Si un administrador también figura como cliente de otra tienda, `Access.account` y `CustomerController.customers` permiten únicamente su cuenta. La prueba `storeAdministratorWhoIsCustomerElsewhereCannotReadOtherCustomersThere` verifica el caso; una E2E comprueba que el menú cambia al modo cliente al seleccionar ese comercio.

---

<a id="fuente-15"></a>

## 15. Guía detallada de sustentación de algoritmos

Documento integrado: `docs/informe/Guia_sustentacion_algoritmos.md`.

### Guía de sustentación de los algoritmos

Las rutas se expresan desde la raíz D:/DB/FiadoYa. El código financiero no requiere controladores ni MySQL para ejecutar sus pruebas unitarias. El Word desarrolla los mismos métodos en 6.3.5; las fechas de los ejemplos pertenecen a la demostración académica.

#### Matriz de localización

Apartado | Algoritmo | Archivo fuente | Clase y método | Archivo de prueba
---|---|---|---|---
4.1 | Conversión de tasas | [backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java](../backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java) | InterestRateConverter.effectiveRate | [backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java)
4.2 | Días comerciales | [backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java) | CommercialDayCalculator.between; normalizedDay | [backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java)
4.2 | Ciclo de corte y pago | [backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java) | BillingCycleCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java)
4.3 | Gracia y capitalización | [backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java) | GracePeriodCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java)
4.4 | Cuota francesa | [backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java) | FrenchAmortizationCalculator.installment | [backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java)
4.4 / 4.7 | Cronograma y ajuste | [backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java) | FrenchAmortizationCalculator.schedule | [backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java)
4.5 | Compensatorio de pago único | [backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java) | CompensatoryInterestCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java)
4.6 | Mora | [backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java) | LateInterestCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java)
4.8 | Prelación | [backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java](../backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java) | PaymentAllocationCalculator.allocate | [backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java)
4.8 | Coordinación | [backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java](../backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java) | FinancialCalculationService.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java](../backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java)

#### Conversión de tasas

- Clase: `InterestRateConverter`; método: `effectiveRate`.
- Ejemplo: TNA 24 %, D=360, c=30, d=30 → 0,02 TEM.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=InterestRateConverterTest test`.

#### Días comerciales

- Clase: `CommercialDayCalculator`; método: `between; normalizedDay`.
- Ejemplo: 25/11/2026 a 06/12/2026 → 11; 28/02 a 31/03 → 30.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=CommercialDayCalculatorTest test`.

#### Ciclo de corte y pago

- Clase: `BillingCycleCalculator`; método: `calculate`.
- Ejemplo: Compra 06/10/2026, corte 15 y pago 25 → pago de ciclo 25/10/2026.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=BillingCycleCalculatorTest test`.

#### Gracia y capitalización

- Clase: `GracePeriodCalculator`; método: `calculate`.
- Ejemplo: P=164,00 y 19 días → interés 2,07; Pg=166,07.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=GracePeriodCalculatorTest test`.

#### Cuota francesa

- Clase: `FrenchAmortizationCalculator`; método: `installment`.
- Ejemplo: Pg=166,07, TEM=0,02 y n=3 → C=57,59.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`.

#### Cronograma y ajuste

- Clase: `FrenchAmortizationCalculator`; método: `schedule`.
- Ejemplo: Cuotas 57,59; 57,59; 57,58. Saldo final 0,00.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`.

#### Compensatorio de pago único

- Clase: `CompensatoryInterestCalculator`; método: `calculate`.
- Ejemplo: 164,00 durante 19 días a TNA 24 % mensual → 2,07.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=CompensatoryInterestCalculatorTest test`.

#### Mora

- Clase: `LateInterestCalculator`; método: `calculate`.
- Ejemplo: 57,59, TEAm 35 % y 11 días → 0,53.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=LateInterestCalculatorTest test`.

#### Prelación

- Clase: `PaymentAllocationCalculator`; método: `allocate`.
- Ejemplo: 58,12 → 0,53 mora + 3,32 compensatorio + 54,27 capital.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=PaymentAllocationCalculatorTest test`.

#### Coordinación

- Clase: `FinancialCalculationService`; método: `calculate`.
- Ejemplo: Compra 164,00 → total 172,76 y periodo cero 25/10/2026.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FinancialCalculationServiceTest test`.

#### Límite de crédito y persistencia

El límite se valida en `backend/src/main/java/pe/fiadoya/sales/application/SalesService.java`, método `prepare`: usado + capitalized <= creditLimit. El registro se coordina en `purchase`. El bloqueo y refresco se encuentran en `shared/infrastructure/Data.java`, método `lock`. La prueba `WorkflowIntegrationTest.concurrentPurchasesCannotExceedCreditLimit` usa dos compras simultáneas y un límite de 200,00; solo una puede consumir 166,07.

#### Orden sugerido para abrir el código

1. `FinanceEngine.java`: tipos, precisión 34 y money con HALF_UP a dos decimales.
2. `InterestRateConverter.java`: porcentaje / 100, tasa periódica y potencia decimal.
3. `CommercialDayCalculator.java` y `BillingCycleCalculator.java`: convención comercial y calendario.
4. `GracePeriodCalculator.java`: capital antes del francés.
5. `FrenchAmortizationCalculator.java`: installment y schedule; ajuste final.
6. `LateInterestCalculator.java` y `PaymentAllocationCalculator.java`: mora y pago exacto.
7. `SalesService.java` / `PaymentService.java`: autorización, condiciones históricas y transacción.
8. `Data.java`, `Model.java` y las migraciones: registros, bloqueos y relaciones.

#### Preguntas técnicas y respuestas fundamentadas

**¿Por qué el periodo cero es 25/10 y no 06/10?** El capital Pg existe después de capitalizar la gracia; la primera cuota vencida ocurre un periodo mensual después.

**¿Se divide cualquier tasa anual entre doce?** No. La nominal se divide por sus capitalizaciones del periodo y la efectiva se convierte mediante potencia. Ambas se normalizan en InterestRateConverter.

**¿Por qué BigDecimal y big-math?** BigDecimal conserva importes/tasas decimales y big-math permite exponentes fraccionarios con MathContext 34. No se utiliza double como representación principal del contrato.

**¿Cómo se trata febrero?** Cada último día de mes se normaliza al día comercial 30; el calendario de vencimientos sigue usando YearMonth y el día pactado.

**¿Por qué la última cuota cambia?** Los intereses y cuotas se redondean por periodo. La última amortización cancela todo el saldo restante y la cuota se calcula como capital más interés de ese periodo.

**¿Qué tasa se utiliza si el cliente la cambia?** La compra conserva Terms en terms_json; PaymentService consulta SalesService.snapshot y no la versión vigente de credit_terms.

**¿Dónde se almacena la mora?** La cotización se calcula al consultar. La mora cancelada queda en payments.penalty y payment_allocations.penalty; no se inserta una fila de deuda cada día.

**¿Por qué un pago de 58,12 libera solo 54,27?** Los otros 3,85 son mora y compensatorio. La línea se libera al amortizar capital.

**¿La FK garantiza por sí sola el aislamiento?** No. Access y los servicios verifican tienda y titularidad. Varias FK son nullable y no hay claves compuestas para todas las combinaciones de tienda.

**¿Cómo se autoriza un administrador que también es cliente de otra tienda?** managesStore exige membresía en el comercio consultado. Sin ella, account y la lista de clientes permiten solo la cuenta vinculada a su usuario.

**¿El JWT es totalmente sin estado?** No. HTTP no usa HttpSession, pero auth_sessions conserva revocación y expiración. El logout revoca sesiones del usuario.

**¿Se desplegó en Ubuntu?** No. Se ejecutó Docker Desktop local y un túnel temporal de Cloudflare. Ubuntu es una propuesta documentada.

**¿El rendimiento es utilidad?** No. EffectiveYieldCalculator iguala el principal con las cuotas fechadas bajo 30/360 y excluye costos del negocio y mora.

#### Ejecución

Las pruebas de calculadores se ejecutan individualmente con Maven y JDK 21, sin Spring ni MySQL. Si se usa el contenedor de herramientas, desde la raíz puede ejecutarse:

```sh
docker compose -f docker-compose.test.yml run --rm tests mvn -B -Dtest=FrenchAmortizationCalculatorTest test
```

La integración completa sí requiere Docker/Testcontainers. Los resultados ya ejecutados están en docs/evidencias/java21-tests.log y resumen-verificacion.json. Este documento no asigna actividades a integrantes ni sustituye su revisión y comprensión del código.

---

<a id="fuente-16"></a>

## 16. Guía de demostración

Documento integrado: `docs/guia-demostracion.md`.

### Guía de demostración reproducible

#### Preparación

Desde la raíz: `node scripts/setup-env.cjs`, `docker compose up --build -d`, `node scripts/demo-seed.cjs`. La aplicación queda en http://localhost:4200. Las credenciales de plataforma están en .env y las de usuarios ficticios en .local/demo-credentials.json. Nunca deben publicarse. El script no imprime contraseñas.

Se generan dos tiendas de distinto giro, administradores separados, cuatro cuentas, cinco productos, cuatro compras y un pago. Un cliente tiene cuenta en ambos establecimientos. La ejecución conserva un marcador local para no repetir la carga completa.

#### Recorrido

Se presenta el problema y el modelo financiero; después se muestra el sistema. Se registra un nuevo usuario, se inicia sesión y la plataforma le asigna un comercio. El administrador registra dos productos a 52 y 60 soles, crea un cliente con TNA 24% mensual, corte 15 a 23:59 y pago 25, plazo 3 y mora efectiva anual 35% de prueba. Con reloj 06/10/2026 10:38 se registran 2 unidades del primer producto y 1 del segundo.

La simulación debe mostrar capital 164,00; gracia 19 días; capital capitalizado 166,07; cuotas 57,59, 57,59 y 57,58. La plataforma cambia el reloj a 06/12/2026 10:00; la liquidación de la primera cuota debe ser 58,12 y el saldo posterior 111,80. Las cuotas futuras no generan mora.

Se consulta el cronograma, el CSV y los registros SQL con scripts/sql-evidence.sql. Se cambia la tasa del cliente para demostrar que la compra conserva su copia histórica. Se ingresa como administrador de la otra tienda y como cliente para demostrar aislamiento. Se abre Swagger y se ejecuta una prueba individual del algoritmo francés.

#### Presentación semana 15

La guía recibida dispone 20 minutos y 5 de preguntas: aproximadamente 4 de resumen del primer hito, 4 de desarrollo técnico y 12 de demostración. Deben cubrirse conectividad, base de datos, código, ayuda y pruebas. La exposición y las respuestas individuales corresponden a los integrantes; no se inventa evidencia de participación humana.

La preparación del video, presentación y documentos finales editables de entrega académica corresponde a una actividad posterior del equipo; no se afirma que estos materiales hayan sido producidos en esta implementación.

---

<a id="fuente-17"></a>

## 17. Operación y despliegue

Documento integrado: `docs/despliegue.md`.

### Instalación y despliegue

#### Ejecución local reproducible

Requisitos: Docker con Compose y Node.js 24 para scripts. Se ejecuta desde la raíz del repositorio:

```sh
node scripts/setup-env.cjs
docker compose up --build -d
docker compose ps
node scripts/demo-seed.cjs
```

La URL local es http://localhost:4200. Swagger: http://localhost:4200/swagger-ui/index.html. La base no publica puertos. El volumen mysql_data conserva los registros al recrear contenedores. `docker compose down` conserva el volumen; no se debe agregar -v si se desea preservar información.

El administrador inicial se crea solo si no existe un PLATFORM_ADMIN y se suministran BOOTSTRAP_EMAIL y BOOTSTRAP_PASSWORD de 12–72 caracteres. setup-env genera valores aleatorios locales; no incluye credenciales privadas en Git. Después de inicializar se pueden vaciar las variables de bootstrap conservando JWT_SECRET y las contraseñas de base de datos.

Para desarrollo, npm ci y npm start dentro de frontend, con backend en localhost:8080 y proxy.conf.json. El backend local requiere Java 21, Maven 3.9.11, MySQL accesible localmente mediante un entorno de desarrollo explícito y variables DB_URL, DB_USER, DB_PASSWORD y JWT_SECRET. La configuración Compose no expone MySQL por defecto.

#### VM Ubuntu propuesta

Se instala Docker Engine con Compose, se copia el repositorio sin referencias privadas y se ejecuta el mismo procedimiento. Se establece APP_PROFILE=default, se usan secretos propios, se restringe .env con permisos 600 y se configura HTTP_BIND según el proxy TLS elegido. La publicación de producción requiere dominio y certificado TLS reales no suministrados. El proxy debe preservar X-Forwarded-Proto para cookies Secure.

No se ha desplegado en una VM remota. No se han adquirido servicios ni certificados. El despliegue demostrado es Docker Desktop local. Como dimensionamiento inicial propuesto, no medido mediante carga, se recomiendan 2 vCPU, 4 GB RAM y 10 GB de disco disponible; las compilaciones pueden necesitar más memoria. No se afirman capacidades de usuarios concurrentes no medidas.

#### Operación

Se verifica salud con docker compose ps y docker compose logs. Antes de actualizar se realiza copia de seguridad. En Windows, scripts/backup.ps1 guarda un volcado sin poner la contraseña en la línea de comandos; en Ubuntu se ejecuta `sh scripts/backup.sh`. La restauración debe ensayarse en una base separada antes de producción. Las migraciones no se editan una vez aplicadas: los cambios nuevos se agregan como versiones Flyway.

Los secretos y las credenciales ficticias están excluidos de Git. Se requiere rotación de secretos, política de copias, TLS, supervisión y revisión de normativa antes de cualquier uso comercial.

---

<a id="fuente-18"></a>

## 18. Organización de infraestructura

Documento integrado: `infrastructure/README.md`.

### Infraestructura

La definición ejecutable está en [docker-compose.yml](../docker-compose.yml), los Dockerfiles en cada aplicación y el proxy en [frontend/nginx.conf](../frontend/nginx.conf).

MySQL utiliza una red interna y un volumen persistente. Solo Nginx publica un puerto local. Las variables se describen en [.env.example](../.env.example); los secretos reales se generan localmente y no se versionan.

El procedimiento para una VM Ubuntu está en [docs/despliegue.md](#fuente-17). La VM remota no ha sido creada ni desplegada.

---

<a id="fuente-19"></a>

## 19. Plan de pruebas

Documento integrado: `docs/plan-de-pruebas.md`.

### Plan de pruebas

Las pruebas unitarias de finance/domain se ejecutan sin Spring ni MySQL. Cada algoritmo tiene su archivo de prueba. Se utilizan resultados numéricos explícitos, no datos leídos desde pantallas. WorkflowIntegrationTest inicia MySQL 8.4.7 mediante Testcontainers y ejecuta migraciones reales; no emplea H2.

La integración verifica compra multiproducto, condiciones históricas tras cambio de tasas, cronograma, mora, pago insuficiente, repetición idempotente, persistencia, varias obligaciones exigibles, monedas/modalidades, autorización y concurrencia. Playwright prueba el flujo visual de registro, login, asignación, catálogo, clientes, venta, cronograma, pago, CSV, soporte, portal del cliente y Swagger.

Ejecución desde la raíz con Maven instalado: `mvn -f backend/pom.xml test -Dapi.version=1.44`. En PowerShell se escribe el argumento entre comillas: `'-Dapi.version=1.44'`. Docker debe estar disponible para integración. Para un algoritmo: `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`.

Frontend: `cd frontend`, `npm ci`, `npm run build -- --configuration production`, `npx playwright install chromium`, `npx playwright test`. Las E2E requieren Compose activo, .env local y datos generados por demo-seed. Crean un comercio ficticio adicional en cada ejecución; no deben apuntar a producción.

La ejecución con Java 21 puede realizarse con el perfil tools de docker-compose.test.yml. Los resultados reales y las limitaciones se registran en resultados-pruebas.md; este plan no implica que toda prueba haya pasado.

---

<a id="fuente-20"></a>

## 20. Organización de pruebas

Documento integrado: `tests/README.md`.

### Pruebas

- Unitarias: [backend/src/test/java/pe/fiadoya/finance/domain](../backend/src/test/java/pe/fiadoya/finance/domain).
- Integración MySQL/Testcontainers: [WorkflowIntegrationTest.java](../backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java).
- Navegador: [frontend/e2e/workflow.spec.ts](../frontend/e2e/workflow.spec.ts).
- Ejecución con Java 21: `docker compose -f docker-compose.test.yml run --rm tests`.
- Resultados y límites verificados: [docs/resultados-pruebas.md](#fuente-21).

---

<a id="fuente-21"></a>

## 21. Resultados de pruebas ejecutadas

Documento integrado: `docs/resultados-pruebas.md`.

### Resultados de verificación

Las evidencias se obtuvieron en la sesión del 24/11/2026, zona America/Lima. El entorno ejecutado es Docker Desktop local; no una VM remota. Los números siguientes se extraen de reportes reales, no de expectativas del plan.

#### Backend y motor financiero

JUnit registró **37 pruebas**, 0 fallos, 0 errores y 0 omitidas. Java de ejecución: 21.0.9. MySQL de integración: 8.4.7 mediante Testcontainers. Se aplicaron ambas migraciones Flyway. El log reproducible está en [java21-tests.log](evidencias/java21-tests.log).

Clase | Pruebas | Fallos | Errores
---|---|---|---
pe.fiadoya.finance.domain.BillingCycleCalculatorTest | 3 | 0 | 0
pe.fiadoya.finance.domain.CommercialDayCalculatorTest | 3 | 0 | 0
pe.fiadoya.finance.domain.CompensatoryInterestCalculatorTest | 2 | 0 | 0
pe.fiadoya.finance.domain.FinancialCalculationServiceTest | 3 | 0 | 0
pe.fiadoya.finance.domain.FrenchAmortizationCalculatorTest | 2 | 0 | 0
pe.fiadoya.finance.domain.GracePeriodCalculatorTest | 1 | 0 | 0
pe.fiadoya.finance.domain.InterestRateConverterTest | 4 | 0 | 0
pe.fiadoya.finance.domain.LateInterestCalculatorTest | 3 | 0 | 0
pe.fiadoya.finance.domain.PaymentAllocationCalculatorTest | 2 | 0 | 0
pe.fiadoya.reporting.domain.EffectiveYieldCalculatorTest | 3 | 0 | 0
pe.fiadoya.WorkflowIntegrationTest | 11 | 0 | 0

Los casos académicos reprodujeron 166.07 de capital capitalizado, cuotas 57.59/57.59/57.58, total 172.76, mora 0.53 y liquidación 58.12 con saldo futuro 111.80. Las pruebas adicionales verificaron tasas, febrero, corte, año nuevo, tasa cero, condiciones históricas, pagos, concurrencia y cierres de compras previas.

#### Frontend y navegador

La compilación de producción se encuentra en [frontend-build.log](evidencias/frontend-build.log). Playwright reportó 4 pruebas satisfactorias, 0 inesperadas y 0 omitidas. El flujo registra usuario, comercio, productos, cliente, compra, cronograma y pago; también verifica portal multitienda, soporte, CSV y Swagger. Las capturas son pantallas reales de la aplicación con datos ficticios. Los resultados completos se encuentran en [playwright-results.json](evidencias/playwright-results.json).

#### Persistencia y despliegue

[persistencia-sql.txt](evidencias/persistencia-sql.txt) contiene compras, cronogramas, pagos y consultas de invariantes ejecutadas contra MySQL persistente. [docker-compose-ps.txt](evidencias/docker-compose-ps.txt) registra salud y puertos. MySQL no publica puertos. La estructura real fue consultada en information_schema.

#### Dependencias y límites de verificación

La auditoría npm de dependencias de producción informa 0 vulnerabilidades. Al incluir herramientas de desarrollo se informan 16 moderadas y 0 altas; quedan registradas en frontend-audit-all.json. No se fuerza una degradación de Angular para silenciar avisos transitivos. No se realizó una auditoría exhaustiva de seguridad ni una prueba de carga o penetración.

La advertencia del detector visual corresponde a Inter, tipografía expresamente solicitada, y se conserva. La revisión visual independiente verificó escritorio y móvil y dio lugar a mejoras en históricos, medios de pago y explicación de sesión. No se han medido métricas de desempeño ni se ha validado cumplimiento legal integral. Los procedimientos de prepago, validación normativa, TLS y operación en VM externa requieren tareas adicionales antes de un uso comercial.

Flyway emitió una advertencia sobre la versión MySQL 8.4; las dos migraciones, la validación JPA y las pruebas sobre MySQL 8.4.7 se ejecutaron satisfactoriamente. La ejecución local verifica estas operaciones y no sustituye una certificación de compatibilidad exhaustiva.

La comprobación SQL final registró cero saldos de capital inconsistentes, cero compras cruzadas entre tiendas y cero obligaciones cruzadas. Se ejecutó una copia de seguridad local mediante backup.ps1; su restauración no fue ensayada.

La prueba adicional de rol mixto confirma que un administrador de una tienda solo consulta su propia cuenta al actuar como cliente de otra. La interfaz también cambia al modo de consulta para ese comercio.

---

<a id="fuente-22"></a>

## 22. Disponibilidad y pendientes de evidencias

Documento integrado: `docs/informe/Evidencias_pendientes.md`.

### Estado de las evidencias del capítulo 6

#### Evidencias incorporadas y disponibles

| Evidencia | Archivo o ubicación | Uso en el capítulo |
|---|---|---|
| Estructura MySQL real | docs/evidencias/esquema-real.tsv; relaciones-reales.tsv | Contraste de entidades, columnas, claves y cardinalidades |
| Lecturas del caso financiero | docs/evidencias/informe-cap6-datos-reales.json | Tablas editables de compra 8, cuenta 9 y pago 5 |
| Consultas reproducibles | docs/evidencias/informe-cap6-consultas.sql | Consulta de compra, ítems, obligaciones, pago y condiciones históricas |
| Motor y migraciones | Consultas engine y migrations del JSON | MySQL 8.4.7, InnoDB, Flyway V1 y V2 |
| Entorno ejecutado | docs/evidencias/informe-entorno.txt | Docker Desktop, redes, salud y puertos |
| Conservación histórica tras cambio de tasa | WorkflowIntegrationTest.completeAcademicPurchaseAndLatePaymentArePersistedAndIdempotent y reporte JUnit | Cambio a TEA 99 % sin alterar la mora contractual ni el pago de la compra anterior |
| Cronograma y pago real en interfaz | 07-simulacion-cronograma.png; 08-cuenta-mora.png; 09-pago-saldo.png | Evidencia complementaria del proceso; los datos SQL se muestran como tablas en el Word |
| Swagger | 14-swagger.png e informe-swagger-recorte.png | Captura insertada en 6.3.8 |
| Diagramas del capítulo | docs/diagramas/capitulo6/*.svg, *.png y modelos *.json | 13 diagramas editables y sus exportaciones; secuencias también en Mermaid |
| Resultados ejecutados | resumen-verificacion.json, java21-tests.log y playwright-results.json | Respaldo consultado; no se desarrolla un apartado 6.5 |
| Control documental final | docs/evidencias/informe-cap6-control-calidad.json | 46 páginas revisadas, integridad del DOCX, 21 rutas Java de la matriz y comparación SHA-256 de 63 fuentes funcionales sin cambios |

No existe una evidencia obligatoria del alcance 6.1–6.3 sustituida por una imagen artificial. Los resultados SQL están incorporados como tablas editables y las figuras son diagramas de elaboración propia o recortes de capturas auténticas.

#### Evidencias fuera del alcance ejecutado

No se presentan como realizadas ni bloquean la descripción del sistema local:

- [EVIDENCIA PENDIENTE: si el grupo decide afirmar un despliegue en VM Ubuntu, deberá aprovisionarla, ejecutar Compose, verificar los tres servicios y capturar el dominio/TLS y los puertos sin mostrar secretos. Hasta entonces se mantiene como propuesta.]
- [EVIDENCIA PENDIENTE: si se desea afirmar capacidad o consumo de hardware, ejecutar una prueba de carga con escenario, número de usuarios, duración y mediciones registrados. La recomendación 2 vCPU / 4 GB / 10 GB es solo una estimación.]
- [EVIDENCIA PENDIENTE: si se desea afirmar recuperación desde copia de seguridad, restaurar un volcado en una base aislada y consultar compras, obligaciones y pagos después de restaurar. Se ejecutó el volcado, pero no la restauración.]

#### Evidencia opcional para exposición

La prueba del cambio de tasas usa una base efímera de Testcontainers y sus aserciones están documentadas; no se modifica la base de demostración solo para obtener otra captura. Si el equipo requiere una captura SQL adicional de ese cambio, debe realizarlo en un entorno aislado: guardar compra y terms_json, agregar una versión de credit_terms, consultar ambas condiciones y liquidar con la compra histórica. No deben mostrarse contraseñas, JWT ni secretos de entorno.

#### Documentación privada y datos humanos

El informe parcial disponible es PDF, no su archivo Word editable. Su tipografía, márgenes y jerarquía se reprodujeron por inspección del PDF, sin afirmar identidad exacta de estilos internos de Word. El responsable debe completar el puente humano y los porcentajes de apoyo IA en el registro correspondiente; estos datos no constituyen capturas técnicas del aplicativo.

---

<a id="fuente-23"></a>

## 23. Observaciones para actualizar el primer hito

Documento integrado: `docs/informe/Observaciones_para_actualizar_Hito_1.md`.

### Observaciones para actualizar el primer hito

Este registro diferencia correcciones del informe anterior, decisiones de implementación y limitaciones que no deben presentarse como funciones desarrolladas. No modifica código funcional ni asigna actividades o porcentajes a integrantes.

#### Correcciones matemáticas y del pseudocódigo

| Tema | Diferencia encontrada | Actualización necesaria | Fuente implementada |
|---|---|---|---|
| Periodo cero | El caso parcial muestra la compra del 06/10/2026 junto con capital ya capitalizado | Ubicar el periodo cero el 25/10/2026, fin de los 19 días de gracia; primera cuota 25/11/2026 | GracePeriodCalculator y FinancialCalculationService |
| Fecha real de mora | Una entrada dice 06/11/2026, pero el vencimiento es 25/11 y el resultado exige 11 días | Usar 06/12/2026 y base comercial explícita | LateInterestCalculatorTest |
| Precio base | El informe usa precio lista crédito y además calcula intereses explícitos | Definir contado como principal en la política actual y conservar lista crédito por separado. Mantener 164 como capital explícito del caso | FinancingPolicy.unitPrincipal; purchase_items |
| Conversión de tasas | La tasa moratoria se ingresa solo como TEA en una parte del pseudocódigo | Incorporar porcentaje, tipo, periodo y capitalización para ambas tasas | FinanceEngine.Rate; InterestRateConverter.effectiveRate |
| Variables sin origen | La retroalimentación identifica vencimiento, importe recibido, hora de corte y compensatorio de cuotas sin lectura/cálculo previo | Corte y pago se derivan antes de gracia; recibido se obtiene del flujo de pago; compensatorio se obtiene por fila francesa | BillingCycleCalculator, FrenchAmortizationCalculator, PaymentService |
| Días comerciales | El enunciado exige 360/30 pero el informe debe precisar febrero y fines de mes | Incorporar la normalización de TODOS los finales de mes a 30; no confundir con días naturales ni con toda variante ISDA | CommercialDayCalculator.normalizedDay / between |
| Cuota final | El redondeo por periodo genera un ajuste final | Usar el saldo completo como última amortización; última cuota 57,58 y saldo cero | FrenchAmortizationCalculator.schedule |
| Consumo de línea | Capital y deuda total pueden aparecer mezclados | Usado = capital pendiente, incluida gracia capitalizada; compensatorio futuro y mora se separan. Un pago libera solo capital | SalesService y PaymentService |
| Cierres posteriores | El texto 4.7 de docs/pseudocodigo-financiero.md resume únicamente compras del corte | Precisar que los cierres nuevos también incluyen compras anteriores cuyas cuotas vencen dentro del periodo; agregar la selección de obligaciones por rango de corte | CycleService.close |

#### Actualización de arquitectura y datos

- La implementación ejecutada es un monolito modular con tres capas físicas. No se debe describir como microservicios ni como arquitectura hexagonal completa.
- Angular ejecuta la interfaz en el navegador; Nginx entrega archivos y actúa como proxy. Son responsabilidades diferentes. Aunque @angular/router está instalado, no existen Routes, provideRouter o router-outlet configurados: la navegación actual usa page y navigate.
- La persistencia se implementa mediante entidades anidadas en Model.java y el repositorio Data con EntityManager. No existen interfaces JpaRepository por tabla; Spring Data JPA forma parte del conjunto de dependencias.
- El esquema tiene 18 tablas de aplicación y flyway_schema_history. Debe reemplazarse el modelo del Capítulo 5 por el obtenido de las migraciones y information_schema.
- Roles se representan en users.role; la imagen está en products.image_url; cuotas y obligaciones son payment_obligations; la compra conserva condiciones en purchases.terms_json (LONGTEXT serializado), no en una tabla purchase_credit_terms separada.
- credit_terms agrega versiones, no reescribe la historia. La mora utiliza SalesService.snapshot de la compra y no la tasa vigente del cliente.
- La base utiliza DECIMAL(24,10); los importes de negocio se redondean a dos decimales. No debe confundirse precisión de almacenamiento con política monetaria.
- Las FK no son todas NOT NULL ni existen FK compuestas para todas las combinaciones de tienda. La autorización y la validación de pertenencia se completan en el backend. No se debe afirmar que MySQL impide por sí solo cualquier mezcla de tiendas.
- La autorización se determina por comercio. Un STORE_ADMIN que es cliente de otra tienda solo consulta su propia cuenta allí; el rol global no reemplaza la membresía.
- El despliegue observado es Docker Desktop local. Cloudflare Tunnel se habilitó como acceso temporal HTTPS. La VM Ubuntu no fue aprovisionada y no debe figurar como despliegue ejecutado.
- El estado HTTP se configura STATELESS, pero auth_sessions permite revocación persistida. No se debe afirmar que el JWT es el único estado de sesión.

#### Aspectos editoriales del código existente

En algunos JavaDoc de finance/domain existen sustituciones de palabras, por ejemplo «dataías», «dataíaccess» o «access» dentro de frases. No afectan las instrucciones matemáticas ejecutables, pero requieren una revisión editorial posterior para la sustentación. El capítulo transcribe los métodos reales sin copiar esos comentarios y esta tarea no los modificó. Data.lock también contiene una errata en su comentario en inglés. Deben corregirse únicamente los comentarios, sin cambiar fórmulas para coincidir artificialmente con el informe.

#### Observaciones del profesor que corresponden a otros capítulos

- Recalcular el índice y la paginación cuando el grupo inserte el capítulo. No se corrige un índice general dentro de un documento que comienza directamente en el capítulo 6.
- Incorporar definiciones de precio contado, lista crédito, modalidades, límite, crédito utilizado/disponible y estado de cuenta en el marco conceptual.
- Revisar el marco legal, incluida la Ley 31143, con fuentes oficiales y sin inventar límites de tasas. La gracia capitalizada y la prohibición académica de pagos parciales no constituyen una validación legal integral. El procedimiento de prepago no está implementado.
- Fortalecer la problemática MYPE con literatura verificable. No atribuir a este capítulo métricas de mercado, costos o actividades humanas que no se midieron.
- La ayuda por todos los campos y la descripción completa de validación/pruebas corresponden a 6.4 y 6.5, responsabilidad de otros integrantes; no se desarrollan aquí.
- Completar en el registro IA al integrante puente y los porcentajes determinados por el responsable. No se asignan cifras arbitrarias.

#### Inserción del documento en el informe grupal

El DOCX comienza directamente con CAPÍTULO 6. Las figuras anchas y la matriz de rutas utilizan secciones A4 horizontales para mantener legibilidad; el resto usa A4 vertical. Después de insertar, deben revisarse la continuidad de numeración de páginas, las secciones horizontales, los estilos del documento receptor y las referencias del índice general. Las tablas y fragmentos son editables, y las ecuaciones se conservan como objetos matemáticos nativos de Word.

---

<a id="fuente-24"></a>

## 24. Síntesis de conectividad

Documento integrado: `docs/informe/6.1-conectividad.md`.

### 6.1 Conectividad

FiadoYa emplea una arquitectura física de tres servicios: frontend Angular en Nginx, backend Spring Boot sobre Java 21 y MySQL 8.4.7. Nginx sirve archivos estáticos y reenvía /api, /v3 y /swagger-ui al backend mediante la red web de Compose. El backend accede a MySQL por JDBC en la red database, declarada interna. Solo se publica el puerto HTTP del frontend en 127.0.0.1:4200. MySQL no dispone de puerto publicado.

La arquitectura lógica distingue presentación, aplicación/dominio y persistencia. El motor financiero es un conjunto de clases Java sin dependencias de HTTP ni JPA. Los diagramas editables se encuentran en [arquitectura](#fuente-06) y [trazabilidad de operaciones](#fuente-11).

Las solicitudes utilizan REST/JSON; la sesión se representa mediante JWT HMAC SHA-256, con una hora de expiración, identificador persistido y cookie HttpOnly SameSite Strict. Spring Security valida la sesión y el usuario. El registro público no crea administradores. El logout revoca las sesiones activas. Las mutaciones requieren CSRF; CORS limita el origen configurado. Las contraseñas se almacenan con BCrypt de coste 12.

La autorización comprueba rol, membresía de tienda y titularidad de cuenta en el backend. Las operaciones financieras son transaccionales, con bloqueo de cuenta, restricciones únicas e idempotencia. La base recibe importes y tasas decimales; no se delegan decisiones financieras al navegador.

Docker Desktop local constituye el entorno efectivamente ejecutado. La VM Ubuntu con TLS es un procedimiento preparado, no un despliegue realizado. Los requisitos orientativos de hardware y las instrucciones están en [despliegue](#fuente-17). No se reportan pruebas de capacidad ni disponibilidad no ejecutadas.

---

<a id="fuente-25"></a>

## 25. Síntesis de base de datos

Documento integrado: `docs/informe/6.2-base-de-datos.md`.

### 6.2 Base de datos

El motor seleccionado es MySQL 8.4.7, por su persistencia relacional, transacciones InnoDB, claves foráneas, restricciones y compatibilidad con JPA y Flyway. Las migraciones reales están en backend/src/main/resources/db/migration. Hibernate valida el esquema y no lo crea automáticamente.

El modelo definitivo, diccionario de columnas y relaciones se generan a partir de las migraciones reales y se describen en [modelo de datos](#fuente-08). Las entidades se encuentran en Model.java. Los roles se representan como un conjunto cerrado de valores de users.role; una imagen se guarda como URL en products; el cronograma y la obligación son la misma entidad payment_obligations. Las condiciones históricas se almacenan en purchases.terms_json y las versiones de condiciones del cliente en credit_terms.

Una compra registra tienda, cuenta, responsable, fecha, moneda, modalidad, plazo, capital, gracia, corte y periodo cero. purchase_items conserva nombres, cantidades y ambos precios originales. payment_obligations conserva todas las filas del cronograma. payments registra recepción, componentes de pago, responsable, fecha y saldo de capital posterior; payment_allocations vincula cada obligación cancelada. billing_cycles conserva instantáneas históricas por cuenta/corte.

Las restricciones únicas impiden duplicación de correo, membresías, documentos por tienda, códigos de producto, claves de compra/pago y asignaciones de obligaciones. Los índices de cuentas/fechas y vencimientos apoyan consultas. El repositorio adquiere bloqueo pesimista y refresca la cuenta; READ_COMMITTED permite comprobar el saldo actualizado. El aislamiento de tienda se valida también en Access: una FK aislada no reemplaza autorización.

Las consultas reproducibles se encuentran en [scripts/sql-evidence.sql](../scripts/sql-evidence.sql). Las evidencias SQL deben obtenerse contra la instancia ejecutada y no mediante capturas ficticias.

---

<a id="fuente-26"></a>

## 26. Síntesis de código fuente

Documento integrado: `docs/informe/6.3-codigo-fuente.md`.

### 6.3 Código fuente

El frontend utiliza TypeScript, Angular 21.2.26 y Tailwind CSS 4.1.17. Se utiliza Inter distribuida localmente. El backend utiliza Java 21, Spring Boot 3.5.7, Spring Security, OAuth2 Resource Server para JWT, Spring Data JPA, Flyway y MySQL Connector/J. big-math 2.3.2 proporciona potenciación decimal de precisión arbitraria. Springdoc 2.8.14 expone OpenAPI. Los manifiestos y archivos lock fijan las versiones.

El monorepo se divide en frontend, backend, infrastructure, docs, scripts y tests. El backend organiza los contextos por paquete; finance/domain contiene las fórmulas y application la coordinación transaccional. Los componentes Angular de autenticación, punto de venta, cuenta y rendimiento utilizan ApiService como acceso HTTP; FieldComponent y EditorComponent proporcionan ayuda y formularios reutilizables.

El motor se explica con rutas, métodos, fórmulas y pruebas en [guía de sustentación](#fuente-14). Por ejemplo, FrenchAmortizationCalculator.installment distingue monthlyRate, accumulatedFactor, numerator y denominator; su método schedule calcula interés, amortización y saldo y ajusta la última cuota. FinancialCalculationService coordina los calculadores sin consultar la base de datos.

SalesService valida autorización, productos, moneda, modalidad, plazo, crédito y límites de tasas; después guarda compra, ítems y obligaciones. PaymentService obtiene la liquidación, exige importe exacto e invoca PaymentAllocationCalculator. Data centraliza operaciones JPA. La configuración de seguridad se encuentra en iam/infrastructure/SecurityConfig.java y el inicio de sesión en AuthController.

Swagger se consulta en /swagger-ui/index.html y OpenAPI en /v3/api-docs. La instalación se documenta en README.md y despliegue.md. Los recorridos de compra y pago están en [diagramas de secuencia](#fuente-11). La evidencia de pruebas pertenece a resultados-pruebas.md; no se deducen resultados de la existencia de código de prueba.

---

<a id="fuente-27"></a>

## 27. Estado del desarrollo y limitaciones

Documento integrado: `PROGRESS.md`.

### FiadoYa — progreso

#### Fases completadas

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

#### Decisiones

- Se mantiene `reference/`, nombre real recibido; también se ignora `references/`.
- Periodo cero: 25/10/2026. Fecha correcta de mora académica: 06/12/2026.
- El contado define el principal y la lista crédito se conserva por separado.
- La línea considera capital y gracia capitalizada; los intereses futuros y la mora no consumen línea.
- El bloqueo refresca la cuenta bajo READ_COMMITTED; compras y pagos tienen idempotencia y unicidad.
- El cálculo puro está separado de registro y persistencia.
- Git se inicializó en esta raíz. No se publicó en GitHub: no se proporcionó un remoto.

#### Entrega documental del capítulo 6

- Generados docs/informe/Capitulo_6_FiadoYa.docx y su versión Markdown, observaciones para actualizar el Hito 1, estado de evidencias y guía de sustentación de algoritmos.
- Alcance completo 6.1–6.3: 21 subapartados, 46 páginas, 13 diagramas originales SVG/PNG, una captura real de Swagger, 16 tablas lógicas, 15 ecuaciones editables y 19 listados.
- Caso SQL real documentado: compra 8, cuenta 9, pago 5; consultas de lectura y resultados conservados en docs/evidencias/informe-cap6-*.
- DOCX abierto y repaginado mediante Microsoft Word, renderizado y revisado visualmente en sus 46 páginas. Verificados márgenes, estructura, imágenes y rutas; 63 fuentes funcionales comparadas sin cambios. No se repitieron suites funcionales en esta tarea documental.
- Registro de apoyo IA actualizado y comprobaciones reproducibles en scripts/informe/. Control final en docs/evidencias/informe-cap6-control-calidad.json.

#### Limitaciones y actividades externas pendientes

- VM Ubuntu documentada, sin despliegue externo ni servicios contratados.
- Prepago legal no implementado; no se afirma cumplimiento legal integral. Los límites normativos requieren fuente y vigencia verificadas.
- Npm conserva 16 avisos moderados en herramientas de desarrollo; producción registra cero. No se ejecutaron auditoría exhaustiva de seguridad ni pruebas de carga.
- Reloj demo global y no persistente entre reinicios. Los cierres tardíos reflejan el estado al generarse; no reconstruyen retroactivamente todos los estados pasados.
- Se preservan las primeras instantáneas de demostración; nuevas versiones no reescriben cierres existentes.
- El soporte almacena solicitudes; no existen canales externos reales suministrados.
- El grupo debe completar el puente humano y porcentaje de apoyo IA respecto del trabajo académico total, revisar normativa y preparar materiales de exposición. No se inventaron actividades, horas, costos ni reuniones.

---

<a id="fuente-28"></a>

## 28. Registro de apoyo de inteligencia artificial

Documento integrado: `docs/registro-apoyo-ia.md`.

### Registro de apoyo de inteligencia artificial

La implementación de este repositorio fue generada y corregida con apoyo de OpenAI Codex en esta conversación, a solicitud del usuario. La IA analizó las referencias, propuso la organización del código, implementó backend y frontend, generó pruebas, ejecutó herramientas y redactó documentación.

| Solicitud | Herramienta | Resultado incorporado | Correcciones identificadas |
|---|---|---|---|
| Desarrollo integral FiadoYa | OpenAI Codex | Código fuente, infraestructura, pruebas y documentación del repositorio | Periodo cero, fecha de mora, precio base y conservación de condiciones |
| Organización y sustentación | OpenAI Codex | Calculadores específicos, JavaDoc, pruebas por algoritmo y guía de código | Separación del motor inicial y división de controladores |
| Pruebas de integración | Codex, Maven, JUnit, Testcontainers | Evidencias de ejecución real | Refresco de saldo después de bloqueo concurrente |
| Pruebas visuales | Codex y Playwright | Flujo E2E y capturas reales | Detección de cambios asíncronos y DNS de Nginx |

El integrante que actuó como puente, el porcentaje de apoyo respecto del trabajo académico total, la revisión humana, la aceptación definitiva y la distribución de contribuciones deben ser completados y sustentados por el grupo. No fueron proporcionados y no se inventan. El código generado en esta sesión tiene apoyo sustancial de IA; no debe presentarse como autoría exclusivamente humana. El equipo debe estudiar los algoritmos y verificar los resultados antes de sustentar.

#### Documentación técnica del segundo hito

Se solicitó a OpenAI Codex la elaboración del Capítulo 6, apartados 6.1, 6.2 y 6.3, en Microsoft Word y Markdown, a partir del código y de las evidencias existentes. Se excluyeron 6.4 y 6.5 por corresponder a otros integrantes.

Actividades realizadas:

- Relectura de las seis referencias académicas privadas y revisión de fuentes de frontend, backend, migraciones e infraestructura; contraste con los resultados de 37 pruebas Java y cuatro recorridos E2E previamente ejecutados.
- Consulta de solo lectura a MySQL para identificar tablas y obtener el caso de compra 8, cuenta 9 y pago 5. No se alteraron datos para adaptar la evidencia.
- Redacción de Capitulo_6_FiadoYa.docx y su versión Markdown; creación de observaciones del primer hito, estado de evidencias y guía de sustentación.
- Elaboración de trece diagramas técnicos propios, en SVG y PNG, con modelos editables; incorporación de una captura auténtica de Swagger, tablas editables, ecuaciones nativas de Word y fragmentos extraídos de métodos existentes.
- Apertura y exportación del DOCX mediante Microsoft Word para comprobar compatibilidad, rasterización con el renderizador del skill de documentos y revisión visual de páginas. Se corrigieron estilos heredados, distribución de tablas y detalles de diagramas.
- Verificación documental de rutas, clases, métodos, versiones, imágenes, tablas y correspondencia de fórmulas; sin modificar el código funcional del aplicativo.

Los algoritmos y componentes descritos habían sido implementados con apoyo de Codex en la etapa de desarrollo registrada arriba. En esta tarea documental no se ejecutó de nuevo la suite funcional ni se atribuyeron resultados nuevos a pruebas no realizadas; se revisaron los reportes existentes y se efectuaron comprobaciones de lectura y de integridad documental.

El control final registró 46 páginas revisadas visualmente, 14 figuras incrustadas, 16 tablas lógicas (17 tablas físicas por la continuación de la matriz), 15 ecuaciones nativas y 19 listados. Las 21 rutas Java de la matriz resolvieron a archivos existentes y la comparación SHA-256 de 63 fuentes funcionales confirmó que no se modificaron. El detalle se conserva en docs/evidencias/informe-cap6-control-calidad.json; el verificador reproducible está en scripts/informe/verify_chapter.py.

El integrante puente y los porcentajes definitivos de participación humana o de IA quedan a cargo del responsable académico. No se inventaron porcentajes, horas, costos, reuniones ni actividades de integrantes.

---

## Inventario de fuentes consolidadas

Se integraron los 28 archivos Markdown del producto disponibles en la raíz, docs, infrastructure y tests. Se excluyen dependencias, compilados, archivos privados y el propio consolidado. Los documentos originales se conservan.

| Fuente | SHA-256 al consolidar |
|---|---|
| `PRODUCT.md` | `7bd3c4f7068a55a6a03c942cc604349c08356befbca3735f6f8a6ae10a0bab30` |
| `README.md` | `eb643b7379789a20d9bced01f515a8c56f9d76bd4380203be8c23ec9dcbafb16` |
| `docs/requerimientos.md` | `a78bb20dceff4e30dc6594ce5e8d23f6dc6f25e62c841f9751932573f63d3e21` |
| `docs/manual-usuario.md` | `d1a9b88098c9c36ee990121abef0d7b7cdb6f222e2cba0e1bc73acae5c791e3d` |
| `DESIGN.md` | `f2808ea451cf94500cb6f9b908af47420799e41883edd9fc0560e0097ec41fda` |
| `docs/arquitectura.md` | `9018cb56443d28b15c6a54553b7265c2d5c6c805145aeefc741d91803b7b4ebe` |
| `docs/informe/Capitulo_6_FiadoYa.md` | `4a6cf9cc98542e4653bf36ef8963d470badabde9d30c6059e3ee41b2d51ef353` |
| `docs/modelo-base-de-datos.md` | `3c9e80062a4d22d3d3bc5b6e5a5a28e7b60e6b66501f0195aa35f8231abff1b8` |
| `docs/modelo-financiero.md` | `0283a0e010ca6c410a9e490976623b12521f9308ef99ff8bed78db64efa25f33` |
| `docs/pseudocodigo-financiero.md` | `0fff2b5c09f4451e50136994ba5ca5a98c5a0b029d37416b9b1fe2a3ac001f0f` |
| `docs/trazabilidad-operaciones.md` | `bf5a11d565b9a703f53f26cc1081e6803987b511b485cc039e473e906d671f59` |
| `docs/decisiones-tecnicas.md` | `14ed266bb109cbfc880e392da34f9d3c338908be82a40352f477e6c301b0dceb` |
| `docs/matriz-trazabilidad.md` | `05c2527302bc8254f6777658c624a4d7cdda11c497f1c4fb132c1d3f5a3154af` |
| `docs/guia-sustentacion-codigo.md` | `962554983170bc96826710ab8575b7d664316e4129810c584c97138c5afd2fe4` |
| `docs/informe/Guia_sustentacion_algoritmos.md` | `1ff76349385b5c31cdf4ca4b5a545504d8fd254912ef078c9b380f357ee619b6` |
| `docs/guia-demostracion.md` | `6b2377e21c76f3bfca4578060effd25f93692df27b82ce23a6f39688d2247ac3` |
| `docs/despliegue.md` | `e9f3410bd5f1fc45733cc8f3d4a8b95c5ea0c7f70c583bb31d252ed9b2a86d36` |
| `infrastructure/README.md` | `29237c40843971e87ac2c9d39b396dd4f7cf4b00f2167c5f99dd9fc28722a790` |
| `docs/plan-de-pruebas.md` | `6c33bb5367ee71337f41f6c0adc03c769fe53140cffdf17b509c9cea36bc117c` |
| `tests/README.md` | `1d5548029a4caf0bc4368712d4fb2e4659445d81f7a27e89d6269701b6b79f6a` |
| `docs/resultados-pruebas.md` | `f30740ac872bc19b500e3893f1f568795ae5cee6ec8147da4d7663e65fb6cab6` |
| `docs/informe/Evidencias_pendientes.md` | `27e62527175debbc2cd3e92fefd481aab42262d175ee465077934ad524e72999` |
| `docs/informe/Observaciones_para_actualizar_Hito_1.md` | `444bce375628ddc810429dd9a146d6929005505ca7cbd8018c28bb72396aafc6` |
| `docs/informe/6.1-conectividad.md` | `931d5c96f47e750f2dc3ed3afe98cff4d25b9aeb71bb1ca0f38865c4440b2df7` |
| `docs/informe/6.2-base-de-datos.md` | `e4e00930b54bc6c289a4da984ca4c86ed0524051517a7e5d215d3416bc2b2497` |
| `docs/informe/6.3-codigo-fuente.md` | `9be9dde8f81bcf93cc3532f615e2708113cae9db1565c6458ad2d0aad462cb6e` |
| `PROGRESS.md` | `4cc4325a9e40752c073f90a2e255976e48ee6af90ef0591d83f4b452ea6c03df` |
| `docs/registro-apoyo-ia.md` | `f31109d86eda8ed24fb05843031eec8566d7c4473ef061d78aab658e1c507645` |

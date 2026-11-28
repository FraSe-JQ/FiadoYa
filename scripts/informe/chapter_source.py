from pathlib import Path
import json,textwrap
from report_builder import ROOT,method_source

BASE='backend/src/main/java/pe/fiadoya/'
FIN=BASE+'finance/domain/'
TEST='backend/src/test/java/pe/fiadoya/finance/domain/'

def source_fragment(file,start,end):
    text=(ROOT/file).read_text(encoding='utf-8');a=text.index(start);a=text.rfind('\n',0,a)+1;z=text.index(end,a)
    return textwrap.dedent(text[a:z].rstrip())

def build(b):
    resolved=json.loads((ROOT/'.local/informe-qa/resolved-versions.json').read_text())
    b.heading('6.3 Código fuente',1)
    b.heading('6.3.1 Lenguajes de programación y tecnologías',2)
    b.paragraphs('''
    El frontend se desarrolla en TypeScript y plantillas HTML con estilos CSS; el backend utiliza Java y las migraciones utilizan SQL. El conjunto permite separar la interacción del navegador de las reglas contractuales y del almacenamiento. Angular proporciona componentes y formularios; Spring Boot configura la API, la seguridad y la persistencia; MySQL mantiene las relaciones transaccionales. La potenciación financiera se apoya en big-math, mientras las fórmulas y la política de redondeo permanecen identificables en clases propias.

    Las versiones de la tabla se obtuvieron de frontend/package.json, su archivo lock, backend/pom.xml, las dependencias resueltas registradas en los reportes JUnit y los Dockerfiles. Se distingue la versión del framework Angular de la de sus herramientas CLI/build. La versión Java objetivo es 21 y la ejecución final de las pruebas documentadas fue 21.0.9; no se sustituye ese dato por la versión del JDK instalado en el anfitrión.
    ''')
    b.table('Tecnologías y versiones verificadas en el proyecto',['Área','Tecnología','Versión','Finalidad dentro del sistema'],[
        ['Frontend','Angular','21.2.26','Componentes autónomos, formularios y presentación'],
        ['Compilación frontend','Angular CLI / build','21.2.31','Construcción y servidor de desarrollo'],
        ['Lenguaje frontend','TypeScript','5.9.3','Código tipado de componentes y servicios'],
        ['Estilos','Tailwind CSS / PostCSS','4.1.17','Procesamiento de estilos, junto con CSS propio'],
        ['Fuentes','@fontsource/inter','5.2.8','Distribución local de tipografía'],
        ['Asincronía','RxJS','7.8.2','HttpClient y conversión de observables'],
        ['Construcción','Node.js','24.13.1 en Docker','Instalación y compilación del frontend'],
        ['Backend','Java','21; ejecución 21.0.9','Reglas y motor financiero'],
        ['Backend','Spring Boot','3.5.7','Arranque y configuración del monolito'],
        ['API HTTP','Spring Web MVC',resolved['spring-webmvc'],'Controladores REST y validación de solicitudes'],
        ['Seguridad','Spring Security',resolved['spring-security-core'],'Filtros, CSRF, JWT y autorización'],
        ['Persistencia','Spring Data JPA',resolved['spring-data-jpa'],'Conjunto de integración de persistencia'],
        ['Persistencia','Hibernate ORM',resolved['hibernate-core'],'Mapeo de entidades y operaciones JPA'],
        ['Conexiones','HikariCP',resolved['HikariCP'],'Pool con READ_COMMITTED'],
        ['Base de datos','MySQL','8.4.7','Almacenamiento relacional InnoDB'],
        ['Acceso MySQL','Connector/J',resolved['mysql-connector-j'],'Controlador JDBC'],
        ['Migraciones','Flyway',resolved['flyway-core'],'Versionado y aplicación de SQL'],
        ['Matemática decimal','big-math','2.3.2','Potencias fraccionarias BigDecimal'],
        ['API documentada','Springdoc OpenAPI','2.8.14','Especificación y Swagger UI'],
        ['Pruebas Java','JUnit Jupiter',resolved['junit-jupiter-api'],'Pruebas unitarias e integración'],
        ['Herramientas de prueba','Mockito',resolved['mockito-core'],'Dependencia de spring-boot-starter-test'],
        ['Base efímera de integración','Testcontainers','1.21.3','MySQL real para pruebas aisladas'],
        ['Pruebas de navegador','Playwright','1.56.1','Recorridos E2E y capturas reales'],
        ['Construcción Java','Maven','3.9.11','Resolución y compilación reproducible'],
        ['Infraestructura','Nginx','1.28.0','Servidor estático y proxy inverso'],
        ['Infraestructura','Docker / Compose','Engine 29.5.2; Compose v5.1.3 observados','Servicios, redes, volumen y salud']
    ],[2.8,4.1,3.5,5.5])
    b.paragraphs('''
    Las dependencias Java administradas se fijan mediante el BOM de Spring Boot; las versiones de big-math, Springdoc y Testcontainers se declaran en el POM. package-lock.json conserva la resolución del frontend. La inclusión de Mockito no significa que los calculadores dependan de objetos simulados: sus pruebas llaman directamente a clases puras. La documentación de API y las herramientas de pruebas se enumeran por su función técnica; este apartado no desarrolla la sección de validación y pruebas del informe.
    ''')
    b.heading('6.3.2 Estructura general del proyecto',2)
    tree='''fiadoya/                         # raíz actual del repositorio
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
└── README.md / PROGRESS.md'''
    b.code('Árbol simplificado de archivos realmente existentes',tree,language='text')
    b.paragraphs('''
    frontend concentra la presentación y sus recorridos de navegador. backend contiene el dominio financiero, la coordinación transaccional, la API y las entidades. La configuración ejecutable de despliegue está en la raíz y en los Dockerfiles; infrastructure contiene un índice explicativo y no una plataforma de infraestructura adicional. docs reúne el material técnico y las evidencias; scripts contiene preparación de variables, datos ficticios, consultas y copias de seguridad. tests actúa como índice, mientras las pruebas ejecutables residen junto a backend y frontend.

    El directorio privado recibido se denomina reference, no references. Se excluye del control de versiones junto con las extracciones de sus documentos. Las carpetas node_modules, target, dist, .local y los archivos .env tampoco integran el código a entregar. El árbol omite estos elementos para identificar las fuentes mantenidas, sin presentar compilados o credenciales como parte del repositorio público.
    ''')
    b.heading('6.3.3 Arquitectura y componentes del frontend',2)
    b.paragraphs('''
    main.ts inicia AppComponent con bootstrapApplication, registra la localización es-PE y configura HttpClient con las cookies y cabeceras XSRF utilizadas por el servidor. Los componentes se declaran standalone y utilizan imports explícitos. AppComponent orquesta vistas mediante la propiedad page y el método navigate; conserva el comercio seleccionado y adapta el menú de acuerdo con el permiso del usuario en ese comercio. Los permisos del menú son una ayuda de interacción, no una barrera de autorización del servidor.

    AuthComponent registra e inicia sesión después de obtener CSRF; AppComponent consulta /auth/me al iniciar para recuperar la identidad. No se almacena el JWT en localStorage ni se implementa un servicio de autenticación separado. PointOfSaleComponent construye ítems, invalida simulaciones cuando cambian datos y solicita la confirmación con una clave de idempotencia. AccountComponent consulta cuenta y liquidación, registra pagos completos y presenta estados históricos. YieldComponent solicita el rendimiento contractual de una compra.

    Los formularios utilizan FormsModule y ngModel. EditorField describe claves, tipos, opciones y ayudas; form-definitions.ts concentra la configuración de comercio, producto y cliente, además de las funciones customerPayload y flattenCustomer. EditorComponent devuelve un Record de valores; varias respuestas se manejan con any o arreglos de objetos. No se implementó un conjunto de modelos de dominio TypeScript exhaustivamente tipados ni un almacén NgRx. FieldComponent presenta ayuda reutilizable mediante contenido proyectado y details/summary; su descripción funcional completa corresponde al apartado 6.4, no desarrollado aquí.

    ApiService ofrece get, post y put mediante HttpClient y firstValueFrom. Cuando una compra o pago incluye clave, se envía Idempotency-Key. Los componentes notifican con ChangeDetectorRef.markForCheck al terminar sus procedimientos asíncronos y se reinician las selecciones dependientes al cambiar de comercio. Las cifras mostradas con Intl.NumberFormat o Number no sustituyen la aritmética contractual de BigDecimal del backend. La organización por componentes y sus plantillas corresponde a la unidad de presentación descrita por Angular (s. f.).
    ''')
    b.figure('Componentes principales del frontend implementado','componentes-frontend','Las dependencias mostradas resumen AppComponent, componentes autónomos, ApiService y formularios compartidos; no representan rutas Angular configuradas.',landscape=True)
    b.heading('6.3.4 Arquitectura y componentes del backend',2)
    b.paragraphs('''
    FiadoYaApplication inicia Spring Boot y habilita la programación de tareas. Los controladores se agrupan por contexto y exponen DTO validados. SalesController delega simulación y compra en SalesService; PaymentController delega cotización y pago en PaymentService; AccountController reúne el estado de cuenta. StoreController, CustomerController y ProductController mantienen maestros y condiciones. DashboardController y ReportController producen indicadores, cierres, rendimiento, auditoría y exportaciones. SupportController y PlatformSettingsController atienden soporte y configuración, respectivamente.

    Los servicios de aplicación preservan el orden de negocio. CreditService selecciona o agrega condiciones; SalesService comprueba pertenencia, moneda, modalidad, plazo, tasas y crédito antes de persistir; PaymentService identifica obligaciones exigibles, calcula mora histórica y actualiza el saldo; CycleService conserva instantáneas por corte. OperationalClock devuelve fecha y hora de America/Lima y permite una sustitución únicamente en perfil demo; el reloj de seguridad de sesiones sigue utilizando Instant.now y no el reloj financiero simulado.

    Model.java declara dieciocho clases estáticas anidadas con @Entity y @Table. Data utiliza EntityManager.persist, find y consultas JPQL con parámetros posicionales; también centraliza el bloqueo y refresco de cuentas. La agrupación de entidades en un archivo y el repositorio genérico son decisiones de esta implementación y no deben describirse como dieciocho repositorios Spring Data independientes. La capa de cálculo no importa controladores ni entidades JPA.

    La seguridad se configura en iam/infrastructure/SecurityConfig.java y la autorización de recursos en iam/application/Access.java. Errors, en shared/api, convierte errores de entrada, recurso inexistente, falta de autorización y conflictos relacionales en respuestas controladas. Las restricciones de los DTO y las comprobaciones de aplicación complementan las restricciones SQL; no se asume que una validación visual pueda garantizar consistencia por sí misma.
    ''')
    b.figure('Componentes y dependencias principales del backend','componentes-backend','La capa de cálculo es independiente de Spring MVC y de Data. Las operaciones de mantenimiento simples permanecen en controladores transaccionales.',landscape=True,width=19)
    financial_algorithms(b)
    b.heading('6.3.6 Flujo de ejecución de una compra a crédito',2)
    b.paragraphs('''
    El recorrido comienza en PointOfSaleComponent.simulate, que envía la selección a POST /api/stores/{storeId}/sales/simulate. El servidor devuelve gracia, tasas equivalentes y cronograma; esa respuesta permite revisar los términos antes de registrar. Al confirmar, PointOfSaleComponent.confirm llama a ApiService.post sobre /sales con la misma selección y una clave generada mediante crypto.randomUUID. Los precios enviados por una interfaz no se aceptan como autoridad: SalesService vuelve a obtenerlos desde products.

    SalesController.purchase valida el DTO y delega a SalesService.purchase. El servicio verifica acceso, bloquea y refresca la cuenta y consulta una operación previa con la misma clave. prepare obtiene la versión crediticia vigente, valida cliente y productos activos, pertenencia, monedas y modalidad, calcula los subtotales según FinancingPolicy e invoca FinanceEngine.simulate, que delega a FinancialCalculationService. Este coordinador enlaza BillingCycleCalculator, GracePeriodCalculator, InterestRateConverter y el calculador correspondiente a la modalidad.

    Luego se comparan capital utilizado y límite, y se verifican los límites de tasas configurados por moneda y vigencia. La transacción guarda purchases con terms_json, purchase_items y payment_obligations; incrementa credit_accounts.used por el capital de la operación y registra audit_logs. Data materializa las inserciones y el seguimiento de entidades de JPA produce la actualización del saldo. La confirmación transaccional precede a la respuesta de compra con ID. El componente limpia la selección y actualiza los datos visibles. Simular por sí solo no inserta una compra.
    ''')
    b.figure('Secuencia de confirmación y persistencia de una compra','secuencia-compra','Se omiten detalles de transporte repetidos; la autorización y el recálculo del servidor preceden al registro financiero.',landscape=True)
    b.heading('6.3.7 Flujo de ejecución de una liquidación y pago',2)
    b.paragraphs('''
    AccountComponent.load obtiene la cuenta y GET /api/stores/{storeId}/accounts/{id}/quote. PaymentService.quote selecciona todas las obligaciones no pagadas con due_date menor o igual a la fecha operativa, ordenadas por vencimiento e ID. Para cada una, penalty recupera la compra, reconstruye sus condiciones históricas y aplica LateInterestCalculator. La respuesta separa mora, compensatorio, capital y total; no incluye mora de cuotas futuras.

    Cuando el administrador confirma la recepción, AccountComponent.pay envía accountId, received y method a POST /payments, con su Idempotency-Key. PaymentController valida el DTO. PaymentService.pay comprueba autorización, obtiene el bloqueo y refresca la cuenta; si la clave ya existe, compara el hash antes de retornar la operación anterior. Para una nueva solicitud, vuelve a ejecutar quote bajo la transacción y exige que el importe recibido coincida exactamente con la liquidación. No se acepta ciegamente una cotización anterior del navegador.

    PaymentAllocationCalculator valida la suma y realiza la imputación en orden mora, compensatorio y capital. El servicio inserta payments y una payment_allocations por obligación, marca paid=true y disminuye account.used únicamente por capital amortizado; una comprobación impide saldo negativo. El pago conserva fecha, medio, responsable y saldo posterior. Finalmente, se agrega auditoría y se confirma la transacción. La respuesta informa el ID de pago y el capital pendiente y la interfaz vuelve a consultar la cuenta.

    En el flujo académico no se permiten pagos parciales de lo exigible ni excedentes. Una operación sin obligaciones exigibles se rechaza con un mensaje que diferencia el prepago como procedimiento distinto. Esta restricción de implementación no se presenta como una interpretación integral de los derechos legales del consumidor.
    ''')
    b.figure('Secuencia de liquidación, recepción y actualización del saldo','secuencia-pago','El importe se recalcula después de bloquear la cuenta. La cotización no cancela obligaciones; el pago confirmado sí las modifica.',landscape=True)
    api_and_traceability(b)

def financial_algorithms(b):
    b.heading('6.3.5 Implementación del motor financiero',2)
    b.paragraphs('''
    El motor se localiza en backend/src/main/java/pe/fiadoya/finance/domain. FinanceEngine contiene tipos inmutables record, enumeraciones y funciones de fachada; FinancialCalculationService coordina los calculadores. El cálculo usa MathContext de 34 cifras significativas con HALF_UP y redondeo monetario a dos decimales en FinanceEngine.money. Las tasas de entrada representan porcentajes y se transforman en fracciones decimales; TEA, TEM y TED son equivalencias de 360, 30 y 1 día comercial. La biblioteca big-math resuelve la potencia fraccionaria sin convertir dinero o tasas a float o double como representación principal.

    Los fragmentos siguientes se extraen de los métodos reales; no constituyen pseudocódigo ni versiones reescritas para el informe. Las referencias al Capítulo 4 corresponden al pseudocódigo corregido de docs/pseudocodigo-financiero.md. El informe parcial requiere actualizar el periodo cero, la fecha de mora y la base de financiamiento para evitar contradicciones con estos métodos.
    ''')
    b.heading('Conversión de tasas nominales y efectivas',3)
    b.paragraphs('''
    InterestRateConverter.effectiveRate recibe Rate y targetDays. percent es el porcentaje original; D, su periodo en días; c, la capitalización nominal; y d, el periodo objetivo. Para una tasa efectiva se usa directamente su periodo; para una nominal, el periodo se divide entre su capitalización y se obtiene la tasa efectiva de cada subperiodo. La validación de Rate exige D entre 1 y 360 y, para nominales, c positivo que divida exactamente a D.
    ''')
    b.equation('effective-rate','i(d) = (1 + i(D))^(d/D) − 1',('seq','i(d) = ',('sup','(1 + i(D))',('frac','d','D')),' − 1'))
    b.equation('nominal-rate','i(d) = (1 + j/(D/c))^(d/c) − 1',('seq','i(d) = ',('sup',('seq','(1 + ',('frac','j',('frac','D','c')),')'),('frac','d','c')),' − 1'))
    b.method('Conversión porcentual y potencia decimal',FIN+'InterestRateConverter.java','effectiveRate')
    b.paragraphs('''
    El método divide el porcentaje entre 100 mediante movePointLeft(2), determina periodicRate y calcula el exponente con la misma precisión. El resultado es una tasa decimal, no un importe redondeado a centavos. Una TNA de 24 % capitalizable mensualmente produce TEM de 0,02; una tasa nominal trimestral de 6 % con capitalización de 30 días produce la misma TEM. Una tasa efectiva mensual de 2 % se convierte a TEA aproximada de 26,8241795 %. Este algoritmo se aplica tanto al interés compensatorio como al moratorio y corresponde al apartado 4.1.
    ''')
    b.heading('Cálculo de días comerciales bajo 30/360',3)
    b.paragraphs('''
    CommercialDayCalculator.between aplica una convención explícita: cada fecha de fin de mes, incluido febrero, se normaliza al día 30; en otros casos se usa el menor entre el día y 30. Y y M representan año y mes, y D* el día normalizado. La salida es un entero con signo; los calculadores de mora y gracia deciden cómo tratar valores negativos. Esta variante académica no debe confundirse con días naturales ni con todas las variantes 30E/360 o ISDA.
    ''')
    b.equation('commercial-days','d = 360(Y₂ − Y₁) + 30(M₂ − M₁) + D₂* − D₁*','d = 360(Y₂ − Y₁) + 30(M₂ − M₁) + D₂* − D₁*')
    b.method('Diferencia comercial y normalización de finales de mes',FIN+'CommercialDayCalculator.java','between')
    b.method('Normalización explícita del día comercial',FIN+'CommercialDayCalculator.java','normalizedDay')
    b.paragraphs('''
    Del 25/11/2026 al 06/12/2026 se obtienen 11 días comerciales. Del 28/02/2026 al 31/03/2026 se obtienen 30, aunque los días naturales sean distintos. La convención está centralizada, por lo que gracia, mora y rendimiento no aplican tratamientos diferentes de febrero. Su referencia corresponde al apartado 4.2.
    ''')
    b.heading('Determinación del ciclo de corte y la fecha de pago',3)
    b.paragraphs('''
    BillingCycleCalculator.calculate compara la fecha-hora local de compra con el corte del mes. La igualdad exacta permanece en el ciclo actual; una compra posterior desplaza el corte al mes siguiente. El día de pago se limita al último del mes y se traslada un mes si precede a la fecha del corte. FinanceEngine.day usa YearMonth, no una suma fija de treinta días calendario.
    ''')
    b.equation('cycle','compra ≤ corte ⇒ ciclo actual; compra > corte ⇒ siguiente mes','compra ≤ corte ⇒ ciclo actual; compra > corte ⇒ siguiente mes')
    b.method('Asignación de corte y fecha de pago',FIN+'BillingCycleCalculator.java','calculate')
    b.paragraphs('''
    La compra del 06/10/2026 pertenece al corte del 15/10/2026 y al pago del 25/10/2026. Una compra exactamente a las 23:59:00 del día 15 conserva ese ciclo; un segundo después pertenece al corte siguiente. Si se ingresa 23:59 sin segundos, el valor representa 23:59:00. La implementación y el apartado 4.2 distinguen así calendario, instante de corte y días comerciales.
    ''')
    b.heading('Periodo de gracia total y capitalización',3)
    b.paragraphs('''
    GracePeriodCalculator.calculate obtiene los días entre compra y pago del ciclo. P es el principal; d_g, la duración de gracia; i(d_g), la tasa efectiva equivalente; I_g, el interés de gracia; y P_g, el capital después de incorporarlo. La fórmula financiera continua y el criterio monetario del código se expresan separadamente para hacer visible el redondeo.
    ''')
    b.equation('grace-theory','P_g = P(1 + TEA)^(d_g/360)',('seq',('sub','P','g'),' = P',('sup','(1 + TEA)',('frac',('sub','d','g'),'360'))))
    b.equation('grace-round','I_g = redondear(P·i(d_g), 2); P_g = P + I_g',('seq',('sub','I','g'),' = redondear(P·i(',('sub','d','g'),'), 2);  ',('sub','P','g'),' = P + ',('sub','I','g')))
    b.method('Cálculo de gracia y capital monetario',FIN+'GracePeriodCalculator.java','calculate')
    b.paragraphs('''
    El método rechaza un final de gracia anterior a la compra. Primero calcula y redondea el interés; después lo agrega al principal, que ya tiene dos decimales. Con P=164,00 y 19 días de gracia se obtiene I_g=2,07 y P_g=166,07. FinancialCalculationService utiliza ese capital para cuotas y fija periodZero en el 25/10/2026. Para pago único, la gracia no se incorpora a la línea como capital: se registra como compensatorio de la obligación. La correspondencia matemática es el apartado 4.3.
    ''')
    b.heading('Cuota por método francés vencido simple ordinario',3)
    b.paragraphs('''
    FrenchAmortizationCalculator.installment recibe el capital ya capitalizado, la tasa mensual decimal y el número de cuotas. C representa la cuota base; i es TEM; n es el plazo; y P_g, el capital. El método diferencia accumulatedFactor, numerator y denominator para mantener reconocible la fórmula. Cuando i=0 utiliza división simple y evita un denominador nulo.
    ''')
    b.equation('french-payment','C = P_g · [i(1+i)^n]/[(1+i)^n − 1]',('seq','C = ',('sub','P','g'),' · ',('frac',('seq','i',('sup','(1+i)','n')),('seq',('sup','(1+i)','n'),' − 1'))))
    b.equation('zero-payment','i = 0 ⇒ C = P_g/n',('seq','i = 0 ⇒ C = ',('frac',('sub','P','g'),'n')))
    b.method('Cálculo de cuota francesa y caso de tasa cero',FIN+'FrenchAmortizationCalculator.java','installment')
    b.paragraphs('''
    Con P_g=166,07, TEM=0,02 y n=3 se obtiene una cuota base redondeada de S/ 57,59. El cálculo de esta cuota corresponde al apartado 4.4; el ajuste de la última no se fuerza en la fórmula de C, sino al generar el cronograma. El plazo se valida tanto como entero positivo en el calculador como frente al máximo crediticio en el coordinador.
    ''')
    b.heading('Generación del cronograma y ajuste final',3)
    b.paragraphs('''
    FrenchAmortizationCalculator.schedule calcula por periodo el interés I_k, la amortización A_k y el saldo S_k a partir de S_(k−1). Las fechas se obtienen a partir del mes de fin de gracia más el número de cuota y del día de pago pactado; la primera vence un mes después del periodo cero. Los periodos financieros son de treinta días, aunque febrero y los demás meses tengan diferente duración natural.
    ''')
    b.equation('schedule','I_k = redondear(S_(k−1)·TEM,2); A_k = C−I_k; S_k = S_(k−1)−A_k',('seq',('sub','I','k'),' = redondear(',('sub','S','k−1'),'·TEM,2);  ',('sub','A','k'),' = C−',('sub','I','k'),';  ',('sub','S','k'),' = ',('sub','S','k−1'),'−',('sub','A','k')))
    b.method('Cronograma francés con amortización de todo el saldo final',FIN+'FrenchAmortizationCalculator.java','schedule')
    b.paragraphs('''
    El interés se redondea cada periodo; en cuotas intermedias, la amortización es la cuota base menos interés, limitada al saldo. En la última, la amortización se sustituye por todo el saldo pendiente y la cuota se calcula como amortización más interés. Así se evita dejar residuos por redondeo. El ejemplo produce amortizaciones 54,27; 55,35; 56,45, con cuotas 57,59; 57,59; 57,58 y saldo final cero. Sus fechas son 25/11/2026, 25/12/2026 y 25/01/2027. El procedimiento corresponde a los apartados 4.4 y 4.7.
    ''')
    b.heading('Interés compensatorio para pago a fin de mes',3)
    b.paragraphs('''
    CompensatoryInterestCalculator.calculate calcula el compensatorio de una compra de pago único usando la tasa equivalente para los días comerciales financiados. P es el principal y d la diferencia entre compra y pago del ciclo. La modalidad genera una obligación por P+I_c; no genera n cuotas francesas ni capitaliza el interés como principal de esa cuenta.
    ''')
    b.equation('compensatory','I_c = redondear(P·[(1+TEA)^(d/360)−1],2)',('seq',('sub','I','c'),' = redondear(P·[',('sup','(1+TEA)',('frac','d','360')),'−1],2)'))
    b.method('Compensatorio de la obligación de pago único',FIN+'CompensatoryInterestCalculator.java','calculate')
    b.paragraphs('''
    El convertidor admite tasa nominal o efectiva y devuelve una tasa decimal; el calculador la multiplica por el capital y aplica money. Para S/ 164,00 durante 19 días, con la tasa del ejemplo, el interés es S/ 2,07 y el pago único sería S/ 166,07. Días cero o tasa cero generan interés cero. La modalidad se coordina en FinancialCalculationService y corresponde al apartado 4.5.
    ''')
    b.heading('Intereses moratorios por obligación vencida',3)
    b.paragraphs('''
    LateInterestCalculator.calculate recibe el importe de una obligación, su vencimiento, el pago real y la tasa moratoria histórica. M es la obligación vencida, que incluye el capital y compensatorio de esa cuota, conforme al enunciado académico. d_m es la diferencia comercial no negativa. La equivalencia se aplica a una tasa nominal o efectiva mediante el mismo convertidor.
    ''')
    b.equation('late-days','d_m = max(0, días30/360(vencimiento,pago))',('seq',('sub','d','m'),' = max(0, días30/360(vencimiento,pago))'))
    b.equation('penalty','I_m = redondear(M·[(1+TEA_m)^(d_m/360)−1],2)',('seq',('sub','I','m'),' = redondear(M·[',('sup',('seq','(1+',('sub','TEA','m'),')'),('frac',('sub','d','m'),'360')),'−1],2)'))
    b.method('Mora con días no negativos y tasa equivalente histórica',FIN+'LateInterestCalculator.java','calculate')
    b.paragraphs('''
    PaymentService.penalty obtiene la tasa de SalesService.snapshot de la compra vinculada. Si la obligación ya está pagada devuelve cero; quote selecciona solo obligaciones exigibles. Con M=57,59, vencimiento 25/11/2026 y pago 06/12/2026, d_m=11 y la TEA moratoria de prueba de 35 % producen I_m=0,53. Las cuotas del 25/12 y 25/01 no generan mora al 06/12. La tasa utilizada es un dato académico y no una tasa normativa certificada. El algoritmo corresponde al apartado 4.6.
    ''')
    b.heading('Prelación e imputación de pagos',3)
    b.paragraphs('''
    PaymentAllocationCalculator.allocate exige que recibido coincida con mora más compensatorio más capital y rechaza conceptos negativos. R representa el recibido; M, la mora; I, el compensatorio; y A, la amortización. Como el flujo ordinario es de cancelación completa, cada concepto se cubre íntegramente; la prelación permanece explícita mediante las restas sucesivas.
    ''')
    b.equation('allocation','R = M + I + A; remanente = ((R−M)−I)−A = 0','R = M + I + A; remanente = ((R−M)−I)−A = 0')
    b.method('Validación del recibido y orden de imputación',FIN+'PaymentAllocationCalculator.java','allocate')
    b.paragraphs('''
    En el caso documentado, 58,12 se distribuye como 0,53 de mora, 3,32 de compensatorio y 54,27 de capital. Un recibido de 58,00 se rechaza. PaymentService guarda el desglose por obligación y disminuye el capital utilizado en 54,27, no en 58,12. La diferencia entre pago parcial exigible y prepago se mantiene como limitación explícita del alcance. El procedimiento corresponde al apartado 4.8.
    ''')
    b.heading('Validación del límite de crédito y base financiada',3)
    b.paragraphs('''
    Esta validación pertenece a SalesService.prepare y no a un calculador matemático puro. L es el límite; U el capital utilizado actual; y P_c el capital que consume la nueva compra, equivalente a P_g en cuotas y P en pago único. La política exige U+P_c≤L; por ello la gracia capitalizada también consume línea. Los intereses futuros y la mora se presentan por separado y no aumentan U.
    ''')
    b.equation('credit-limit','Disponible = L−U; admitir compra si U+P_c ≤ L',('seq','Disponible = L−U; admitir compra si U+',('sub','P','c'),' ≤ L'))
    fragment=source_fragment(BASE+'sales/application/SalesService.java','    Schedule schedule =','    checkLimit(terms.currency(), "COMPENSATORY"')
    b.code('Comparación del capital de la operación contra la línea',fragment,BASE+'sales/application/SalesService.java','prepare')
    b.method('Bloqueo y refresco de la cuenta',BASE+'shared/infrastructure/Data.java','lock')
    b.paragraphs('''
    La línea se comprueba después de obtener las condiciones y de calcular la gracia, y el registro real se ejecuta con la cuenta bloqueada y refrescada. Para L=200,00 y U=0, una compra capitalizada de 166,07 puede admitirse; una segunda simultánea no puede elevar el uso a 332,14. La operación de prueba concurrente acepta una y rechaza la otra. FinancingPolicy.unitPrincipal centraliza el precio contado y los ítems conservan ambos precios históricos. Esta regla amplía el pseudocódigo consolidado del apartado 4.8 con validaciones transaccionales que no se deben ocultar en la interfaz.
    ''')
    b.heading('Coordinación y rendimiento contractual complementario',3)
    b.paragraphs('''
    FinancialCalculationService.calculate valida capital y plazo, determina ciclo y gracia, convierte la tasa a TEM y selecciona francés o pago único; devuelve un Schedule autocontenido con TEA, TEM, TED y filas. FinanceEngine.simulate actúa únicamente como fachada. El método no registra una compra ni libera línea: esas responsabilidades pertenecen a servicios de aplicación.

    Como indicador complementario del curso, EffectiveYieldCalculator.annualYield, en backend/src/main/java/pe/fiadoya/reporting/domain/EffectiveYieldCalculator.java, resuelve por bisección la tasa anual que iguala el desembolso con las cuotas fechadas. Expande el intervalo antes de iterar para no limitar artificialmente rendimientos elevados. P es el principal, F_k cada cuota y d_k los días comerciales desde la compra. El indicador excluye costos y mora y no representa la rentabilidad global del comercio. No se infieren utilidades sin datos de costos.
    ''')
    b.equation('yield','−P + Σ[F_k/(1+r)^(d_k/360)] = 0',('seq','−P + Σ[',('frac',('sub','F','k'),('sup','(1+r)',('frac',('sub','d','k'),'360'))),'] = 0'))

def api_and_traceability(b):
    b.heading('6.3.8 Documentación de la API',2)
    b.paragraphs('''
    Springdoc OpenAPI 2.8.14 genera la especificación de los controladores en /v3/api-docs y Swagger UI en /swagger-ui/index.html. El proxy reenvía ambas rutas a la API. La documentación permite inspeccionar estructuras y operaciones, pero no elimina las comprobaciones de sesión, CSRF, membresía ni titularidad. Las operaciones de escritura siguen requiriendo la autenticación y las cabeceras configuradas; no se añadió una personalización específica de Swagger para automatizar todo el intercambio de CSRF.

    La tabla utiliza P para administrador de plataforma, A para administrador con membresía en la tienda y C para titular de la cuenta. Las expresiones P/A no autorizan a cualquier administrador de otra tienda. Las rutas se presentan completas, con parámetros entre llaves, tal como se exponen en los controladores.
    ''')
    b.table('Endpoints principales expuestos por la implementación',['Método HTTP','Endpoint','Descripción','Rol autorizado'],[
        ['GET','/api/auth/csrf','Obtiene token CSRF','Público'],
        ['POST','/api/auth/register','Registra un usuario CUSTOMER','Público; CSRF requerido'],
        ['POST','/api/auth/login','Inicia sesión y emite cookie','Público; CSRF requerido'],
        ['GET','/api/auth/me','Identidad y membresías propias','Autenticado'],
        ['POST','/api/auth/logout','Revoca sesiones del usuario','Autenticado; CSRF'],
        ['GET / POST','/api/stores','Lista accesos / crea comercio','Autenticado / P'],
        ['POST','S/admins/{userId}','Asigna administrador','P'],
        ['GET','S/customers','Lista clientes según alcance','P / A; C solo el propio'],
        ['POST / PUT','S/customers; S/customers/{id}','Crea o modifica cliente y condiciones','P / A'],
        ['GET / POST / PUT','S/products; S/products/{id}','Consulta y mantenimiento de catálogo','Lectura autorizada; escritura P / A'],
        ['POST','S/sales/simulate','Calcula simulación sin registrar','P / A'],
        ['POST','S/sales','Registra compra con Idempotency-Key','P / A'],
        ['GET','S/purchases/{id}','Compra, condiciones, ítems y cronograma','P / A / C titular'],
        ['GET','S/accounts/{id}','Cuenta, obligaciones y movimientos','P / A / C titular'],
        ['GET','S/accounts/{id}/quote','Liquidación de lo exigible','P / A / C titular'],
        ['POST','S/payments','Registra pago con Idempotency-Key','P / A'],
        ['GET','S/accounts/{id}/export.csv','Exporta obligaciones','P / A / C titular'],
        ['POST','S/cycles/close','Genera cierres pendientes','P / A'],
        ['GET','S/purchases/{id}/yield','Rendimiento contractual y flujos','P / A / C titular'],
        ['GET','/v3/api-docs; /swagger-ui/index.html','Especificación y documentación visual','Público según SecurityConfig']
    ],[2.0,5.9,5.0,3.0])
    from PIL import Image
    original=Image.open(ROOT/'docs/evidencias/14-swagger.png')
    # Recorte superior de una captura auténtica; no se altera su contenido.
    cropped=ROOT/'docs/evidencias/informe-swagger-recorte.png'
    original.crop((0,0,original.width,min(original.height,1150))).save(cropped)
    b.image('Swagger UI obtenido del aplicativo ejecutado',cropped,'Recorte superior de docs/evidencias/14-swagger.png. La tabla precedente conserva los endpoints en texto editable.')
    b.heading('6.3.9 Trazabilidad entre el informe y el código fuente',2)
    b.paragraphs('''
    La matriz vincula los apartados del pseudocódigo corregido con los archivos y métodos implementados. Las rutas se expresan respecto de la raíz del repositorio y se verificaron contra archivos existentes. La clase financiera permite explicar la fórmula sin recorrer controladores; SalesService y Data deben consultarse cuando la pregunta se refiera a registro, autorización o concurrencia. La guía complementaria detalla ejemplos y comandos de ejecución individual, sin incorporar aquí una sección 6.5.
    ''')
    b.p('La correspondencia entre variables, fórmulas, persistencia y resultados sustenta el análisis del instrumento financiero solicitado por la rúbrica ABET. La separación del cálculo, la autorización y las transacciones aporta evidencia de aplicación de conocimientos matemáticos y de ingeniería para ICACIT. Esta correspondencia no asigna un puntaje ni sustituye la evaluación individual; no se inventan mediciones de costos, esfuerzo o participación (Universidad Peruana de Ciencias Aplicadas, s. f.-a, s. f.-b).')
    b.orientation(True)
    algorithms=[
        ['4.1','Conversión nominal y efectiva','InterestRateConverter','effectiveRate'],
        ['4.2','Días comerciales','CommercialDayCalculator','between; normalizedDay'],
        ['4.2','Corte y fecha de pago','BillingCycleCalculator','calculate'],
        ['4.3','Gracia y capitalización','GracePeriodCalculator','calculate'],
        ['4.4','Cuota francesa','FrenchAmortizationCalculator','installment'],
        ['4.4 / 4.7','Cronograma y ajuste final','FrenchAmortizationCalculator','schedule'],
        ['4.5','Compensatorio de pago único','CompensatoryInterestCalculator','calculate'],
        ['4.6','Interés moratorio','LateInterestCalculator','calculate'],
        ['4.8','Prelación de pagos','PaymentAllocationCalculator','allocate'],
        ['4.8','Coordinación financiera','FinancialCalculationService','calculate'],
    ]
    matrix=[[section,algorithm,FIN+cls+'.java',cls+'.'+method,TEST+cls+'Test.java'] for section,algorithm,cls,method in algorithms]
    matrix.append(['4.8','Límite y concurrencia',BASE+'sales/application/SalesService.java; '+BASE+'shared/infrastructure/Data.java','SalesService.prepare / purchase; Data.lock','backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java'])
    b.table('Localización de los algoritmos para la sustentación',['Apartado del informe','Algoritmo','Archivo fuente','Clase y método','Archivo de prueba'],matrix[:6],[1.7,3.4,7.0,4.3,8.1])
    b.doc.add_page_break()
    b.table('Localización de los algoritmos para la sustentación',['Apartado del informe','Algoritmo','Archivo fuente','Clase y método','Archivo de prueba'],matrix[6:],[1.7,3.4,7.0,4.3,8.1],continuation=True)
    b.heading('Referencias del capítulo',3)
    refs=[
        'Angular. (s. f.). *Anatomy of components*. Recuperado el 24 de noviembre de 2026, de https://angular.dev/guide/components',
        'C4 model. (s. f.). *Diagrams*. Recuperado el 24 de noviembre de 2026, de https://c4model.com/diagrams',
        'Grupo 4. (2026). *FiadoYa* [Informe parcial del curso SI642, Universidad Peruana de Ciencias Aplicadas]. Documento académico interno, archivo Plantilla Finanzas.docx (3).pdf.',
        'Oracle. (s. f.). *InnoDB transaction model*. MySQL 8.4 Reference Manual. Recuperado el 24 de noviembre de 2026, de https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html',
        'Spring. (s. f.). *OAuth 2.0 Resource Server JWT*. Spring Security. Recuperado el 24 de noviembre de 2026, de https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html',
        'Universidad Peruana de Ciencias Aplicadas. (2026). *Enunciado del trabajo final del curso SI642 Finanzas e Ingeniería Económica, ciclo 2026-20* [Documento del curso].',
        'Universidad Peruana de Ciencias Aplicadas. (s. f.-a). *Rúbrica de evaluación final ABET del curso SI642* [Matriz de evaluación académica interna].',
        'Universidad Peruana de Ciencias Aplicadas. (s. f.-b). *Rúbrica de evaluación final ICACIT del curso SI642* [Matriz de evaluación académica interna].',
        'Instrucciones para la exposición del trabajo final de la semana 15. (s. f.). [Documento del curso SI642, archivo Instrucciones_presentacion_final_Semana_15.pdf].',
        'Retroalimentación al Grupo 4 de la sección 7658. (s. f.). [Documento de evaluación del curso SI642, archivo Grupo_4_7658 (1).pdf].'
    ]
    for ref in sorted(refs,key=lambda value:value.casefold()):
        p=b.p(ref);p.paragraph_format.left_indent=__import__('docx').shared.Cm(1.27);p.paragraph_format.first_line_indent=__import__('docx').shared.Cm(-1.27)
        p.alignment=__import__('docx').enum.text.WD_ALIGN_PARAGRAPH.LEFT

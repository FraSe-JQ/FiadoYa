import json
from pathlib import Path
from decimal import Decimal
from report_builder import ROOT

def money(value):return f'{Decimal(value):.2f}'

def build(b):
    data=json.loads((ROOT/'docs/evidencias/informe-cap6-datos-reales.json').read_text(encoding='utf-8'))
    rows=data['results'];case=data['case'];purchase_id=case['id'];account_id=case['account_id'];payment_id=case['payment_id']
    b.heading('6.2 Base de datos',1)
    b.heading('6.2.1 Motor de base de datos',2)
    engine=rows['engine'][0]
    b.paragraphs(f'''
    El sistema ejecutado utiliza MySQL {engine['mysql_version']} y el motor de almacenamiento {engine['default_engine']}. La elección responde a la necesidad de relacionar clientes, cuentas, compras, obligaciones y pagos con claves foráneas, restricciones de unicidad y transacciones. El modelo de InnoDB permite combinar lecturas consistentes con bloqueos para operaciones que modifican saldos (Oracle, s. f.). La selección es coherente con un monolito transaccional y evita incorporar una base distinta para cada contexto.

    Spring Boot configura el DataSource y el pool HikariCP a partir de DB_URL, DB_USER y DB_PASSWORD. Spring Data JPA y Hibernate forman parte del conjunto de dependencias; el código de acceso implementado utiliza directamente EntityManager en el repositorio Data. No se declararon interfaces JpaRepository por entidad. Hibernate opera con ddl-auto: validate y open-in-view: false: comprueba el esquema existente y no mantiene el contexto abierto durante la representación de vistas.

    Flyway ejecuta V1__initial.sql y V2__additional_integrity.sql. La primera migración crea las tablas, las relaciones, los índices y los artículos iniciales; la segunda agrega restricciones NOT NULL y CHECK a columnas seleccionadas. El historial flyway_schema_history confirma la aplicación de ambas versiones. No se editan migraciones ya aplicadas para introducir cambios nuevos. En la ejecución se registró una advertencia de Flyway sobre MySQL 8.4; las migraciones y la validación JPA concluyeron satisfactoriamente, sin que ello constituya una certificación exhaustiva de compatibilidad.

    Las compras y los pagos se coordinan con @Transactional. El pool se configura con TRANSACTION_READ_COMMITTED; Data.lock utiliza PESSIMISTIC_WRITE y refresca la entidad después de obtener el bloqueo. Esto evita validar una compra con un saldo que hubiera sido cargado antes de esperar a una transacción concurrente. El bloqueo no pertenece al motor matemático: es una medida de consistencia de la capa de persistencia.
    ''')
    b.table('Migraciones observadas en la base ejecutada',['Versión','Descripción almacenada','success'],[[r['version'],r['description'],r['success']] for r in rows['migrations']],[2.0,11.9,2.0])
    b.heading('6.2.2 Modelo entidad-relación implementado',2)
    b.paragraphs('''
    La estructura comprobada contiene dieciocho tablas de aplicación y una tabla técnica de Flyway. El modelo se contrastó con V1 y V2 y con consultas a information_schema.columns y key_column_usage. Las exportaciones de la estructura real se conservan en docs/evidencias/esquema-real.tsv y relaciones-reales.tsv; las consultas utilizadas para este capítulo se incluyen en informe-cap6-consultas.sql.

    La vista general agrupa las entidades por finalidad. Las vistas específicas identifican atributos principales, claves primarias y foráneas y multiplicidades. Una FK no única permite varios registros dependientes; la unicidad de credit_accounts.customer_id limita a una cuenta por cliente, y la de payment_allocations.obligation_id limita a una asignación de pago por obligación. Las relaciones cuyos campos aceptan NULL no se consideran obligatorias: la notación 1:N de las figuras resume la multiplicidad máxima de registros vinculados, y la opcionalidad se precisa en el texto y en las restricciones reales. Por ejemplo, customers.user_id es opcional, mientras purchases.account_id y payments.account_id son NOT NULL después de V2.

    El conjunto de roles se representa en users.role mediante valores cerrados y un CHECK; no existe una tabla roles. La imagen de catálogo se conserva como products.image_url, sin tabla product_images. Las cuotas y obligaciones se unifican en payment_obligations. Las condiciones contractuales de la compra se conservan en purchases.terms_json, en lugar de una tabla purchase_credit_terms separada. Estas decisiones reducen duplicaciones y mantienen las funciones requeridas, sin afirmar que se reprodujo literalmente el diseño del primer hito.
    ''')
    for title,name,note in [
        ('Modelo general simplificado de las entidades de aplicación','er-general','La tabla técnica flyway_schema_history no forma parte del dominio comercial. Las relaciones completas se precisan en las vistas siguientes.'),
        ('Entidades de identidad, establecimientos y clientes','er-identidad','PK identifica clave primaria; FK, referencia; UK, unicidad. El vínculo del cliente con users es opcional; otras FK también admiten NULL según el esquema.'),
        ('Entidades del crédito, catálogo y compra','er-credito-ventas','Las relaciones 1:N expresan multiplicidad máxima. purchases.account_id y store_id son obligatorios; otras FK permiten NULL. terms_json contiene la instantánea contractual.'),
        ('Entidades de pagos, obligaciones e históricos','er-pagos-historicos','Una obligación admite como máximo una asignación, y una cuenta varios pagos y cierres. La unicidad cuenta/corte evita repetir un cierre.'),
        ('Entidades auxiliares de soporte y política de tasas','er-soporte-politica','support_tickets.user_id referencia users. help_articles e interest_rate_limits no declaran relaciones foráneas.')
    ]:b.figure(title,name,note,landscape=True)
    b.heading('6.2.3 Descripción de las tablas implementadas',2)
    b.paragraphs('''
    La tabla siguiente resume la finalidad de las tablas existentes; no reproduce el diccionario completo de columnas del Capítulo 5. El diccionario de ese capítulo debe actualizarse con la estructura implementada, especialmente las entidades de sesión, membresía, versiones crediticias, asignación de pagos y cierres. Las relaciones de compra y pago no se reducen a una única fila de deuda: se separan los hechos contratados, sus obligaciones y la cancelación posterior.
    ''')
    b.table('Tablas existentes y responsabilidad en el sistema',['Nombre de tabla','Finalidad','Módulo asociado'],[
        ['users','Identidad, rol, hash de contraseña y estado del usuario','IAM'],
        ['auth_sessions','Identificador de token, vencimiento y revocación','IAM'],
        ['stores','Datos y estado del establecimiento','Stores'],
        ['store_memberships','Asignación de administradores por establecimiento','IAM / Stores'],
        ['customers','Identificación, contacto, consentimiento y vínculo opcional con usuario','Customers'],
        ['credit_accounts','Cuenta del cliente, moneda y capital utilizado','Accounts'],
        ['credit_terms','Versiones de línea, calendario y tasas del cliente','Accounts / Finance'],
        ['products','Catálogo, precios contado/lista, moneda, imagen y modalidad','Catalog'],
        ['purchases','Compra y condiciones financieras históricas autocontenidas','Sales'],
        ['purchase_items','Productos, cantidades, nombres y precios históricos','Sales'],
        ['payment_obligations','Cronograma, capital, interés, importe, fecha y estado de cada obligación','Finance / Accounts'],
        ['payments','Recepción de dinero, conceptos y saldo de capital posterior','Payments'],
        ['payment_allocations','Desglose del pago por obligación cancelada','Payments'],
        ['billing_cycles','Instantáneas de compras y obligaciones por cuenta/corte','Reporting'],
        ['interest_rate_limits','Límites administrados por moneda, concepto, vigencia y fuente','Finance / Stores'],
        ['audit_logs','Responsable, acción, recurso y fecha de operaciones registradas','Shared'],
        ['support_tickets','Solicitudes almacenadas para revisión del equipo','Support'],
        ['help_articles','Contenido de ayuda editable por la plataforma','Support'],
        ['flyway_schema_history','Metadatos técnicos de las migraciones aplicadas','Infraestructura']
    ],[3.8,9.2,2.9])
    b.heading('6.2.4 Persistencia de las operaciones financieras',2)
    b.paragraphs(f'''
    El caso documentado corresponde a la compra {purchase_id}, cuenta {account_id} y pago {payment_id}, identificados en la base de demostración mediante consultas ejecutadas. La fecha operativa de compra fue el 06/10/2026 a las 10:38, con capital de S/ 164,00, tasa nominal anual de 24 % capitalizable cada 30 días, corte el día 15 a las 23:59 y pago el día 25. El financiamiento se contrató en tres cuotas. Las fechas de octubre y diciembre corresponden al reloj del perfil demo; no representan la fecha real del equipo en que se obtuvieron las evidencias.

    El proceso inicia en users, stores y store_memberships para determinar identidad y autorización. customers identifica al deudor y credit_accounts mantiene la moneda y la línea utilizada. credit_terms aporta la versión vigente al contratar; products proporciona los datos del catálogo. La transacción inserta purchases y purchase_items, guarda las condiciones de esa compra y genera tres filas en payment_obligations. Los importes almacenados utilizan DECIMAL(24,10), aunque las cantidades monetarias de negocio se calculan y presentan con dos decimales.
    ''')
    b.code('Consulta de la compra persistida',data['queries']['purchase'],language='sql')
    b.table('Valores obtenidos de la compra seleccionada',['Campo','Valor almacenado'],[
        ['id / store_id / account_id',f"{case['id']} / {case['store_id']} / {case['account_id']}"],
        ['purchased_at',case['purchased_at']],['financed',money(case['financed'])],['grace_interest',money(case['grace_interest'])],
        ['capitalized',money(case['capitalized'])],['cutoff',case['cutoff']],['period_zero',case['period_zero']]
    ],[5.2,10.7])
    b.paragraphs('''
    purchase_items conserva cada producto y su cantidad, además del precio contado, el precio de lista al crédito y el precio unitario utilizado. FinancingPolicy adopta el contado como base del principal para no duplicar intereses que pudieran estar incorporados en la lista. Por ello, los dos precios permanecen independientes y el subtotal contractual no se recalcula con el catálogo actualizado. En el caso ejecutado, dos unidades de arroz a S/ 52,00 y una de gas a S/ 60,00 forman el capital de S/ 164,00.
    ''')
    b.code('Consulta del detalle histórico de la compra',data['queries']['items'],language='sql')
    b.table('Detalle real de los ítems financiados',['Producto','Cant.','Contado','Lista crédito','Base unitaria','Subtotal'],[
        [r['product_name'],str(Decimal(r['quantity']).normalize()),money(r['cash_price']),money(r['credit_price']),money(r['unit_price']),money(r['subtotal'])] for r in rows['items']
    ],[4.3,1.5,2.3,2.6,2.6,2.6])
    b.paragraphs('''
    La gracia total abarca 19 días comerciales. Su interés redondeado es S/ 2,07 y se incorpora al capital utilizado de las cuotas, que pasa a S/ 166,07. El periodo cero es el 25/10/2026; la primera cuota vence un mes después. No existe una tabla independiente de periodos de gracia: purchases conserva grace_interest, capitalized y period_zero; purchased_at y period_zero permiten identificar sus fechas, y las condiciones históricas permiten reproducir el cálculo.

    payment_obligations representa simultáneamente el cronograma y las obligaciones. opening y closing conservan saldos del cronograma original, interest el compensatorio, principal la amortización y amount el importe contratado. Estos saldos de cronograma no se reescriben después de pagar: el indicador paid y las asignaciones registran la cancelación. La tabla siguiente muestra los valores reales de las tres filas, con las columnas monetarias presentadas a dos decimales.
    ''')
    b.code('Consulta del cronograma almacenado',data['queries']['schedule'],language='sql')
    b.table('Cronograma real de la compra',['N.º','Vencimiento','Saldo inicial','Interés','Capital','Cuota','Saldo final'],[
        [r['number'],r['due_date'],money(r['opening']),money(r['interest']),money(r['principal']),money(r['amount']),money(r['closing'])] for r in rows['schedule']
    ],[.9,2.5,2.6,2.1,2.5,2.5,2.8])
    b.paragraphs('''
    El total contratado asciende a S/ 172,76. La última cuota se ajusta a S/ 57,58 para amortizar todo el saldo de S/ 56,45 y cerrar en cero. Al consultar la deuda el 06/12/2026, solo la primera cuota de S/ 57,59 era exigible; sus 11 días comerciales de atraso, con TEA moratoria de prueba de 35 %, generaron S/ 0,53 de mora. La cotización calculada no crea una fila diaria de intereses: la mora cancelada se materializa en payments.penalty y payment_allocations.penalty cuando se registra el pago.

    PaymentService valida la recepción exacta de S/ 58,12, guarda el pago y crea una asignación para la primera obligación. La recepción se descompone en mora S/ 0,53, compensatorio S/ 3,32 y capital S/ 54,27. Se marca esa obligación como pagada y se resta únicamente el capital de credit_accounts.used. Las cuotas futuras permanecen pendientes, y el capital utilizado pasa de S/ 166,07 a S/ 111,80. El sistema registra el medio, la fecha operativa y el usuario responsable, pero no ejecuta un cobro bancario.
    ''')
    b.code('Consulta del pago y de su asignación',data['queries']['payment']+'\n'+data['queries']['allocations'],language='sql')
    payment=rows['payment'][0];allocation=rows['allocations'][0]
    b.table('Pago efectivamente registrado y desglose',['Dato','Resultado'],[
        ['Pago / cuenta',f"{payment['id']} / {payment['account_id']}"],['Fecha de pago',payment['paid_at']],['Monto recibido',money(payment['received'])],
        ['Mora / compensatorio / capital',f"{money(payment['penalty'])} / {money(payment['interest'])} / {money(payment['principal'])}"],
        ['Capital pendiente posterior',money(payment['remaining_capital'])],['Medio almacenado',payment['method']+' (efectivo)'],
        ['payment_allocations: payment_id / obligation_id',f"{allocation['payment_id']} / {allocation['obligation_id']}"]
    ],[8.4,7.5])
    b.table('Estado persistido de las obligaciones después del pago',['Obligación id','Cuota','paid convertido a entero'],[[r['id'],r['number'],r['paid']] for r in rows['schedule']],[5.3,3.5,7.1])
    b.code('Consulta del capital utilizado después de pagar',data['queries']['account'],language='sql')
    b.table('Saldo de la cuenta consultada',['Cuenta','Moneda','used'],[[r['id'],r['currency'],money(r['used'])] for r in rows['account']],[3.3,4.0,8.6])
    b.paragraphs('''
    Las consultas de este apartado son lecturas y no alteran los registros. Sus resultados originales se conservan en docs/evidencias/informe-cap6-datos-reales.json; el archivo SQL asociado permite repetirlas con los mismos identificadores. Las imágenes existentes del cronograma y del pago complementan estas tablas, pero las tablas editables reflejan directamente los datos de MySQL. No se han recreado pantallas artificiales como evidencia.
    ''')
    b.heading('6.2.5 Conservación de las condiciones crediticias históricas',2)
    b.paragraphs('''
    La observación del profesor exige que una modificación posterior de la tasa del cliente no altere compras previas. La implementación utiliza dos mecanismos complementarios. CreditService.version crea una fila nueva en credit_terms al modificar condiciones; CreditService.latest selecciona la versión más reciente para nuevas operaciones. Al contratar, SalesService.purchase serializa el objeto Terms en purchases.terms_json, junto con la moneda, el corte, el periodo cero, el capital, la gracia y el plazo registrados en sus columnas.

    Terms contiene moneda, límite, plazo máximo, día y hora de corte, día de pago y ambas tasas con porcentaje, tipo, periodicidad y capitalización. SalesService.snapshot reconstruye ese objeto desde la compra. PaymentService.penalty consulta la instantánea de la compra vinculada a la obligación y no CreditService.latest. De este modo, la mora sigue utilizando la tasa pactada, incluso cuando el cliente obtiene condiciones nuevas.

    terms_json es una columna LONGTEXT con contenido JSON serializado, no una columna MySQL JSON ni una firma criptográfica. La conservación histórica se garantiza por los flujos de aplicación que no reescriben la compra ni las versiones anteriores. No se implementaron triggers de inmutabilidad, sellado criptográfico o protección frente a un administrador que modifique directamente la base.
    ''')
    b.code('Consulta ejecutada de la tasa contractual histórica',data['queries']['contracted'],language='sql')
    b.table('Condiciones pactadas leídas desde terms_json',['Id','Tipo compensatorio','Porcentaje','Periodo (días)','Capitalización (días)','Mora (%)'],[
        [r['id'],r['rate_type'],r['rate_percent'],r['period_days'],r['capitalization_days'],r['penalty_percent']] for r in rows['contracted']
    ],[1.2,3.4,2.2,3.0,3.8,2.3])
    b.paragraphs('''
    La conservación frente a un cambio posterior también está respaldada por el caso ejecutado completeAcademicPurchaseAndLatePaymentArePersistedAndIdempotent, en backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java. Después de comprar con TNA 24 % y mora TEA 35 %, el caso agrega condiciones efectivas anuales de 99 % para ambos conceptos y vuelve a liquidar la compra original. Las aserciones comprueban que la mora permanece en S/ 0,53 y el total en S/ 58,12; tras pagar, el capital futuro es S/ 111,80. El resultado satisfactorio está registrado en el reporte JUnit. Los valores de 99 % pertenecen a esa base efímera de integración; no se atribuyen a la cuenta de demostración consultada en las tablas SQL de este apartado.
    ''')
    b.table('Contraste verificado de la prueba de conservación histórica',['Momento','Condición compensatoria','Condición moratoria','Resultado de la compra original'],[
        ['Contratación','TNA 24 %, capitalización de 30 días','TEA 35 %','Capital capitalizado 166,07'],
        ['Nueva versión del cliente','TEA 99 %','TEA 99 %','La instantánea anterior se conserva'],
        ['Liquidación de la compra anterior','Se utiliza la condición contractual','Se utiliza TEA 35 %','Mora 0,53; exigible 58,12; capital posterior 111,80']
    ],[2.9,4.1,3.5,5.4])
    b.heading('6.2.6 Integridad y seguridad de los datos',2)
    b.paragraphs('''
    Las claves primarias identifican los registros; las foráneas relacionan cuentas, compras, obligaciones y pagos. Las restricciones únicas incluyen correo de usuario, membresía tienda/usuario, documento por tienda y tipo, código de producto por tienda, clave de operación por tienda, número de obligación por compra, obligación cancelada y cuenta/corte. Los CHECK verifican, entre otros valores, importes no negativos, capital financiado positivo y rangos de plazo y calendario. Los índices por cuenta, fecha, vencimiento y vigencia apoyan las consultas de operación.

    V2 establece NOT NULL en columnas seleccionadas; no todas las FK del esquema son obligatorias. Tampoco se definieron claves foráneas compuestas que impidan por sí solas toda combinación de identificadores de tiendas distintas. El backend completa estas garantías con Access y con las comprobaciones de pertenencia de cuenta, cliente y producto en los servicios. Una restricción relacional no sustituye la autorización, y la autorización no debe presentarse como una restricción nativa de MySQL.

    SalesService y PaymentService bloquean la cuenta antes de modificar la línea. Cada petición financiera exige Idempotency-Key; si ya existe, se compara el hash SHA-256 del cuerpo serializado con el guardado y se devuelve la operación previa o se rechaza la reutilización con datos diferentes. La unicidad de la base constituye una segunda barrera. La asignación única por obligación, la liquidación completa y la prohibición de saldo negativo complementan el control de pagos.

    Los históricos se conservan mediante bajas lógicas de los maestros, condiciones versionadas e instantáneas de cierres. CycleService y CycleScheduler generan cierres idempotentes; la programación se ejecuta cada minuto en America/Lima y la acción manual utiliza el reloj operativo. Los cierres nuevos incluyen cuotas de compras anteriores con vencimiento en el periodo. Un cierre tardío conserva el estado al generarse y no reconstruye automáticamente todos los estados que existían en fechas pasadas; una nueva versión del algoritmo no reescribe los cierres ya almacenados.

    El volumen persistente evita perder registros al recrear los contenedores sin eliminar el volumen. Se dispone de scripts de copia de seguridad y se ejecutó un volcado local, pero no se ensayó su restauración. La producción requiere definir y comprobar restauración, TLS permanente, supervisión y gestión de secretos. No se implementó cifrado propio de columnas ni se afirma una certificación integral de seguridad. Las consultas finales registraron cero saldos inconsistentes y cero compras u obligaciones cruzadas entre tiendas en los datos comprobados.
    ''')

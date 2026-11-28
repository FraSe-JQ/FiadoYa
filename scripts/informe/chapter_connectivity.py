def build(b):
    b.heading('CAPÍTULO 6: Sistema de información',0)
    b.paragraphs('''
    El análisis del primer hito se materializó en FiadoYa, una aplicación web para administrar cuentas corrientes originadas por créditos comerciales de pequeños establecimientos. La implementación integra registro de usuarios, administración de comercios, clientes y productos, simulación y confirmación de compras, generación de obligaciones, consulta de cuentas y liquidación de pagos. Cada operación financiera se relaciona con registros persistentes y conserva las condiciones pactadas al contratarse.

    Este capítulo describe la conectividad, la base de datos y el código fuente del sistema ejecutado. El diseño distingue la interfaz utilizada en el navegador, la API que aplica las reglas del crédito y el almacenamiento relacional. El motor financiero utiliza aritmética decimal y clases independientes de HTTP y de la persistencia; esta separación permite explicar los algoritmos del Capítulo 4 mediante sus fórmulas, métodos y resultados numéricos. El entorno comprobado corresponde a una instalación local con Docker Desktop y acceso temporal mediante Cloudflare Tunnel; la máquina virtual de producción permanece como alternativa de despliegue, no como infraestructura aprovisionada.
    ''')
    b.heading('6.1 Conectividad',1)
    b.heading('6.1.1 Arquitectura general del sistema',2)
    b.paragraphs('''
    FiadoYa emplea una arquitectura de tres capas físicas. La presentación corresponde a una aplicación Angular que se ejecuta en el navegador; Nginx distribuye los archivos estáticos y actúa como proxy inverso. La capa de aplicación está constituida por un backend Java con Spring Boot, que expone una API REST y concentra la autorización, las operaciones transaccionales y el cálculo financiero. La capa de datos utiliza MySQL 8.4.7 para conservar identidades, condiciones crediticias, compras, cronogramas, pagos e históricos.

    Participan tres perfiles: el administrador de plataforma gestiona establecimientos y asignaciones; el administrador de comercio opera los recursos de las tiendas donde tiene membresía; el cliente consulta exclusivamente sus cuentas. Una misma persona puede administrar un comercio y figurar como cliente de otro sin adquirir permisos administrativos en este último. No existe comunicación directa entre el navegador y MySQL: toda consulta o modificación pasa por la API y sus controles de acceso.

    La aplicación web constituye el sistema utilizado por los usuarios; el navegador es el programa que interpreta su interfaz; Angular es el código de presentación ejecutado en ese navegador; Nginx es el servidor web; y Spring Boot es la aplicación del servidor. Estas funciones se mantienen separadas, aunque sus componentes se ejecuten en un mismo equipo durante la demostración.
    ''')
    b.figure('Arquitectura general implementada de FiadoYa','arquitectura-general','Se representan las responsabilidades y los recorridos definidos en frontend/src, backend/src y docker-compose.yml. Las flechas no implican microservicios.')
    b.heading('6.1.2 Arquitectura lógica',2)
    b.paragraphs('''
    La organización lógica del frontend se basa en componentes autónomos. AppComponent conserva la sesión visible, el comercio activo y la vista seleccionada; los componentes de autenticación, punto de venta, cuenta y rendimiento realizan las interacciones específicas. ApiService centraliza las solicitudes con HttpClient. La dependencia @angular/router está declarada, pero el código no configura provideRouter, Routes ni un router-outlet: la navegación implementada utiliza la propiedad page, el método navigate y condiciones de plantilla. Por ello, las vistas no deben describirse como rutas Angular independientes.

    El backend es un monolito modular organizado por los contextos iam, stores, customers, catalog, sales, finance, payments, accounts, reporting, support y shared. Los controladores de api reciben las solicitudes; los servicios de application coordinan operaciones del crédito; finance/domain contiene los calculadores puros; y shared/infrastructure reúne las entidades JPA y el repositorio Data. La separación es pragmática: los mantenimientos sencillos se ejecutan en controladores transaccionales, mientras que compras y pagos disponen de servicios de aplicación propios. No se implementa una arquitectura hexagonal completa ni una separación estricta por puertos y adaptadores.

    La Figura de contenedores utiliza la perspectiva C4 para diferenciar unidades de ejecución y almacenamiento, no clases del código. En esta notación, un contenedor lógico no equivale necesariamente a un contenedor Docker: Angular se ejecuta en el navegador, mientras Nginx, la API y MySQL se despliegan como servicios de Compose. La documentación del modelo C4 distingue las vistas de contexto, contenedores y componentes según su nivel de abstracción (C4 model, s. f.).
    ''')
    b.figure('Vista C4 de contenedores lógicos','c4-contenedores','El frontend Angular se ejecuta en el navegador. Los archivos se sirven desde Nginx; la API y MySQL son procesos separados.',landscape=True)
    b.heading('6.1.3 Arquitectura física',2)
    b.paragraphs('''
    El entorno ejecutado reside en un equipo Windows con Docker Desktop y motor Linux. Docker Compose inicia tres servicios: mysql, backend y frontend. El servicio frontend publica el puerto 80 de Nginx en 127.0.0.1:4200 del equipo anfitrión. La API escucha en el puerto interno 8080 y MySQL en el 3306; ninguno de estos dos servicios publica un puerto hacia el equipo cliente. La aparición de 3306/tcp en docker compose ps indica un puerto del contenedor, no una publicación en la interfaz del anfitrión.

    La red web conecta Nginx con la API. La red database, declarada internal: true, permite la comunicación entre el backend y MySQL. El volumen mysql_data se monta en /var/lib/mysql y conserva la información al recrear contenedores sin eliminar el volumen. Los health checks y las condiciones depends_on retrasan el inicio de componentes dependientes hasta que sus servicios necesarios estén disponibles.

    Para acceso externo de demostración se ejecutó cloudflared en el equipo anfitrión, apuntando a http://localhost:4200. Cloudflare proporciona una URL HTTPS temporal y transporta las solicitudes hacia Nginx; esta configuración no convierte al equipo en una VM de producción ni representa un despliegue permanente. El proxy conserva el protocolo HTTPS recibido mediante X-Forwarded-Proto y el backend utiliza forward-headers-strategy: framework. En el acceso HTTPS comprobado se emitió la cookie de sesión con Secure; en HTTP local este atributo depende de request.isSecure().

    Se prepararon instrucciones para una VM Ubuntu con Docker Compose, pero no se aprovisionó ni se desplegó dicha máquina. El diagrama distingue el entorno efectivamente ejecutado de esa posibilidad de operación futura. No se implementaron Kubernetes, balanceadores, servicios administrados de base de datos ni infraestructura distribuida.
    ''')
    b.figure('Despliegue local ejecutado y acceso temporal','despliegue-real','El volumen y las redes corresponden a docker-compose.yml. La alternativa Ubuntu se documentó, pero no se representa como un servidor existente.',landscape=True,width=19)
    b.heading('6.1.4 Comunicación entre componentes',2)
    b.paragraphs('''
    Cuando el usuario confirma una operación, el componente Angular construye un objeto de solicitud y lo envía mediante ApiService. El navegador utiliza el mismo origen de la aplicación para /api. Nginx reenvía la solicitud al backend, donde Spring Security valida la sesión y la protección CSRF, y el controlador realiza la validación de entrada. El servicio de aplicación consulta o modifica entidades mediante JPA; el controlador devuelve JSON y Angular actualiza la vista. El navegador puede mostrar cálculos preliminares de subtotales, pero el importe contractual se determina nuevamente en el servidor con datos persistidos.

    Nginx utiliza el resolvedor DNS de Docker 127.0.0.11 y renueva la resolución cada diez segundos, de modo que puede localizar nuevamente el backend después de recrearlo. No se implementaron WebSocket, colas de mensajería, gRPC ni comunicación entre microservicios. El único acceso adicional activado durante la demostración fue el túnel temporal; no existe integración con RENIEC, SUNAT o pasarelas de pago.
    ''')
    b.table('Comunicación efectivamente implementada',['Componente origen','Componente destino','Protocolo','Formato de intercambio','Finalidad'],[
        ['Navegador','Nginx','HTTP local; HTTPS en el acceso Cloudflare','HTML, CSS, JavaScript, fuentes e imágenes','Cargar y ejecutar la interfaz'],
        ['Angular / ApiService','API, a través de Nginx','HTTP REST; HTTPS hasta el punto de acceso externo','JSON, cookies y cabeceras HTTP','Consultar y registrar operaciones'],
        ['Nginx','Backend :8080','HTTP en la red web','JSON y cabeceras reenviadas','Actuar como proxy inverso'],
        ['Backend / JPA','MySQL :3306','Protocolo MySQL sobre TCP mediante JDBC','SQL parametrizado y resultados relacionales','Persistir y consultar datos'],
        ['Navegador autenticado','API de exportación','HTTP GET mediante el proxy','CSV','Descargar el cronograma de una cuenta'],
        ['Cloudflare / agente local','Nginx del equipo anfitrión','Túnel de Cloudflare; HTTP hacia localhost:4200','Solicitudes y respuestas HTTP','Acceso temporal de demostración']
    ],[2.6,2.6,2.7,4.0,4.0])
    b.heading('6.1.5 Autenticación, autorización y seguridad',2)
    b.paragraphs('''
    AuthController.register recibe correo, contraseña y nombre mediante un DTO validado. El correo se normaliza y la contraseña se transforma con BCrypt, configurado con coste 12 en SecurityConfig.passwords. La entidad users conserva password_hash, no la contraseña original. El registro público asigna siempre CUSTOMER, incluso si se envía un atributo adicional de rol; no existe autoinscripción pública como administrador de plataforma.

    En el inicio de sesión se verifica que el usuario esté activo y que BCrypt.matches confirme la contraseña. Se inserta un registro en auth_sessions con identificador de token y expiración real de una hora. NimbusJwtEncoder firma un JWT HMAC SHA-256 que incluye emisor, sujeto, identificador, emisión y vencimiento. El token se entrega en la cookie FIADOYA_SESSION, configurada como HttpOnly, SameSite=Strict, ruta / y duración de 3600 segundos; Secure se activa cuando la solicitud es reconocida como HTTPS. Las credenciales y los tokens no se incluyen en el contenido de los informes ni en el repositorio.

    Spring Security OAuth2 Resource Server se utiliza para validar un JWT propio; no se implementó un servidor OAuth externo ni autenticación federada. La resolución acepta un encabezado Bearer o la cookie de sesión. Además de comprobar el token, el servidor consulta auth_sessions para verificar que no esté revocada y valida el estado del usuario y la fecha de expiración. La configuración STATELESS evita HttpSession, pero existe estado de revocación persistido: no se trata de una sesión exclusivamente autocontenida en el JWT. El cierre de sesión revoca todas las sesiones activas del usuario y solicita eliminar la cookie del navegador (Spring, s. f.).

    Las operaciones que modifican datos requieren CSRF. El cliente obtiene el token desde /api/auth/csrf; la cookie XSRF-TOKEN es accesible para que HttpClient envíe X-XSRF-TOKEN. CORS utiliza el origen configurado en CORS_ORIGIN y permite los métodos y cabeceras definidos en SecurityConfig. El registro y el login son endpoints públicos respecto de autenticación, pero no están excluidos de CSRF. Los endpoints de salud, Swagger y OpenAPI también están permitidos por configuración; el resto requiere autenticación.

    Access.managesStore exige el rol apropiado y una membresía del comercio consultado, salvo el administrador de plataforma. Access.account verifica adicionalmente la tienda de la cuenta y, cuando no existe permiso administrativo en ella, la titularidad del cliente vinculado. CustomerController aplica la misma distinción al listar clientes. El rol STORE_ADMIN en un comercio no concede acceso general a otro donde el usuario únicamente figura como cliente. managedStoreIds facilita la presentación del menú, pero la decisión de autorización permanece en el backend.
    ''')
    b.p('En la tabla de permisos, Plataforma corresponde a PLATFORM_ADMIN; Comercio, a STORE_ADMIN; y Cliente, a CUSTOMER. La membresía y la titularidad restringen el alcance de cada operación.')
    b.table('Roles y permisos según la implementación',['Operación','Plataforma','Comercio','Cliente'],[
        ['Registrar establecimientos y asignar administradores','Permitido','No permitido','No permitido'],
        ['Consultar establecimientos','Todos','Con membresía o vínculo de cliente','Con vínculo de cliente'],
        ['Mantener clientes y catálogo','Permitido por tienda','Solo tiendas administradas y activas','No permitido'],
        ['Simular y confirmar compras','Permitido en comercio activo','Solo tiendas administradas y activas','No permitido'],
        ['Consultar cuentas y cronogramas','Todas las cuentas','Cuentas de tiendas administradas; en otras, solo la propia','Exclusivamente las propias'],
        ['Registrar pagos y cierres','Permitido','Solo tiendas administradas y activas','No permitido'],
        ['Configurar límites y editar artículos','Permitido','No permitido','No permitido'],
        ['Cambiar el reloj de demostración','Solo con perfil demo','No permitido','No permitido'],
        ['Registrar y consultar soporte','Registro propio y lectura de solicitudes','Registro y lectura propios','Registro y lectura propios']
    ],[4.9,3.5,4.2,3.3])
    b.paragraphs('''
    Las variables DB_PASSWORD, DB_ROOT_PASSWORD, JWT_SECRET y las credenciales de bootstrap se proporcionan mediante .env y Compose. .gitignore excluye .env, .local, dependencias, compilados y las referencias académicas privadas. Bootstrap crea el primer PLATFORM_ADMIN únicamente cuando se suministran las variables correspondientes y todavía no existe ese rol en la base; exige una contraseña de 12 a 72 caracteres. El archivo .env.example describe las variables sin incluir sus valores reales.

    Los DTO aplican restricciones de formato y magnitud; Errors centraliza errores de entrada, falta de recurso, denegación de acceso y conflictos de integridad. La idempotencia y los bloqueos de las operaciones financieras se explican en 6.2.6 y 6.3.5. Estas medidas no equivalen a una auditoría integral ni a certificación legal; el alcance implementado no incluye un procedimiento de prepago ni validación automática de normativa vigente.
    ''')
    b.figure('Secuencia real de autenticación y validación de sesión','secuencia-autenticacion','Se sintetizan AuthController, SecurityConfig y Data. El token y las contraseñas se omiten de la figura.',landscape=True)
    b.heading('6.1.6 Infraestructura y requerimientos de hardware',2)
    b.paragraphs('''
    El entorno observado utiliza Docker Desktop sobre Windows y contenedores Linux. Las compilaciones del backend se realizan con Maven 3.9.11 y Java 21; el frontend se construye con Node.js 24.13.1 dentro de su Dockerfile. La imagen de ejecución del backend contiene el JRE y se ejecuta como un usuario sin privilegios de root creado en ese Dockerfile. El navegador no necesita Java ni MySQL instalados.

    La distribución Compose describe la infraestructura de ejecución; la guía de despliegue propone su reproducción en Ubuntu. No se dispone de mediciones de carga ni de un dimensionamiento validado por usuarios concurrentes. Por tanto, los recursos de la tabla se clasifican como condiciones de software observadas o estimaciones de planificación, y no como consumos medidos o características de una VM contratada.
    ''')
    b.table('Condiciones de ejecución y recomendaciones no medidas',['Entorno','Software necesario','Hardware o condición','Naturaleza del dato'],[
        ['Desarrollo con contenedores','Docker Engine/Desktop y Compose; Node.js para scripts de preparación; editor e IDE','Equipo compatible con contenedores Linux y virtualización','Software utilizado; capacidad no medida'],
        ['Desarrollo fuera de contenedores','JDK 21, Maven 3.9.11, Node.js 24 compatible con Angular 21 y MySQL 8.4','Acceso local a la base mediante una configuración de desarrollo explícita','Alternativa descrita; no es el despliegue Compose predeterminado'],
        ['Servidor Ubuntu propuesto','Docker Engine y Compose; proxy TLS y dominio si se publica permanentemente','2 vCPU, 4 GB de RAM y 10 GB de disco libre como punto de partida','Estimación orientativa, sin prueba de capacidad'],
        ['Dispositivo cliente','Navegador actual con JavaScript, cookies y acceso al servidor','Pantalla de escritorio o móvil y conectividad; sin requisitos de CPU o RAM medidos','Interfaz responsive comprobada; sin umbral de hardware certificado']
    ],[2.7,5.0,4.9,3.3])

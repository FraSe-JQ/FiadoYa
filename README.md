# FiadoYa

Aplicación de crédito comercial multitienda para SI642 — Finanzas e Ingeniería Económica, UPC, 2026-20, sección 7658, Grupo 4.

Administra comercios, clientes, condiciones versionadas, catálogo, ventas multiproducto, método francés con gracia total, pago único, mora y liquidación completa. Incluye portal del cliente, ayuda por campo, reportes, rendimiento contractual, CSV, auditoría y cierres idempotentes.

## Requisitos para ejecutar el proyecto

| Requisito | Windows / macOS | Ubuntu / VM Linux |
|---|---|---|
| Docker y Compose V2 | Docker Desktop iniciado, con contenedores Linux; en Windows, backend WSL 2 | Docker Engine iniciado y plugin Docker Compose |
| Node.js 24 | Para los scripts de configuración y datos demo; también pueden ejecutarse con Docker | Opcional: abajo se muestran los scripts ejecutados con Docker |
| Git | Solo si se obtiene o actualiza el proyecto mediante Git | Solo si se obtiene o actualiza el proyecto mediante Git |
| Conectividad | Internet para descargar imágenes y dependencias durante la primera compilación | Igual; para acceso remoto, puerto TCP 4200 permitido en el firewall |

Como referencia inicial se proponen 2 vCPU, 4 GB de RAM y al menos 10 GB de disco libre; la compilación puede necesitar más recursos. No es un dimensionamiento validado mediante carga.

**No necesitas instalar Java, Maven, Angular CLI, Nginx ni MySQL en tu equipo para ejecutar con Docker.** Los Dockerfiles descargan las dependencias y compilan frontend y backend dentro de contenedores. Node local solo se utiliza para los scripts si no eliges su alternativa Docker.

## Carpeta desde la que se ejecutan los comandos

Clona el repositorio o extrae su ZIP. Abre una terminal en la raíz de `FiadoYa`, donde están `docker-compose.yml`, `scripts/`, `frontend/` y `backend/`. No ejecutes Compose desde dentro de `frontend` o `backend`.

Si utilizas Git, reemplaza `URL_DEL_REPOSITORIO` por la dirección real:

```sh
git clone URL_DEL_REPOSITORIO FiadoYa
cd FiadoYa
```

Si ya tienes los archivos, entra directamente a su carpeta. Por ejemplo, en Ubuntu:

```sh
cd ~/apps/FiadoYa
```

O en PowerShell de Windows, ajustando la ruta a tu equipo:

```powershell
cd "D:\DB\FiadoYa"
```

## Iniciar en Windows / macOS con Node.js 24

Desde la raíz del proyecto, con Docker Desktop iniciado:

```sh
docker version
docker compose version
node --version
node scripts/setup-env.cjs
docker compose up -d --build
docker compose ps
```

Cuando los tres servicios aparezcan como `healthy`, carga los datos ficticios si deseas una demostración:

```sh
node scripts/demo-seed.cjs
```

## Iniciar en Ubuntu / VM sin instalar Node

Desde la raíz del proyecto. Estos comandos usan `sudo` para acceder a Docker:

```sh
sudo docker version
sudo docker compose version
sudo docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/app" -w /app node:24.13.1 node scripts/setup-env.cjs
chmod 600 .env
sudo docker compose up -d --build
sudo docker compose ps
```

Cuando los tres servicios aparezcan como `healthy`, carga opcionalmente la demostración:

```sh
sudo docker run --rm --user "$(id -u):$(id -g)" --network host -v "$PWD:/app" -w /app node:24.13.1 node scripts/demo-seed.cjs
cat .local/demo-credentials.json
```

Si ya tienes Node.js 24, puedes usar `node scripts/setup-env.cjs` y `node scripts/demo-seed.cjs` también en Ubuntu. `--network host` en el ejemplo anterior está pensado para Linux. No es necesario instalar las dependencias npm del proyecto para estos dos scripts.

## Acceso y credenciales

Abrir [FiadoYa local](http://localhost:4200) y [Swagger](http://localhost:4200/swagger-ui/index.html). Las credenciales de plataforma se generan en `.env`; las de los usuarios ficticios se guardan en `.local/demo-credentials.json`. Ambos archivos son locales e ignorados por Git. No se imprimen ni se publican contraseñas.

En `.env`, `BOOTSTRAP_EMAIL` y `BOOTSTRAP_PASSWORD` corresponden al administrador inicial. Cada instalación genera secretos nuevos. `setup-env.cjs` conserva `.env` si ya existe; copiar solamente `.env` no copia los usuarios ni los datos de otra instalación. El administrador inicial se crea durante el primer arranque, y la carga demo crea los otros tres accesos. No publiques estos archivos.

Para consultar las credenciales en Ubuntu:

```sh
grep -E '^BOOTSTRAP_(EMAIL|PASSWORD)=' .env
cat .local/demo-credentials.json
```

En PowerShell:

```powershell
Get-Content .env | Select-String '^BOOTSTRAP_(EMAIL|PASSWORD)='
Get-Content .local/demo-credentials.json
```

El archivo de credenciales demo solo existe después de completar la carga. Si `.local/demo.json` ya existe, el script conserva los datos y no los vuelve a generar.

La carga demo agrega dos comercios de giros distintos, administradores separados, cuatro cuentas, cinco productos, cuatro compras y un pago. Para reproducir la mora, la plataforma puede ajustar el reloj desde Configuración en el perfil `demo`. El reloj es global al proceso y se reinicia al reiniciar la API.

`docker compose down` conserva el volumen de datos. No utilizar `down -v` si se requiere conservar el historial. MySQL y la API no publican puertos; solo se expone Nginx en `127.0.0.1:4200`.

## Acceso desde otra computadora o por IP de una VM

Edita únicamente estas variables en `.env`, reemplazando `IP_DE_TU_VM` por la IP pública actual (o por la IP de red local si es otro equipo de la misma red):

```dotenv
HTTP_BIND=0.0.0.0
HTTP_PORT=4200
CORS_ORIGIN=http://IP_DE_TU_VM:4200
```

Conserva los secretos y las demás variables. Aplica el cambio desde la raíz:

```sh
sudo docker compose up -d
sudo docker compose ps
curl -I --max-time 10 http://127.0.0.1:4200
```

En Windows / macOS usa `docker` sin `sudo`; en PowerShell, `curl.exe` para la prueba HTTP. Frontend debe mostrar `0.0.0.0:4200->80/tcp`. Permite TCP 4200 en el firewall del sistema y del proveedor cloud, según corresponda. Abre `http://IP_DE_TU_VM:4200` usando HTTP. Cambiar CORS no abre puertos.

## Diagnóstico y operación

Desde la raíz del proyecto, en Ubuntu:

```sh
sudo docker compose ps -a
sudo docker compose logs --tail=100 backend
sudo docker compose logs --tail=100 frontend
sudo docker compose logs --tail=100 mysql
```

Si faltan `DB_PASSWORD`, `DB_ROOT_PASSWORD` o `JWT_SECRET`, revisa que exista `.env` en la raíz y tenga valores; `.env.example` contiene campos vacíos y no basta con copiarlo sin completarlos. Si `node` no existe, usa los ejemplos Docker de arriba. Si HTTP responde dentro de la VM pero no desde fuera, revisa la publicación del puerto, la IP y el firewall cloud.

La [guía de despliegue](docs/despliegue.md) detalla la preparación y el firewall de Google Cloud. La [guía de comandos de la VM](docs/comandos-vm.md) incluye conexión a MySQL, consultas SQL, logs, actualizaciones, respaldos y restauración de prueba.

## Tecnologías fijadas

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

Las dependencias administradas de Spring Security, Spring Data JPA, Flyway, JUnit 5, Mockito y MySQL Connector/J quedan fijadas por el BOM de Spring Boot en [pom.xml](backend/pom.xml). El frontend conserva `package-lock.json`. El backend utiliza JWT con expiración, sesiones persistidas, cookie HttpOnly, CSRF y BCrypt; la autorización multitienda ocurre en el servidor.

## Arquitectura y código

El monorepo contiene `frontend/`, `backend/`, `infrastructure/`, `docs/`, `scripts/` y `tests/`. El backend es un monolito modular de tres capas. Los nueve calculadores/coordinadores financieros están en [finance/domain](backend/src/main/java/pe/fiadoya/finance/domain) y son independientes de Spring y MySQL.

- [Guía de sustentación del código](docs/guia-sustentacion-codigo.md): rutas, métodos, fórmulas, ejemplos y pruebas individuales.
- [Modelo financiero](docs/modelo-financiero.md) y [pseudocódigo corregido](docs/pseudocodigo-financiero.md).
- [Arquitectura](docs/arquitectura.md), [modelo de datos](docs/modelo-base-de-datos.md) y [recorrido de compra/pago](docs/trazabilidad-operaciones.md).
- [Matriz de trazabilidad](docs/matriz-trazabilidad.md), [decisiones técnicas](docs/decisiones-tecnicas.md) y [registro de apoyo IA](docs/registro-apoyo-ia.md).
- [Documentación del informe](docs/informe/6.1-conectividad.md), [base de datos](docs/informe/6.2-base-de-datos.md) y [código fuente](docs/informe/6.3-codigo-fuente.md).
- [Manual](docs/manual-usuario.md), [demostración](docs/guia-demostracion.md) y [despliegue Ubuntu](docs/despliegue.md).

## Verificación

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

Las E2E crean un comercio ficticio nuevo por ejecución. No se deben ejecutar contra producción. Los resultados realmente obtenidos están en [resultados-pruebas](docs/resultados-pruebas.md), las capturas en [evidencias](docs/evidencias/) y el estado de trabajo en [PROGRESS.md](PROGRESS.md).

## Alcance y limitaciones

El precio contado constituye la base de financiamiento; el precio lista crédito se conserva independientemente. Los cálculos usan BigDecimal, precisión 34, base comercial 30/360 explícita y redondeo monetario HALF_UP. Los intereses de prueba no son tasas normativas verificadas.

El flujo ordinario exige el pago exacto de todas las obligaciones exigibles. El procedimiento legal de prepago es distinto y no está implementado. No se declara cumplimiento legal integral. Los límites de tasas requieren una fuente y vigencia verificadas. No se incluyen stock, impuestos, facturación ni conexión a RENIEC/SUNAT.

Se realizó un despliegue de demostración en una VM Ubuntu de Google Cloud; se verificaron los tres contenedores saludables, la respuesta HTTP local y la generación de usuarios demo. Esto no equivale a una validación de producción o de capacidad bajo carga. El soporte guarda solicitudes; no inventa ni envía mensajes a canales externos. Los datos humanos del registro IA, la validación legal y los materiales finales de presentación deben ser completados por el equipo.

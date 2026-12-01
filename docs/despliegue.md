# Instalación y despliegue

## Ejecución local reproducible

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

## Preparación del equipo y carpeta de ejecución

Para desplegar con Docker no se necesita instalar Java, Maven, Angular CLI, Nginx ni MySQL en el equipo anfitrión: las imágenes incluyen las herramientas y dependencias. Node.js 24 solo es necesario si se ejecutan los scripts directamente; también pueden ejecutarse con Docker.

Instala y arranca Docker siguiendo las instrucciones oficiales del sistema:

- [Docker Desktop para Windows](https://docs.docker.com/desktop/setup/install/windows-install/), con contenedores Linux y WSL 2 preparado según la documentación.
- [Docker Desktop para macOS](https://docs.docker.com/desktop/setup/install/mac-install/).
- [Docker Engine y plugin Compose para Ubuntu](https://docs.docker.com/engine/install/ubuntu/).

Se necesita conexión a Internet durante la descarga inicial y la compilación. Como referencia inicial se proponen 2 vCPU, 4 GB RAM y 10 GB de disco libre; la compilación puede necesitar más recursos. No es un dimensionamiento validado por pruebas de carga.

Clona el repositorio (Git es opcional si se extrae un ZIP). Reemplaza la URL:

```bash
git clone URL_DEL_REPOSITORIO FiadoYa
cd FiadoYa
```

Todos los comandos de esta guía parten de la raíz, donde están `docker-compose.yml`, `scripts/`, `frontend/` y `backend/`. No se ejecutan dentro de `frontend/` ni de `backend/`.

Ejemplo Ubuntu, si el repositorio ya fue copiado a la VM:

```bash
cd ~/apps/FiadoYa
ls
sudo docker version
sudo docker compose version
```

Ejemplo PowerShell, ajustando la ruta a la computadora:

```powershell
cd "D:\DB\FiadoYa"
Get-ChildItem
docker version
docker compose version
```

Los comandos de Ubuntu siguientes usan `sudo docker`. En Windows/macOS usa `docker` sin `sudo`. Si Docker no responde en Ubuntu, revisa `sudo systemctl status docker --no-pager`. En Windows/macOS, verifica que Docker Desktop esté iniciado.

## Instalación en Ubuntu sin Node.js

Desde la raíz, genera `.env` usando un contenedor Node. El usuario indicado evita crear el archivo como root:

```bash
sudo docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/app" -w /app node:24.13.1 node scripts/setup-env.cjs
chmod 600 .env
```

Si ya tienes Node.js 24, puedes usar `node scripts/setup-env.cjs` en su lugar. No necesitas `npm install` para estos scripts. El generador conserva `.env` si existe; cada instalación nueva genera secretos diferentes.

No basta con copiar `.env.example` sin completar sus campos. Las variables son:

| Variable | Función |
| --- | --- |
| `DB_PASSWORD` | Contraseña del usuario MySQL `fiadoya`. |
| `DB_ROOT_PASSWORD` | Contraseña root de MySQL. |
| `JWT_SECRET` | Firma de tokens de autenticación. |
| `BOOTSTRAP_EMAIL` / `BOOTSTRAP_PASSWORD` | Credenciales del administrador inicial. |
| `APP_PROFILE` | `demo` para demostración; `default` fuera de ese entorno. |
| `HTTP_BIND` | Dirección de escucha del puerto publicado. |
| `HTTP_PORT` | Puerto de acceso, por defecto `4200`. |
| `CORS_ORIGIN` | Origen del navegador, con protocolo y puerto. |

Para acceso únicamente desde la VM, conserva `HTTP_BIND=127.0.0.1` y `CORS_ORIGIN=http://localhost:4200`. Para entrar desde otra computadora, edita `.env` con `nano .env` y cambia estas líneas, conservando los secretos:

```dotenv
HTTP_BIND=0.0.0.0
HTTP_PORT=4200
CORS_ORIGIN=http://IP_DE_TU_VM:4200
```

Reemplaza `IP_DE_TU_VM` por la IP pública actual; si es una computadora en la misma red, usa su IP local.

Construye e inicia desde la raíz:

```bash
sudo docker compose config --quiet
sudo docker compose up -d --build
sudo docker compose ps
```

La primera compilación puede tardar varios minutos. Espera a que MySQL, backend y frontend aparezcan `healthy`. Las migraciones de la base se aplican al iniciar el backend. No se necesita importar un SQL inicial manualmente.

Verifica:

```bash
curl -I --max-time 10 http://127.0.0.1:4200
sudo docker compose port frontend 80
sudo docker compose exec backend wget -qO- http://127.0.0.1:8080/actuator/health
```

Para acceso externo, Docker debe publicar `0.0.0.0:4200->80/tcp`. Abre `http://IP_DE_TU_VM:4200` usando HTTP. MySQL y backend no publican puertos en la VM. Actuator se comprueba dentro del backend: Nginx no expone esa ruta.

## Firewall para acceso remoto

Permite TCP 4200 en el firewall del sistema y del proveedor, según corresponda. Cambiar CORS no abre puertos.

En Google Cloud:

1. Abre [reglas de firewall de VPC](https://console.cloud.google.com/networking/firewalls/list) y selecciona el proyecto de la VM.
2. Crea una regla de firewall de VPC, sin crear una política nueva.
3. Nombre: `fiadoya-4200`; red: la misma de la VM; dirección: entrada; acción: permitir.
4. Destinos: etiqueta de red `fiadoya`.
5. Origen: tu IP pública con `/32` para acceso restringido, o `0.0.0.0/0` si necesitas acceso público durante la exposición.
6. Protocolo: TCP; puerto: `4200`.
7. En Compute Engine, edita la VM, añade la etiqueta de red `fiadoya` conservando las existentes y guarda.

Otras políticas también pueden afectar el tráfico. Consulta las [instrucciones oficiales de firewall](https://docs.cloud.google.com/firewall/docs/using-firewalls).

Si UFW está instalado y activo, permite también `sudo ufw allow 4200/tcp`. `ufw: command not found` indica que no está instalado; no hace falta instalarlo para configurar el firewall cloud. No actives UFW sin preparar antes el acceso SSH.

## Datos y accesos de demostración

Paso opcional para una instalación demo. Requiere `APP_PROFILE=demo`, los tres servicios saludables y las credenciales de bootstrap correctas en `.env`.

En Ubuntu sin Node:

```bash
sudo docker run --rm --user "$(id -u):$(id -g)" --network host -v "$PWD:/app" -w /app node:24.13.1 node scripts/demo-seed.cjs
```

Con Node.js 24, también en Windows/macOS:

```bash
node scripts/demo-seed.cjs
```

El script crea dos comercios, tres usuarios, cuatro cuentas, cinco productos, cuatro compras y un pago; modifica el reloj global de demostración. No debe ejecutarse sobre datos de producción.

Consulta los accesos en Ubuntu:

```bash
grep -E '^BOOTSTRAP_(EMAIL|PASSWORD)=' .env
cat .local/demo-credentials.json
```

En PowerShell:

```powershell
Get-Content .env | Select-String '^BOOTSTRAP_(EMAIL|PASSWORD)='
Get-Content .local/demo-credentials.json
```

El bootstrap corresponde al administrador; el JSON contiene Bodega, Salón y Cliente. El JSON se guarda al completar la carga. Si existe `.local/demo.json`, el script no vuelve a cargar datos. Si ocurre un error a mitad de la carga, revisa su salida antes de reintentar: pueden haberse creado algunos usuarios.

Copiar `.env` no copia usuarios ni la base. Cambiar contraseñas MySQL en `.env` no modifica las de un volumen ya inicializado. Cambiar `BOOTSTRAP_PASSWORD` tampoco restablece un administrador existente. Si se pierde el JSON, las contraseñas originales no se recuperan desde los hashes de MySQL.

## Windows sin Node: generar el entorno con Docker

Desde PowerShell en la raíz puedes generar `.env` así:

```powershell
docker run --rm --mount "type=bind,source=$($PWD.Path),target=/app" -w /app node:24.13.1 node scripts/setup-env.cjs
docker compose up -d --build
docker compose ps
```

Para cargar la demo, la ruta más sencilla en Windows es instalar Node.js 24 y ejecutar `node scripts/demo-seed.cjs`. El comando Ubuntu con `--network host` está destinado a Linux.

## Detener, iniciar y aplicar cambios

Desde la raíz en Ubuntu:

```bash
# Detener conservando contenedores y volumen
sudo docker compose stop

# Iniciar los contenedores detenidos
sudo docker compose start

# Aplicar cambios de .env
sudo docker compose up -d

# Reconstruir después de modificar código
sudo docker compose up -d --build

# Ver logs
sudo docker compose logs --tail=100 backend
sudo docker compose logs --tail=100 frontend
sudo docker compose logs --tail=100 mysql
```

En Windows/macOS omite `sudo`. `restart` no aplica nuevas variables ni reconstruye imágenes. `down` conserva el volumen; `down -v` elimina los datos del proyecto.

## Errores frecuentes

| Síntoma | Qué revisar |
| --- | --- |
| Faltan `JWT_SECRET`, `DB_PASSWORD` o `DB_ROOT_PASSWORD` | Crear `.env` en la raíz y comprobar que los campos tengan valores. |
| `node: command not found` | Usar los ejemplos de scripts con Docker. |
| Permiso denegado al acceder a Docker en Ubuntu | Usar `sudo docker` como en los ejemplos. |
| Puerto ocupado | Elegir otro `HTTP_PORT` y actualizar `CORS_ORIGIN`, la URL y el firewall. |
| HTTP local responde, pero remoto no | Revisar IP, publicación `0.0.0.0`, firewall del sistema y del proveedor. |
| Servicio `unhealthy` | Consultar sus logs, RAM y espacio disponible. |
| Credenciales demo inexistentes | Verificar si la carga terminó correctamente en esa carpeta. |

## Estado y producción

Se instala Docker Engine con Compose, se copia el repositorio sin referencias privadas y se ejecuta el mismo procedimiento. Se establece APP_PROFILE=default, se usan secretos propios, se restringe .env con permisos 600 y se configura HTTP_BIND según el proxy TLS elegido. La publicación de producción requiere dominio y certificado TLS reales no suministrados. El proxy debe preservar X-Forwarded-Proto para cookies Secure.

Se realizó un despliegue de demostración en una VM Ubuntu de Google Cloud. Se verificaron tres servicios saludables, HTTP 200 dentro de la VM y la generación de usuarios demo. No equivale a una validación de producción ni de capacidad bajo carga. La configuración por IP y HTTP no prepara HTTPS automáticamente.

## Operación

Se verifica salud con docker compose ps y docker compose logs. Antes de actualizar se realiza copia de seguridad. En Windows, scripts/backup.ps1 guarda un volcado sin poner la contraseña en la línea de comandos; en Ubuntu se ejecuta `sh scripts/backup.sh`. La restauración debe ensayarse en una base separada antes de producción. Las migraciones no se editan una vez aplicadas: los cambios nuevos se agregan como versiones Flyway.

Los secretos y las credenciales ficticias están excluidos de Git. Se requiere rotación de secretos, política de copias, TLS, supervisión y revisión de normativa antes de cualquier uso comercial.

Para comandos detallados de MySQL, respaldos, restauración de prueba y diagnóstico consulta [comandos-vm.md](comandos-vm.md). En la VM, si necesitas `sudo` para Docker, ejecuta el respaldo con `sudo sh scripts/backup.sh`.

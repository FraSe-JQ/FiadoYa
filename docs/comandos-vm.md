# FiadoYa: comandos para la VM

Guía para Ubuntu/Linux con Docker Compose. Ejecuta los comandos en la terminal SSH de la VM, salvo donde se indique PowerShell. Los ejemplos usan `sudo docker` porque esa fue la configuración utilizada en esta VM.

## 1. Ubicarse en el proyecto y revisar herramientas

```bash
cd ~/apps/FiadoYa
pwd
ls -la
sudo docker --version
sudo docker compose version
git status
git log -5 --oneline
```

Servicios definidos: `frontend` (Angular servido por Nginx), `backend` (Java/Spring Boot) y `mysql` (MySQL 8.4). La base se llama `fiadoya` y su usuario de aplicación es `fiadoya`.

## 2. Ver contenedores y recursos

```bash
# Servicios del proyecto, incluidos los detenidos
sudo docker compose ps -a

# Todos los contenedores corriendo en la VM, también los de otros proyectos
sudo docker ps

# Todos los contenedores, incluso detenidos
sudo docker ps -a

# CPU y memoria en vivo; salir con Ctrl+C
sudo docker stats

# Recursos del proyecto en una sola lectura
sudo docker stats --no-stream $(sudo docker compose ps -q)

# Espacio utilizado por Docker
sudo docker system df

# Memoria y disco de la VM
free -h
df -h
uptime
```

En `compose ps`, los servicios deben mostrar `healthy`. Frontend debe publicar `0.0.0.0:4200->80/tcp` si se necesita acceso externo directo. Backend y MySQL no publican puertos de la VM.

## 3. Iniciar, detener y actualizar

```bash
# Construir imágenes e iniciar todo en segundo plano
sudo docker compose up --build -d

# Iniciar sin forzar compilación
sudo docker compose up -d

# Detener conservando contenedores y datos
sudo docker compose stop

# Volver a iniciar los contenedores detenidos
sudo docker compose start

# Reiniciar todos los servicios
sudo docker compose restart

# Reiniciar solamente el backend
sudo docker compose restart backend

# Reconstruir y actualizar frontend y backend
sudo docker compose up --build -d frontend backend

# Recrear frontend después de cambiar HTTP_BIND o HTTP_PORT
sudo docker compose up -d --force-recreate frontend

# Aplicar cambios de variables del backend en .env
sudo docker compose up -d --force-recreate backend

# Detener y eliminar contenedores y redes del proyecto; conserva el volumen MySQL
sudo docker compose down
```

`restart` no aplica cambios de variables ni reconstruye imágenes. Usa `up -d` o `up --build -d`, según el cambio. No agregues `-v` a `down`: eliminaría el volumen y la base de datos.

Antes de actualizar código, realiza un respaldo. Para traer cambios del repositorio, con la rama correcta y sin cambios locales pendientes:

```bash
git status
git pull --ff-only
sudo docker compose up --build -d
sudo docker compose ps
```

## 4. Revisar logs

```bash
# Últimas 100 líneas de todos los servicios
sudo docker compose logs --tail=100

# Logs de un servicio
sudo docker compose logs --tail=100 backend
sudo docker compose logs --tail=100 frontend
sudo docker compose logs --tail=100 mysql

# Seguir logs en vivo; Ctrl+C termina la visualización, no los contenedores
sudo docker compose logs -f --tail=100 backend

# Logs de los últimos diez minutos con fecha y hora
sudo docker compose logs --since=10m --timestamps backend

# Buscar mensajes de errores
sudo docker compose logs --tail=500 backend | grep -Ei 'error|exception|failed'
```

## 5. Conectarse a MySQL dentro del contenedor

### Con contraseña ingresada manualmente

```bash
sudo docker compose exec mysql mysql -u fiadoya -p fiadoya
```

Cuando aparezca `Enter password:`, ingresa el valor de `DB_PASSWORD` del `.env`. No se verán caracteres mientras escribes.

Como administrador de MySQL:

```bash
sudo docker compose exec mysql mysql -u root -p fiadoya
```

En ese caso se usa `DB_ROOT_PASSWORD`.

### Usando la contraseña ya configurada en el contenedor

No necesitas copiar ni escribir la contraseña:

```bash
sudo docker compose exec mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'
```

Como root:

```bash
sudo docker compose exec mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root fiadoya'
```

Las comillas simples hacen que las variables se resuelvan dentro del contenedor. No se instala MySQL en la VM ni se publica el puerto 3306.

### Consultas dentro de la consola MySQL

Ejecuta estas instrucciones cuando aparezca `mysql>`. Cada consulta termina con punto y coma:

```sql
SHOW DATABASES;
USE fiadoya;
SELECT DATABASE(), CURRENT_USER(), VERSION();
SHOW TABLES;
DESCRIBE users;
DESCRIBE stores;
DESCRIBE credit_accounts;
DESCRIBE purchases;
DESCRIBE payments;
SELECT COUNT(*) AS usuarios FROM users;
SELECT COUNT(*) AS comercios FROM stores;
SELECT COUNT(*) AS clientes FROM customers;
SELECT COUNT(*) AS compras FROM purchases;
SELECT COUNT(*) AS pagos FROM payments;
SELECT * FROM flyway_schema_history ORDER BY installed_rank;
SHOW FULL PROCESSLIST;
EXIT;
```

Las contraseñas de usuarios se guardan como hashes: no se pueden recuperar en texto plano mediante SQL.

### Consultar sin abrir una sesión interactiva

```bash
sudo docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE" -e "SHOW TABLES; SELECT COUNT(*) AS usuarios FROM users;"'
```

## 6. Entrar a los contenedores

```bash
sudo docker compose exec backend sh
sudo docker compose exec frontend sh
sudo docker compose exec mysql sh
```

Para salir: `exit`. Los contenedores no necesariamente tienen `bash`, `curl` o editores; por eso se usa `sh`.

Comprobar Nginx sin modificarlo:

```bash
sudo docker compose exec frontend nginx -t
sudo docker compose exec frontend cat /etc/nginx/conf.d/default.conf
```

## 7. Comprobar salud y acceso HTTP

```bash
# Respuesta del frontend desde la VM
curl -I --max-time 10 http://127.0.0.1:4200

# Backend: comprobación directa dentro de su contenedor
sudo docker compose exec backend wget -qO- http://127.0.0.1:8080/actuator/health

# Verificar la API a través de Nginx; no requiere iniciar sesión
curl --max-time 10 http://127.0.0.1:4200/api/auth/csrf

# Revisar Swagger
curl -I --max-time 10 http://127.0.0.1:4200/swagger-ui/index.html

# Puerto publicado por Docker
sudo docker compose port frontend 80

# Puertos en escucha de la VM
sudo ss -lntp
```

La salud del backend se consulta en el puerto interno 8080. El Nginx actual no publica `/actuator/health` como ruta del backend.

Desde PowerShell en tu computadora, reemplaza `IP_DE_TU_VM` por la IP pública actual:

```powershell
Test-NetConnection IP_DE_TU_VM -Port 4200
curl.exe -I --max-time 10 http://IP_DE_TU_VM:4200
```

Si la VM responde localmente y Docker publica `0.0.0.0:4200`, pero la prueba externa falla, revisa la IP pública y las reglas de entrada TCP 4200 del proveedor. Cambiar CORS no abre puertos.

## 8. Revisar .env y configurar acceso externo

```bash
# Revisar solamente valores que no son secretos
grep -E '^(APP_PROFILE|HTTP_BIND|HTTP_PORT|CORS_ORIGIN)=' .env

# Editar la configuración
nano .env

# Limitar lectura y escritura al propietario
chmod 600 .env

# Validar Compose sin imprimir secretos
sudo docker compose config --quiet
```

Para una demostración con acceso directo por IP:

```dotenv
APP_PROFILE=demo
HTTP_BIND=0.0.0.0
HTTP_PORT=4200
CORS_ORIGIN=http://IP_DE_TU_VM:4200
```

Estas son solo las variables de acceso: conserva las demás líneas del `.env`. Después de editar:

```bash
sudo docker compose up -d
```

Cambiar `DB_PASSWORD` o `DB_ROOT_PASSWORD` en `.env` no cambia automáticamente las contraseñas de una base ya inicializada. Cambiar `BOOTSTRAP_PASSWORD` tampoco restablece un administrador existente.

## 9. Usuarios de demostración

Ver credenciales generadas en esta VM:

```bash
sudo cat .local/demo-credentials.json
```

Para cargar por primera vez la demostración, sin instalar Node en la VM:

```bash
sudo docker run --rm --network host \
  -v "$PWD:/app" \
  -w /app \
  node:24.13.1 \
  node scripts/demo-seed.cjs
```

Ejecutar desde la raíz del repositorio, con la aplicación funcionando y `APP_PROFILE=demo`. El script agrega datos y cambia el reloj de demostración. No usar sobre datos de producción. Las credenciales se guardan al finalizar correctamente.

Si existe `.local/demo.json`, el script no vuelve a cargar la demostración. No borres ese archivo para intentar recuperar contraseñas: los usuarios seguirían existiendo y la nueva carga puede fallar.

## 10. Respaldar la base de datos

El repositorio incluye un script de respaldo:

```bash
sudo sh scripts/backup.sh
sudo ls -lh .local/backups
```

También puedes indicar otro directorio:

```bash
sudo sh scripts/backup.sh /var/backups/fiadoya
```

El archivo SQL contiene datos del sistema. Guarda una copia fuera de la VM. Desde PowerShell, reemplaza IP y nombre por los reales:

```powershell
scp frase025@IP_DE_TU_VM:~/apps/FiadoYa/.local/backups/ARCHIVO.sql .
```

Si el archivo generado con `sudo` no es legible por tu usuario SSH, autoriza lectura solo a ese usuario antes de copiar:

```bash
sudo chown "$USER:$(id -gn)" .local/backups/ARCHIVO.sql
chmod 600 .local/backups/ARCHIVO.sql
```

### Ensayar una restauración en otra base

No ejecutes el volcado directamente sobre `fiadoya` para una simple prueba. Crea una base separada y restaura allí:

```bash
sudo docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root -e "CREATE DATABASE fiadoya_restore_test;"'

sudo docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root fiadoya_restore_test' < .local/backups/ARCHIVO.sql

sudo docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root fiadoya_restore_test -e "SHOW TABLES; SELECT COUNT(*) AS usuarios FROM users;"'
```

Sustituye `ARCHIVO.sql`. La cuenta `fiadoya` de la aplicación no necesariamente tiene permisos sobre la base de prueba; aquí se usa root. Una restauración real requiere planificar la interrupción del servicio y respaldar el estado actual.

## 11. Docker y firewall del sistema

```bash
# Estado del servicio Docker
sudo systemctl status docker --no-pager

# Logs del motor Docker
sudo journalctl -u docker -n 100 --no-pager

# Verificar si UFW está instalado
command -v ufw

# Solo si existe UFW
sudo ufw status verbose
```

Si UFW está activo y deseas permitir el puerto de la aplicación:

```bash
sudo ufw allow 4200/tcp
```

Esto no reemplaza las reglas del proveedor cloud. No actives UFW sin preparar antes el acceso SSH. `ufw: command not found` solo indica que no está instalado.

## 12. Diagnóstico rápido para compartir

```bash
cd ~/apps/FiadoYa
sudo docker compose ps -a
curl -I --max-time 10 http://127.0.0.1:4200
sudo docker compose logs --tail=80 backend
sudo docker compose logs --tail=40 frontend
sudo docker compose logs --tail=40 mysql
free -h
df -h
```

Antes de compartir la salida, revisa si contiene información privada. No publiques `.env`, archivos de credenciales, volcados SQL ni la salida completa de `docker compose config` o `docker inspect`, porque pueden contener secretos.

## 13. Comandos que requieren especial cuidado

| Acción | Efecto |
| --- | --- |
| `docker compose down` | Detiene y elimina contenedores y redes; conserva el volumen de datos. |
| `docker compose down -v` | Elimina también los volúmenes del proyecto y puede borrar toda la base. |
| `docker volume rm ...` | Elimina un volumen y sus datos. |
| `docker system prune --volumes` | Puede eliminar recursos y volúmenes sin uso de otros proyectos de la VM. |
| `DROP DATABASE`, `DROP TABLE`, `TRUNCATE`, `DELETE` | Pueden eliminar información de la base. |
| Restaurar SQL sobre la base activa | Puede reemplazar tablas y datos existentes. |

No uses comandos de limpieza global para resolver un problema de FiadoYa: esta VM también aloja n8n.

# Infraestructura

La definición ejecutable está en [docker-compose.yml](../docker-compose.yml), los Dockerfiles en cada aplicación y el proxy en [frontend/nginx.conf](../frontend/nginx.conf).

MySQL utiliza una red interna y un volumen persistente. Solo Nginx publica un puerto local. Las variables se describen en [.env.example](../.env.example); los secretos reales se generan localmente y no se versionan.

El procedimiento para otra computadora o una VM Ubuntu está en [docs/despliegue.md](../docs/despliegue.md), con requisitos, carpeta de ejecución, generación de `.env`, inicio de servicios, carga demo y firewall. La [guía de comandos](../docs/comandos-vm.md) cubre operación y acceso a MySQL. Se realizó un despliegue de demostración en una VM Ubuntu de Google Cloud y se verificaron los tres servicios saludables; no constituye una validación de producción.

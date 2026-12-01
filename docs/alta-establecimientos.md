# Alta y revisión de establecimientos

En el menú izquierdo, **Registrar negocio** abre el formulario para cualquier persona con sesión iniciada. Completa el nombre y el giro comercial. La dirección y el teléfono son opcionales. Al guardar se crea el comercio, se asigna la membresía administrativa y se abre el resumen. La primera revisión queda pendiente y el comercio puede operar desde ese momento.

El selector superior lista los negocios en los que tienes acceso como cliente o administrador. Al elegir un negocio que administras se abre el resumen y aparecen las opciones de gestión. Al elegir uno donde eres cliente se abre **Cuentas y pagos**. **Registrar negocio** sigue disponible como acción general. Desde ese formulario, **Ver mis solicitudes** abre los estados y motivos de revisión, incluidos los de negocios suspendidos.

El administrador de plataforma abre **Establecimientos → Revisar** para decidir sobre una solicitud pendiente. Para observarla o rechazarla debe indicar un motivo. La persona solicitante puede consultar ese motivo y el historial en **Establecimientos**. Una observación habilita **Corregir y reenviar**. El reenvío conserva el identificador, las operaciones y el historial del comercio.

| Estado | Operación y acceso administrativo | Transición |
| --- | --- | --- |
| Pendiente tras el alta | Activos | Plataforma puede aprobar, observar o rechazar |
| Observado | Suspendidos | La persona solicitante puede corregir y reenviar |
| Pendiente tras el reenvío | Suspendidos hasta la aprobación | Plataforma puede aprobar, observar o rechazar |
| Aprobado | Activos al aprobar | Estado final de la revisión |
| Rechazado | Suspendidos | Solicitud cerrada |

Las membresías se conservan para recuperar el acceso al aprobar una corrección. Se aplican por establecimiento y la API comprueba el estado vigente en cada petición con la sesión abierta. La suspensión bloquea las operaciones y los cierres programados del comercio. La gestión de otros establecimientos y el acceso de plataforma a la revisión e historial siguen disponibles. Las altas manuales de plataforma y los establecimientos existentes se consideran aprobados y conservan su estado operativo anterior.

## API

| Método y ruta | Permiso y resultado |
| --- | --- |
| `POST /api/store-registrations` | Sesión autenticada. Acepta `name`, `businessType`, `address` y `phone`. Crea el alta con HTTP 201. El servidor fija el estado y la activación. |
| `GET /api/store-registrations` | Solicitante para sus propias altas y plataforma para todas. Incluye solicitudes suspendidas, motivos y revisión vigente. |
| `PUT /api/store-registrations/{id}` | Solicitante de un alta observada. Acepta los mismos datos y crea una nueva revisión pendiente del mismo comercio. |
| `POST /api/store-registrations/{id}/review` | Solo plataforma. Acepta `status` con `APPROVED`, `OBSERVED` o `REJECTED`, `revision` con el `reviewRevision` vigente y `reason` obligatorio al observar o rechazar. |
| `GET /api/store-registrations/{id}/history` | Solicitante o plataforma. Devuelve cronológicamente las acciones, sus actores, fechas, motivos y versiones de los datos. |

`GET /api/stores` alimenta el selector operativo. `GET /api/auth/me` refleja los permisos administrativos vigentes en `managedStoreIds`. Los recursos operativos devuelven HTTP 403 si el permiso se suspendió. Los cambios de estado incompatibles, las revisiones sobre datos obsoletos y las altas duplicadas devuelven HTTP 409.

La deduplicación usa el nombre y la dirección normalizados dentro de la cuenta solicitante, con una restricción única en MySQL para las peticiones concurrentes. La ubicación permite distinguir sucursales con el mismo nombre. Las correcciones y ediciones actualizan esa identidad. El sistema carece de un identificador fiscal verificado para determinar duplicados entre titulares diferentes.

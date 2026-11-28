# Estado de las evidencias del capítulo 6

## Evidencias incorporadas y disponibles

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

## Evidencias fuera del alcance ejecutado

No se presentan como realizadas ni bloquean la descripción del sistema local:

- [EVIDENCIA PENDIENTE: si el grupo decide afirmar un despliegue en VM Ubuntu, deberá aprovisionarla, ejecutar Compose, verificar los tres servicios y capturar el dominio/TLS y los puertos sin mostrar secretos. Hasta entonces se mantiene como propuesta.]
- [EVIDENCIA PENDIENTE: si se desea afirmar capacidad o consumo de hardware, ejecutar una prueba de carga con escenario, número de usuarios, duración y mediciones registrados. La recomendación 2 vCPU / 4 GB / 10 GB es solo una estimación.]
- [EVIDENCIA PENDIENTE: si se desea afirmar recuperación desde copia de seguridad, restaurar un volcado en una base aislada y consultar compras, obligaciones y pagos después de restaurar. Se ejecutó el volcado, pero no la restauración.]

## Evidencia opcional para exposición

La prueba del cambio de tasas usa una base efímera de Testcontainers y sus aserciones están documentadas; no se modifica la base de demostración solo para obtener otra captura. Si el equipo requiere una captura SQL adicional de ese cambio, debe realizarlo en un entorno aislado: guardar compra y terms_json, agregar una versión de credit_terms, consultar ambas condiciones y liquidar con la compra histórica. No deben mostrarse contraseñas, JWT ni secretos de entorno.

## Documentación privada y datos humanos

El informe parcial disponible es PDF, no su archivo Word editable. Su tipografía, márgenes y jerarquía se reprodujeron por inspección del PDF, sin afirmar identidad exacta de estilos internos de Word. El responsable debe completar el puente humano y los porcentajes de apoyo IA en el registro correspondiente; estos datos no constituyen capturas técnicas del aplicativo.

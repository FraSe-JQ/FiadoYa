# Pruebas

- Unitarias: [backend/src/test/java/pe/fiadoya/finance/domain](../backend/src/test/java/pe/fiadoya/finance/domain).
- Integración MySQL/Testcontainers: [WorkflowIntegrationTest.java](../backend/src/test/java/pe/fiadoya/WorkflowIntegrationTest.java).
- Navegador: [frontend/e2e/workflow.spec.ts](../frontend/e2e/workflow.spec.ts).
- Alta, observación, corrección y aprobación con la misma sesión: [store-onboarding.spec.ts](../frontend/e2e/store-onboarding.spec.ts). Con la aplicación y el usuario de plataforma configurados en `.env`, ejecutar `npm --prefix frontend run test:e2e -- store-onboarding.spec.ts --reporter=list`.
- Creación y edición de tasas compensatorias y moratorias: [customer-rates.spec.ts](../frontend/e2e/customer-rates.spec.ts). Con el mismo entorno de pruebas, ejecutar `npm --prefix frontend run test:e2e -- customer-rates.spec.ts --reporter=list`.
- Vinculación de cuentas de clientes por correo: [customer-link.spec.ts](../frontend/e2e/customer-link.spec.ts). Ejecutar `npm --prefix frontend run test:e2e -- customer-link.spec.ts --reporter=list` en una instancia de prueba.
- Ejecución con Java 21: `docker compose -f docker-compose.test.yml run --rm tests`.
- Resultados y límites verificados: [docs/resultados-pruebas.md](../docs/resultados-pruebas.md).

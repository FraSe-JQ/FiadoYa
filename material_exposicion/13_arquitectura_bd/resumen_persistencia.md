# Evidencia financiera de persistencia

Escenario E2E documentado, con personas/productos ficticios:
- Compra 06/10/2026, principal contado S/164,00; capitalizado S/166,07; gracia S/2,07.
- Obligaciones francesas: S/57,59; S/57,59; S/57,58.
- Pago 06/12/2026: S/58,12 = capital S/54,27 + interés S/3,32 + mora S/0,53.
- Capital restante: S/111,80.
- El SQL de respaldo muestra purchases, payment_obligations, payments, payment_allocations y billing_cycles. Las comprobaciones de balance y aislamiento por tienda devuelven cero filas/errores.

Ver scripts/sql-evidence.sql, persistencia_sql.txt y resultados_pruebas.md. Son resultados del ambiente de prueba existente, no consultas nuevas sobre una base productiva.

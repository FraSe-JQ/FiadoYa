# Guía de sustentación de los algoritmos

Las rutas se expresan desde la raíz D:/DB/FiadoYa. El código financiero no requiere controladores ni MySQL para ejecutar sus pruebas unitarias. El Word desarrolla los mismos métodos en 6.3.5; las fechas de los ejemplos pertenecen a la demostración académica.

## Matriz de localización

Apartado | Algoritmo | Archivo fuente | Clase y método | Archivo de prueba
---|---|---|---|---
4.1 | Conversión de tasas | [backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java](../../backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java) | InterestRateConverter.effectiveRate | [backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/InterestRateConverterTest.java)
4.2 | Días comerciales | [backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java) | CommercialDayCalculator.between; normalizedDay | [backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/CommercialDayCalculatorTest.java)
4.2 | Ciclo de corte y pago | [backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java) | BillingCycleCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/BillingCycleCalculatorTest.java)
4.3 | Gracia y capitalización | [backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java) | GracePeriodCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/GracePeriodCalculatorTest.java)
4.4 | Cuota francesa | [backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java) | FrenchAmortizationCalculator.installment | [backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java)
4.4 / 4.7 | Cronograma y ajuste | [backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java) | FrenchAmortizationCalculator.schedule | [backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculatorTest.java)
4.5 | Compensatorio de pago único | [backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java) | CompensatoryInterestCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculatorTest.java)
4.6 | Mora | [backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java) | LateInterestCalculator.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/LateInterestCalculatorTest.java)
4.8 | Prelación | [backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java](../../backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java) | PaymentAllocationCalculator.allocate | [backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/PaymentAllocationCalculatorTest.java)
4.8 | Coordinación | [backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java](../../backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java) | FinancialCalculationService.calculate | [backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java](../../backend/src/test/java/pe/fiadoya/finance/domain/FinancialCalculationServiceTest.java)

## Conversión de tasas

- Clase: `InterestRateConverter`; método: `effectiveRate`.
- Ejemplo: TNA 24 %, D=360, c=30, d=30 → 0,02 TEM.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/InterestRateConverter.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=InterestRateConverterTest test`.

## Días comerciales

- Clase: `CommercialDayCalculator`; método: `between; normalizedDay`.
- Ejemplo: 25/11/2026 a 06/12/2026 → 11; 28/02 a 31/03 → 30.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/CommercialDayCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=CommercialDayCalculatorTest test`.

## Ciclo de corte y pago

- Clase: `BillingCycleCalculator`; método: `calculate`.
- Ejemplo: Compra 06/10/2026, corte 15 y pago 25 → pago de ciclo 25/10/2026.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/BillingCycleCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=BillingCycleCalculatorTest test`.

## Gracia y capitalización

- Clase: `GracePeriodCalculator`; método: `calculate`.
- Ejemplo: P=164,00 y 19 días → interés 2,07; Pg=166,07.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/GracePeriodCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=GracePeriodCalculatorTest test`.

## Cuota francesa

- Clase: `FrenchAmortizationCalculator`; método: `installment`.
- Ejemplo: Pg=166,07, TEM=0,02 y n=3 → C=57,59.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`.

## Cronograma y ajuste

- Clase: `FrenchAmortizationCalculator`; método: `schedule`.
- Ejemplo: Cuotas 57,59; 57,59; 57,58. Saldo final 0,00.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FrenchAmortizationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FrenchAmortizationCalculatorTest test`.

## Compensatorio de pago único

- Clase: `CompensatoryInterestCalculator`; método: `calculate`.
- Ejemplo: 164,00 durante 19 días a TNA 24 % mensual → 2,07.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/CompensatoryInterestCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=CompensatoryInterestCalculatorTest test`.

## Mora

- Clase: `LateInterestCalculator`; método: `calculate`.
- Ejemplo: 57,59, TEAm 35 % y 11 días → 0,53.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/LateInterestCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=LateInterestCalculatorTest test`.

## Prelación

- Clase: `PaymentAllocationCalculator`; método: `allocate`.
- Ejemplo: 58,12 → 0,53 mora + 3,32 compensatorio + 54,27 capital.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/PaymentAllocationCalculator.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=PaymentAllocationCalculatorTest test`.

## Coordinación

- Clase: `FinancialCalculationService`; método: `calculate`.
- Ejemplo: Compra 164,00 → total 172,76 y periodo cero 25/10/2026.
- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/FinancialCalculationService.java`.
- Prueba aislada: `mvn -f backend/pom.xml -Dtest=FinancialCalculationServiceTest test`.

## Límite de crédito y persistencia

El límite se valida en `backend/src/main/java/pe/fiadoya/sales/application/SalesService.java`, método `prepare`: usado + capitalized <= creditLimit. El registro se coordina en `purchase`. El bloqueo y refresco se encuentran en `shared/infrastructure/Data.java`, método `lock`. La prueba `WorkflowIntegrationTest.concurrentPurchasesCannotExceedCreditLimit` usa dos compras simultáneas y un límite de 200,00; solo una puede consumir 166,07.

## Orden sugerido para abrir el código

1. `FinanceEngine.java`: tipos, precisión 34 y money con HALF_UP a dos decimales.
2. `InterestRateConverter.java`: porcentaje / 100, tasa periódica y potencia decimal.
3. `CommercialDayCalculator.java` y `BillingCycleCalculator.java`: convención comercial y calendario.
4. `GracePeriodCalculator.java`: capital antes del francés.
5. `FrenchAmortizationCalculator.java`: installment y schedule; ajuste final.
6. `LateInterestCalculator.java` y `PaymentAllocationCalculator.java`: mora y pago exacto.
7. `SalesService.java` / `PaymentService.java`: autorización, condiciones históricas y transacción.
8. `Data.java`, `Model.java` y las migraciones: registros, bloqueos y relaciones.

## Preguntas técnicas y respuestas fundamentadas

**¿Por qué el periodo cero es 25/10 y no 06/10?** El capital Pg existe después de capitalizar la gracia; la primera cuota vencida ocurre un periodo mensual después.

**¿Se divide cualquier tasa anual entre doce?** No. La nominal se divide por sus capitalizaciones del periodo y la efectiva se convierte mediante potencia. Ambas se normalizan en InterestRateConverter.

**¿Por qué BigDecimal y big-math?** BigDecimal conserva importes/tasas decimales y big-math permite exponentes fraccionarios con MathContext 34. No se utiliza double como representación principal del contrato.

**¿Cómo se trata febrero?** Cada último día de mes se normaliza al día comercial 30; el calendario de vencimientos sigue usando YearMonth y el día pactado.

**¿Por qué la última cuota cambia?** Los intereses y cuotas se redondean por periodo. La última amortización cancela todo el saldo restante y la cuota se calcula como capital más interés de ese periodo.

**¿Qué tasa se utiliza si el cliente la cambia?** La compra conserva Terms en terms_json; PaymentService consulta SalesService.snapshot y no la versión vigente de credit_terms.

**¿Dónde se almacena la mora?** La cotización se calcula al consultar. La mora cancelada queda en payments.penalty y payment_allocations.penalty; no se inserta una fila de deuda cada día.

**¿Por qué un pago de 58,12 libera solo 54,27?** Los otros 3,85 son mora y compensatorio. La línea se libera al amortizar capital.

**¿La FK garantiza por sí sola el aislamiento?** No. Access y los servicios verifican tienda y titularidad. Varias FK son nullable y no hay claves compuestas para todas las combinaciones de tienda.

**¿Cómo se autoriza un administrador que también es cliente de otra tienda?** managesStore exige membresía en el comercio consultado. Sin ella, account y la lista de clientes permiten solo la cuenta vinculada a su usuario.

**¿El JWT es totalmente sin estado?** No. HTTP no usa HttpSession, pero auth_sessions conserva revocación y expiración. El logout revoca sesiones del usuario.

**¿Se desplegó en Ubuntu?** No. Se ejecutó Docker Desktop local y un túnel temporal de Cloudflare. Ubuntu es una propuesta documentada.

**¿El rendimiento es utilidad?** No. EffectiveYieldCalculator iguala el principal con las cuotas fechadas bajo 30/360 y excluye costos del negocio y mora.

## Ejecución

Las pruebas de calculadores se ejecutan individualmente con Maven y JDK 21, sin Spring ni MySQL. Si se usa el contenedor de herramientas, desde la raíz puede ejecutarse:

```sh
docker compose -f docker-compose.test.yml run --rm tests mvn -B -Dtest=FrenchAmortizationCalculatorTest test
```

La integración completa sí requiere Docker/Testcontainers. Los resultados ya ejecutados están en docs/evidencias/java21-tests.log y resumen-verificacion.json. Este documento no asigna actividades a integrantes ni sustituye su revisión y comprensión del código.

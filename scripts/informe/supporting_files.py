from pathlib import Path
import json
from report_builder import ROOT

OUT=ROOT/'docs/informe'
def write(name,text):(OUT/name).write_text(text.strip()+'\n',encoding='utf-8')

write('Observaciones_para_actualizar_Hito_1.md','''
# Observaciones para actualizar el primer hito

Este registro diferencia correcciones del informe anterior, decisiones de implementación y limitaciones que no deben presentarse como funciones desarrolladas. No modifica código funcional ni asigna actividades o porcentajes a integrantes.

## Correcciones matemáticas y del pseudocódigo

| Tema | Diferencia encontrada | Actualización necesaria | Fuente implementada |
|---|---|---|---|
| Periodo cero | El caso parcial muestra la compra del 06/10/2026 junto con capital ya capitalizado | Ubicar el periodo cero el 25/10/2026, fin de los 19 días de gracia; primera cuota 25/11/2026 | GracePeriodCalculator y FinancialCalculationService |
| Fecha real de mora | Una entrada dice 06/11/2026, pero el vencimiento es 25/11 y el resultado exige 11 días | Usar 06/12/2026 y base comercial explícita | LateInterestCalculatorTest |
| Precio base | El informe usa precio lista crédito y además calcula intereses explícitos | Definir contado como principal en la política actual y conservar lista crédito por separado. Mantener 164 como capital explícito del caso | FinancingPolicy.unitPrincipal; purchase_items |
| Conversión de tasas | La tasa moratoria se ingresa solo como TEA en una parte del pseudocódigo | Incorporar porcentaje, tipo, periodo y capitalización para ambas tasas | FinanceEngine.Rate; InterestRateConverter.effectiveRate |
| Variables sin origen | La retroalimentación identifica vencimiento, importe recibido, hora de corte y compensatorio de cuotas sin lectura/cálculo previo | Corte y pago se derivan antes de gracia; recibido se obtiene del flujo de pago; compensatorio se obtiene por fila francesa | BillingCycleCalculator, FrenchAmortizationCalculator, PaymentService |
| Días comerciales | El enunciado exige 360/30 pero el informe debe precisar febrero y fines de mes | Incorporar la normalización de TODOS los finales de mes a 30; no confundir con días naturales ni con toda variante ISDA | CommercialDayCalculator.normalizedDay / between |
| Cuota final | El redondeo por periodo genera un ajuste final | Usar el saldo completo como última amortización; última cuota 57,58 y saldo cero | FrenchAmortizationCalculator.schedule |
| Consumo de línea | Capital y deuda total pueden aparecer mezclados | Usado = capital pendiente, incluida gracia capitalizada; compensatorio futuro y mora se separan. Un pago libera solo capital | SalesService y PaymentService |
| Cierres posteriores | El texto 4.7 de docs/pseudocodigo-financiero.md resume únicamente compras del corte | Precisar que los cierres nuevos también incluyen compras anteriores cuyas cuotas vencen dentro del periodo; agregar la selección de obligaciones por rango de corte | CycleService.close |

## Actualización de arquitectura y datos

- La implementación ejecutada es un monolito modular con tres capas físicas. No se debe describir como microservicios ni como arquitectura hexagonal completa.
- Angular ejecuta la interfaz en el navegador; Nginx entrega archivos y actúa como proxy. Son responsabilidades diferentes. Aunque @angular/router está instalado, no existen Routes, provideRouter o router-outlet configurados: la navegación actual usa page y navigate.
- La persistencia se implementa mediante entidades anidadas en Model.java y el repositorio Data con EntityManager. No existen interfaces JpaRepository por tabla; Spring Data JPA forma parte del conjunto de dependencias.
- El esquema tiene 18 tablas de aplicación y flyway_schema_history. Debe reemplazarse el modelo del Capítulo 5 por el obtenido de las migraciones y information_schema.
- Roles se representan en users.role; la imagen está en products.image_url; cuotas y obligaciones son payment_obligations; la compra conserva condiciones en purchases.terms_json (LONGTEXT serializado), no en una tabla purchase_credit_terms separada.
- credit_terms agrega versiones, no reescribe la historia. La mora utiliza SalesService.snapshot de la compra y no la tasa vigente del cliente.
- La base utiliza DECIMAL(24,10); los importes de negocio se redondean a dos decimales. No debe confundirse precisión de almacenamiento con política monetaria.
- Las FK no son todas NOT NULL ni existen FK compuestas para todas las combinaciones de tienda. La autorización y la validación de pertenencia se completan en el backend. No se debe afirmar que MySQL impide por sí solo cualquier mezcla de tiendas.
- La autorización se determina por comercio. Un STORE_ADMIN que es cliente de otra tienda solo consulta su propia cuenta allí; el rol global no reemplaza la membresía.
- El despliegue observado es Docker Desktop local. Cloudflare Tunnel se habilitó como acceso temporal HTTPS. La VM Ubuntu no fue aprovisionada y no debe figurar como despliegue ejecutado.
- El estado HTTP se configura STATELESS, pero auth_sessions permite revocación persistida. No se debe afirmar que el JWT es el único estado de sesión.

## Aspectos editoriales del código existente

En algunos JavaDoc de finance/domain existen sustituciones de palabras, por ejemplo «dataías», «dataíaccess» o «access» dentro de frases. No afectan las instrucciones matemáticas ejecutables, pero requieren una revisión editorial posterior para la sustentación. El capítulo transcribe los métodos reales sin copiar esos comentarios y esta tarea no los modificó. Data.lock también contiene una errata en su comentario en inglés. Deben corregirse únicamente los comentarios, sin cambiar fórmulas para coincidir artificialmente con el informe.

## Observaciones del profesor que corresponden a otros capítulos

- Recalcular el índice y la paginación cuando el grupo inserte el capítulo. No se corrige un índice general dentro de un documento que comienza directamente en el capítulo 6.
- Incorporar definiciones de precio contado, lista crédito, modalidades, límite, crédito utilizado/disponible y estado de cuenta en el marco conceptual.
- Revisar el marco legal, incluida la Ley 31143, con fuentes oficiales y sin inventar límites de tasas. La gracia capitalizada y la prohibición académica de pagos parciales no constituyen una validación legal integral. El procedimiento de prepago no está implementado.
- Fortalecer la problemática MYPE con literatura verificable. No atribuir a este capítulo métricas de mercado, costos o actividades humanas que no se midieron.
- La ayuda por todos los campos y la descripción completa de validación/pruebas corresponden a 6.4 y 6.5, responsabilidad de otros integrantes; no se desarrollan aquí.
- Completar en el registro IA al integrante puente y los porcentajes determinados por el responsable. No se asignan cifras arbitrarias.

## Inserción del documento en el informe grupal

El DOCX comienza directamente con CAPÍTULO 6. Las figuras anchas y la matriz de rutas utilizan secciones A4 horizontales para mantener legibilidad; el resto usa A4 vertical. Después de insertar, deben revisarse la continuidad de numeración de páginas, las secciones horizontales, los estilos del documento receptor y las referencias del índice general. Las tablas y fragmentos son editables, y las ecuaciones se conservan como objetos matemáticos nativos de Word.
''')

write('Evidencias_pendientes.md','''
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
''')

algorithms=[
('4.1','Conversión de tasas','InterestRateConverter','effectiveRate','TNA 24 %, D=360, c=30, d=30 → 0,02 TEM.'),
('4.2','Días comerciales','CommercialDayCalculator','between; normalizedDay','25/11/2026 a 06/12/2026 → 11; 28/02 a 31/03 → 30.'),
('4.2','Ciclo de corte y pago','BillingCycleCalculator','calculate','Compra 06/10/2026, corte 15 y pago 25 → pago de ciclo 25/10/2026.'),
('4.3','Gracia y capitalización','GracePeriodCalculator','calculate','P=164,00 y 19 días → interés 2,07; Pg=166,07.'),
('4.4','Cuota francesa','FrenchAmortizationCalculator','installment','Pg=166,07, TEM=0,02 y n=3 → C=57,59.'),
('4.4 / 4.7','Cronograma y ajuste','FrenchAmortizationCalculator','schedule','Cuotas 57,59; 57,59; 57,58. Saldo final 0,00.'),
('4.5','Compensatorio de pago único','CompensatoryInterestCalculator','calculate','164,00 durante 19 días a TNA 24 % mensual → 2,07.'),
('4.6','Mora','LateInterestCalculator','calculate','57,59, TEAm 35 % y 11 días → 0,53.'),
('4.8','Prelación','PaymentAllocationCalculator','allocate','58,12 → 0,53 mora + 3,32 compensatorio + 54,27 capital.'),
('4.8','Coordinación','FinancialCalculationService','calculate','Compra 164,00 → total 172,76 y periodo cero 25/10/2026.')]
text='# Guía de sustentación de los algoritmos\n\nLas rutas se expresan desde la raíz D:/DB/FiadoYa. El código financiero no requiere controladores ni MySQL para ejecutar sus pruebas unitarias. El Word desarrolla los mismos métodos en 6.3.5; las fechas de los ejemplos pertenecen a la demostración académica.\n\n## Matriz de localización\n\nApartado | Algoritmo | Archivo fuente | Clase y método | Archivo de prueba\n---|---|---|---|---\n'
for section,title,cls,methods,example in algorithms:
    source='backend/src/main/java/pe/fiadoya/finance/domain/'+cls+'.java';test='backend/src/test/java/pe/fiadoya/finance/domain/'+cls+'Test.java'
    text+=f'{section} | {title} | [{source}](../../{source}) | {cls}.{methods} | [{test}](../../{test})\n'
for section,title,cls,methods,example in algorithms:
    text+=f'\n## {title}\n\n- Clase: `{cls}`; método: `{methods}`.\n- Ejemplo: {example}\n- Ubicación: `backend/src/main/java/pe/fiadoya/finance/domain/{cls}.java`.\n- Prueba aislada: `mvn -f backend/pom.xml -Dtest={cls}Test test`.\n'
text+='''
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
'''
write('Guia_sustentacion_algoritmos.md',text)

record=ROOT/'docs/registro-apoyo-ia.md'
original=record.read_text(encoding='utf-8')
heading='## Documentación técnica del segundo hito'
addition='''
## Documentación técnica del segundo hito

Se solicitó a OpenAI Codex la elaboración del Capítulo 6, apartados 6.1, 6.2 y 6.3, en Microsoft Word y Markdown, a partir del código y de las evidencias existentes. Se excluyeron 6.4 y 6.5 por corresponder a otros integrantes.

Actividades realizadas:

- Relectura de las seis referencias académicas privadas y revisión de fuentes de frontend, backend, migraciones e infraestructura; contraste con los resultados de 37 pruebas Java y cuatro recorridos E2E previamente ejecutados.
- Consulta de solo lectura a MySQL para identificar tablas y obtener el caso de compra 8, cuenta 9 y pago 5. No se alteraron datos para adaptar la evidencia.
- Redacción de Capitulo_6_FiadoYa.docx y su versión Markdown; creación de observaciones del primer hito, estado de evidencias y guía de sustentación.
- Elaboración de trece diagramas técnicos propios, en SVG y PNG, con modelos editables; incorporación de una captura auténtica de Swagger, tablas editables, ecuaciones nativas de Word y fragmentos extraídos de métodos existentes.
- Apertura y exportación del DOCX mediante Microsoft Word para comprobar compatibilidad, rasterización con el renderizador del skill de documentos y revisión visual de páginas. Se corrigieron estilos heredados, distribución de tablas y detalles de diagramas.
- Verificación documental de rutas, clases, métodos, versiones, imágenes, tablas y correspondencia de fórmulas; sin modificar el código funcional del aplicativo.

Los algoritmos y componentes descritos habían sido implementados con apoyo de Codex en la etapa de desarrollo registrada arriba. En esta tarea documental no se ejecutó de nuevo la suite funcional ni se atribuyeron resultados nuevos a pruebas no realizadas; se revisaron los reportes existentes y se efectuaron comprobaciones de lectura y de integridad documental.

El integrante puente y los porcentajes definitivos de participación humana o de IA quedan a cargo del responsable académico. No se inventaron porcentajes, horas, costos, reuniones ni actividades de integrantes.
'''
if heading in original:original=original[:original.index(heading)].rstrip()
record.write_text(original.rstrip()+'\n\n'+addition.strip()+'\n',encoding='utf-8')
print('Archivos de apoyo e informe de asistencia IA actualizados.')

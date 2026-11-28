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

import { ChangeDetectorRef } from "@angular/core";
import { Component, input, output, inject, effect } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { CommonModule } from "@angular/common";
import { ApiService } from "../core/api.service";
import { createOperationKey } from "../core/operation-key";
import { FieldComponent } from "../shared/field.component";

interface CartItem {
  product: any;
  quantity: number | null;
}

@Component({
  selector: "fy-pos",
  standalone: true,
  imports: [FormsModule, CommonModule, FieldComponent],
  template: ` <div class="section-heading">
      <div>
        <h2>Nueva venta a crédito</h2>
        <p>
          Selecciona al cliente, agrega productos y revisa el financiamiento.
        </p>
      </div>
    </div>
    @if (error) {
      <p class="alert error" role="alert">{{ error }}</p>
    }
    @if (success) {
      <p class="alert success" role="status">{{ success }}</p>
    }
    <div class="pos-layout">
      <section class="panel">
        <h3>Cliente y productos</h3>
        <fy-field
          label="Cliente"
          help="Cuenta que financiará la compra. Ejemplo: Juan Pérez. Solo clientes activos del comercio; su moneda debe coincidir con los productos."
          ><label class="sr-only" for="sale-customer">Cliente</label
          ><select
            id="sale-customer"
            [(ngModel)]="accountId"
            (ngModelChange)="invalidate()"
          >
            <option [ngValue]="null">Seleccionar cliente</option>
            @for (entry of customers(); track entry.account.id) {
              @if (entry.customer.active) {
                <option [ngValue]="entry.account.id">
                  {{ entry.customer.firstName }} {{ entry.customer.lastName }} ·
                  {{ entry.account.currency }}
                </option>
              }
            }
          </select></fy-field
        >
        @if (selected()) {
          <div class="credit-strip">
            <div>
              <span>Límite</span
              ><strong>{{ money(selected().terms.creditLimit) }}</strong>
            </div>
            <div>
              <span>Utilizado</span
              ><strong>{{ money(selected().account.used) }}</strong>
            </div>
            <div>
              <span>Disponible</span
              ><strong class="green">{{
                money(selected().terms.creditLimit - selected().account.used)
              }}</strong>
            </div>
          </div>
          <p class="fine">
            Tasa {{ selected().terms.compensatory.percent }}% ·
            {{
              selected().terms.compensatory.type === "NOMINAL"
                ? "nominal"
                : "efectiva"
            }}
            / {{ selected().terms.compensatory.periodDays }} días · Máximo
            {{ selected().terms.maxMonths }} cuotas
          </p>
        }
        <fy-field
          label="Buscar en catálogo"
          help="Filtra por nombre o código. Ejemplo: arroz. Búsqueda local sobre productos activos del comercio."
          ><label class="sr-only" for="sale-search">Buscar en catálogo</label
          ><input
            id="sale-search"
            [(ngModel)]="query"
            placeholder="Nombre o código del producto"
        /></fy-field>
        <div class="catalog-list">
          @for (product of filtered(); track product.id) {
            <button class="catalog-item" type="button" (click)="add(product)">
              <span class="product-initial">{{ product.name.slice(0, 1) }}</span
              ><span
                ><strong>{{ product.name }}</strong
                ><small>{{ product.code }} · {{ product.unit }}</small></span
              ><b>{{ money(product.cashPrice, product.currency) }}</b
              ><span class="add-symbol" aria-hidden="true">+</span>
            </button>
          } @empty {
            <p class="empty">No hay productos activos que coincidan.</p>
          }
        </div>
      </section>
      <section class="panel">
        <h3>Detalle de la compra</h3>
        @for (item of cart; track item.product.id) {
          <div class="cart-row">
            <div>
              <strong>{{ item.product.name }}</strong
              ><small
                >{{ money(item.product.cashPrice) }} por
                {{ item.product.unit }}</small
              >
            </div>
            <fy-field
              label="Cantidad"
              help="Los botones cambian la cantidad en una unidad. Puedes escribir cantidades de 0.001 a 100000, con hasta tres decimales."
              ><label class="sr-only" [for]="'qty-' + item.product.id"
                >Cantidad de {{ item.product.name }}</label
              >
              <div class="quantity-controls">
                <button
                  type="button"
                  class="secondary"
                  [attr.aria-label]="
                    'Restar una unidad de ' + item.product.name
                  "
                  [disabled]="!canAdjustQuantity(item, -1)"
                  (click)="adjustQuantity(item, -1)"
                >
                  −
                </button>
                <input
                  [id]="'qty-' + item.product.id"
                  type="number"
                  inputmode="decimal"
                  min="0.001"
                  max="100000"
                  step="0.001"
                  [(ngModel)]="item.quantity"
                  (ngModelChange)="invalidate()"
                  (keydown.arrowup)="
                    $event.preventDefault(); adjustQuantity(item, 1)
                  "
                  (keydown.arrowdown)="
                    $event.preventDefault(); adjustQuantity(item, -1)
                  "
                />
                <button
                  type="button"
                  class="secondary"
                  [attr.aria-label]="'Sumar una unidad de ' + item.product.name"
                  [disabled]="!canAdjustQuantity(item, 1)"
                  (click)="adjustQuantity(item, 1)"
                >
                  +
                </button>
              </div> </fy-field
            ><button
              class="text-button"
              type="button"
              (click)="remove(item.product.id)"
              [attr.aria-label]="'Quitar ' + item.product.name"
            >
              Quitar
            </button>
          </div>
        } @empty {
          <div class="empty">
            <h4>La venta empieza aquí</h4>
            <p>Agrega uno o más productos del catálogo.</p>
          </div>
        }
        <div class="total-line">
          <span>Capital a financiar</span><strong>{{ money(total()) }}</strong>
        </div>
        <p class="fine">
          Se utiliza el precio al contado como capital para evitar duplicar
          intereses incluidos en el precio de lista.
        </p>
        <div class="form-grid">
          <fy-field
            label="Modalidad"
            help="Fin de mes genera un pago único; cuotas aplica método francés y gracia total. Debe estar permitida por cada producto."
            ><label class="sr-only" for="sale-mode">Modalidad</label
            ><select
              id="sale-mode"
              [(ngModel)]="mode"
              (ngModelChange)="
                invalidate(); months = mode === 'MONTH_END' ? 1 : 3
              "
            >
              <option value="INSTALLMENTS">Cuotas mensuales</option>
              <option value="MONTH_END">Fin de mes</option>
            </select></fy-field
          >
          <fy-field
            label="Número de cuotas"
            help="Plazo solicitado. Ejemplo: 3. Entero positivo hasta el máximo autorizado; pago único siempre utiliza 1."
            ><label class="sr-only" for="sale-months">Número de cuotas</label
            ><input
              id="sale-months"
              type="number"
              min="1"
              [max]="selected()?.terms.maxMonths ?? 120"
              step="1"
              [(ngModel)]="months"
              [disabled]="mode === 'MONTH_END'"
              (ngModelChange)="invalidate()"
          /></fy-field>
        </div>
        <button
          class="full secondary"
          type="button"
          [disabled]="busy || !accountId || !cart.length"
          (click)="simulate()"
        >
          {{ busy ? "Calculando…" : "Simular financiamiento" }}
        </button>
      </section>
    </div>
    @if (simulation; as schedule) {
      @let installments = mode === "INSTALLMENTS";
      @let totalInterest = centsDifference(schedule.total, schedule.financed);
      @let graceInterest =
        installments ? schedule.graceInterest : totalInterest;
      <section class="panel schedule-panel">
        <div class="section-heading schedule-heading">
          <h3>Revisa el cronograma antes de confirmar</h3>
          <div class="schedule-amount">
            <span>Importe total a pagar</span>
            <strong>{{ money(schedule.total) }}</strong>
          </div>
        </div>
        <div class="schedule-sections">
          <details class="schedule-detail">
            <summary>Datos de la operación</summary>
            <div class="schedule-body">
              <dl class="schedule-facts">
                <div>
                  <dt>Capital original</dt>
                  <dd>{{ money(schedule.financed) }}</dd>
                </div>
                <div>
                  <dt>Fecha de compra</dt>
                  <dd>{{ schedule.purchaseDate | date: "dd/MM/yyyy" }}</dd>
                </div>
                <div>
                  <dt>Modalidad</dt>
                  <dd>
                    {{ installments ? "Cuotas mensuales" : "Fin de mes" }}
                  </dd>
                </div>
                <div>
                  <dt>Método de amortización</dt>
                  <dd>{{ installments ? "Francés" : "Pago único" }}</dd>
                </div>
                <div>
                  <dt>Gracia</dt>
                  <dd>
                    {{
                      installments
                        ? "Total, con capitalización de intereses"
                        : "Interés compensatorio hasta el vencimiento"
                    }}
                  </dd>
                </div>
                <div>
                  <dt>Número de pagos</dt>
                  <dd>{{ schedule.rows.length }}</dd>
                </div>
                <div>
                  <dt>Frecuencia de pago</dt>
                  <dd>{{ installments ? "Mensual" : "Un solo pago" }}</dd>
                </div>
                <div>
                  <dt>Base de cálculo</dt>
                  <dd>30/360 comercial</dd>
                </div>
              </dl>
            </div>
          </details>
          <details class="schedule-detail">
            <summary>Períodos y fechas</summary>
            <div class="schedule-body">
              <div
                class="schedule-scroll"
                tabindex="0"
                role="region"
                aria-label="Línea de tiempo del financiamiento"
              >
                <ol class="schedule-timeline">
                  <li>
                    <span>Compra</span
                    ><strong>{{
                      schedule.purchaseDate | date: "dd/MM/yyyy"
                    }}</strong>
                  </li>
                  @if (installments) {
                    <li>
                      <span>Período cero</span
                      ><strong>{{
                        schedule.periodZero | date: "dd/MM/yyyy"
                      }}</strong>
                    </li>
                  }
                  @for (row of schedule.rows; track row.number) {
                    <li>
                      <span>{{
                        installments ? "Cuota " + row.number : "Vencimiento"
                      }}</span>
                      <strong>{{ row.dueDate | date: "dd/MM/yyyy" }}</strong>
                      <span>{{ money(row.amount) }}</span>
                    </li>
                  }
                </ol>
              </div>
              <dl class="schedule-facts">
                <div>
                  <dt>
                    {{
                      installments
                        ? "Duración de la gracia"
                        : "Plazo hasta el pago"
                    }}
                  </dt>
                  <dd>{{ schedule.graceDays }} días comerciales</dd>
                </div>
                @if (installments) {
                  <div>
                    <dt>Duración de cada período de amortización</dt>
                    <dd>30 días comerciales</dd>
                  </div>
                  <div>
                    <dt>Plazo de amortización</dt>
                    <dd>{{ schedule.rows.length * 30 }} días comerciales</dd>
                  </div>
                  <div>
                    <dt>Plazo total</dt>
                    <dd>
                      {{ schedule.graceDays + schedule.rows.length * 30 }} días
                      comerciales
                    </dd>
                  </div>
                }
              </dl>
            </div>
          </details>
          <details class="schedule-detail">
            <summary>Detalle del cálculo financiero</summary>
            <div class="schedule-body">
              <h4>Tasa pactada y equivalencias</h4>
              <dl class="schedule-facts">
                <div>
                  <dt>Tasa compensatoria</dt>
                  <dd>
                    {{ schedule.compensatoryRate.percent | number: "1.0-7" }} %
                    {{
                      schedule.compensatoryRate.type === "NOMINAL"
                        ? "nominal"
                        : "efectiva"
                    }}
                    a {{ schedule.compensatoryRate.periodDays }} días
                  </dd>
                </div>
                @if (schedule.compensatoryRate.type === "NOMINAL") {
                  <div>
                    <dt>Capitalización de la tasa nominal</dt>
                    <dd>
                      Cada
                      {{ schedule.compensatoryRate.capitalizationDays }} días
                    </dd>
                  </div>
                }
                <div>
                  <dt>Tasa efectiva mensual (TEM)</dt>
                  <dd>{{ schedule.tem * 100 | number: "1.2-7" }} %</dd>
                </div>
                <div>
                  <dt>Tasa efectiva anual (TEA)</dt>
                  <dd>{{ schedule.tea * 100 | number: "1.2-7" }} %</dd>
                </div>
                <div>
                  <dt>
                    {{
                      installments
                        ? "Tasa efectiva durante la gracia"
                        : "Tasa efectiva hasta el vencimiento"
                    }}
                  </dt>
                  <dd>
                    {{ schedule.effectiveGraceRate * 100 | number: "1.2-7" }} %
                  </dd>
                </div>
              </dl>
              <h4>
                {{
                  installments
                    ? "Capitalización durante la gracia"
                    : "Cálculo del pago único"
                }}
              </h4>
              <p class="schedule-equation">
                {{
                  installments
                    ? "Capital al período cero = capital original + interés de gracia"
                    : "Pago único = capital original + interés compensatorio"
                }}
              </p>
              <dl class="schedule-facts">
                <div>
                  <dt>Capital original</dt>
                  <dd>{{ money(schedule.financed) }}</dd>
                </div>
                <div>
                  <dt>
                    {{
                      installments
                        ? "Interés de gracia"
                        : "Interés compensatorio"
                    }}
                  </dt>
                  <dd>{{ money(graceInterest) }}</dd>
                </div>
                <div>
                  <dt>
                    {{
                      installments ? "Capital al período cero" : "Pago único"
                    }}
                  </dt>
                  <dd>
                    {{
                      money(
                        installments ? schedule.capitalized : schedule.total
                      )
                    }}
                  </dd>
                </div>
              </dl>
              @if (installments) {
                <h4>Cálculo de la cuota francesa</h4>
                <p class="schedule-equation">
                  @if (schedule.tem > 0) {
                    Cuota = C₀ × [i × (1 + i)<sup>n</sup>] / [(1 + i)<sup
                      >n</sup
                    >
                    − 1]
                  } @else {
                    Cuota = C₀ / n
                  }
                </p>
                <p class="fine">
                  C₀ es el capital al período cero, i es la TEM y n es el número
                  de cuotas.
                </p>
                <dl class="schedule-facts">
                  <div>
                    <dt>Cuota mensual inicial</dt>
                    <dd>{{ money(schedule.rows[0].amount) }}</dd>
                  </div>
                </dl>
              }
            </div>
          </details>
          <details class="schedule-detail" open>
            <summary>Cronograma de amortización</summary>
            <div class="schedule-body">
              <p class="fine schedule-scroll-hint">
                Desliza la tabla para ver todos los importes.
              </p>
              <div
                class="table-scroll"
                tabindex="0"
                role="region"
                aria-label="Tabla del cronograma de amortización"
              >
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Período</th>
                      <th scope="col">Inicio</th>
                      <th scope="col">Fin del período</th>
                      <th scope="col" class="numeric">Días</th>
                      <th scope="col" class="numeric">Saldo inicial</th>
                      <th scope="col" class="numeric">Interés</th>
                      <th scope="col" class="numeric">Amortización</th>
                      <th scope="col" class="numeric">Cuota</th>
                      <th scope="col" class="numeric">Saldo final</th>
                    </tr>
                  </thead>
                  <tbody>
                    @if (installments) {
                      <tr class="schedule-grace">
                        <td>0 · Gracia</td>
                        <td>
                          {{ schedule.purchaseDate | date: "dd/MM/yyyy" }}
                        </td>
                        <td>{{ schedule.periodZero | date: "dd/MM/yyyy" }}</td>
                        <td class="numeric">{{ schedule.graceDays }}</td>
                        <td class="numeric">{{ money(schedule.financed) }}</td>
                        <td class="numeric">
                          {{ money(schedule.graceInterest) }}
                        </td>
                        <td class="numeric">{{ money(0) }}</td>
                        <td class="numeric">{{ money(0) }}</td>
                        <td class="numeric">
                          {{ money(schedule.capitalized) }}
                        </td>
                      </tr>
                    }
                    @for (
                      row of schedule.rows;
                      track row.number;
                      let index = $index
                    ) {
                      <tr>
                        <td>{{ row.number }}</td>
                        <td>
                          {{
                            (index
                              ? schedule.rows[index - 1].dueDate
                              : installments
                                ? schedule.periodZero
                                : schedule.purchaseDate
                            ) | date: "dd/MM/yyyy"
                          }}
                        </td>
                        <td>{{ row.dueDate | date: "dd/MM/yyyy" }}</td>
                        <td class="numeric">
                          {{ installments ? 30 : schedule.graceDays }}
                        </td>
                        <td class="numeric">{{ money(row.opening) }}</td>
                        <td class="numeric">{{ money(row.interest) }}</td>
                        <td class="numeric">{{ money(row.principal) }}</td>
                        <td class="numeric">
                          <strong>{{ money(row.amount) }}</strong>
                        </td>
                        <td class="numeric">{{ money(row.closing) }}</td>
                      </tr>
                    }
                  </tbody>
                  <tfoot>
                    <tr>
                      <th scope="row" colspan="3">Total</th>
                      <td class="numeric">
                        {{
                          schedule.graceDays +
                            (installments ? schedule.rows.length * 30 : 0)
                        }}
                      </td>
                      <td></td>
                      <td class="numeric">{{ money(totalInterest) }}</td>
                      <td class="numeric">{{ money(schedule.capitalized) }}</td>
                      <td class="numeric">{{ money(schedule.total) }}</td>
                      <td></td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              <h4>Composición del importe total</h4>
              <div class="schedule-composition" aria-hidden="true">
                <span
                  [style.width.%]="(100 * schedule.financed) / schedule.total"
                ></span>
              </div>
              <dl class="schedule-facts">
                <div>
                  <dt>
                    <span class="schedule-swatch" aria-hidden="true"></span
                    >Capital original
                  </dt>
                  <dd>{{ money(schedule.financed) }}</dd>
                </div>
                <div>
                  <dt>
                    <span
                      class="schedule-swatch interest"
                      aria-hidden="true"
                    ></span
                    >Intereses totales
                  </dt>
                  <dd>{{ money(totalInterest) }}</dd>
                </div>
                @if (installments) {
                  <div>
                    <dt>Intereses de gracia</dt>
                    <dd>{{ money(schedule.graceInterest) }}</dd>
                  </div>
                  <div>
                    <dt>Intereses de amortización</dt>
                    <dd>
                      {{
                        money(
                          centsDifference(totalInterest, schedule.graceInterest)
                        )
                      }}
                    </dd>
                  </div>
                }
              </dl>
            </div>
          </details>
          <details class="schedule-detail">
            <summary>Comportamiento de las cuotas</summary>
            <div class="schedule-body">
              @let maxPayment = largestPayment(schedule.rows);
              <p class="payment-chart-legend">
                <span
                  ><i class="schedule-swatch principal" aria-hidden="true"></i
                  >Amortización</span
                >
                <span
                  ><i class="schedule-swatch interest" aria-hidden="true"></i
                  >Interés</span
                >
              </p>
              <ol class="payment-chart" role="list">
                @for (row of schedule.rows; track row.number) {
                  <li class="payment-chart-row">
                    <strong>{{
                      installments ? "Cuota " + row.number : "Pago único"
                    }}</strong>
                    <div class="payment-chart-breakdown">
                      <div class="payment-chart-track" aria-hidden="true">
                        <span
                          class="payment-chart-principal"
                          [style.width.%]="(100 * row.principal) / maxPayment"
                        ></span>
                        <span
                          class="payment-chart-interest"
                          [style.width.%]="(100 * row.interest) / maxPayment"
                        ></span>
                      </div>
                      <div class="payment-chart-values">
                        <span
                          ><span class="sr-only">Amortización </span
                          >{{ money(row.principal) }}</span
                        >
                        <span
                          ><span class="sr-only">Interés </span
                          >{{ money(row.interest) }}</span
                        >
                      </div>
                    </div>
                    <strong class="payment-chart-total"
                      ><span class="sr-only">Total </span
                      >{{ money(row.amount) }}</strong
                    >
                  </li>
                }
              </ol>
            </div>
          </details>
        </div>
        <div class="form-actions">
          <span class="fine"
            >Al confirmar se conservarán los precios y las tasas pactadas.</span
          ><button type="button" [disabled]="busy" (click)="confirm()">
            {{ busy ? "Registrando…" : "Confirmar y registrar compra" }}
          </button>
        </div>
      </section>
    }`,
})
export class PointOfSaleComponent {
  private changeDetector = inject(ChangeDetectorRef);
  api = inject(ApiService);
  storeId = input.required<number>();
  customers = input.required<any[]>();
  products = input.required<any[]>();
  completed = output();
  accountId: number | null = null;
  query = "";
  cart: CartItem[] = [];
  mode = "INSTALLMENTS";
  months = 3;
  simulation: any = null;
  error = "";
  success = "";
  busy = false;
  private operationKey = "";
  private revision = 0;
  constructor() {
    effect(() => {
      this.storeId();
      this.accountId = null;
      this.cart = [];
      this.invalidate();
    });
  }
  selected() {
    return this.customers().find(
      (entry) => entry.account.id === this.accountId,
    );
  }
  filtered() {
    return this.products().filter(
      (product) =>
        product.active &&
        (product.name + " " + product.code)
          .toLowerCase()
          .includes(this.query.toLowerCase()),
    );
  }
  money(value: any, currency?: string) {
    return new Intl.NumberFormat("es-PE", {
      style: "currency",
      currency: currency ?? this.selected()?.account.currency ?? "PEN",
    }).format(Number(value));
  }
  centsDifference(total: number, part: number) {
    return (Math.round(total * 100) - Math.round(part * 100)) / 100;
  }
  largestPayment(rows: readonly { amount: number }[]) {
    return Math.max(0, ...rows.map((row) => row.amount)) || 1;
  }
  total() {
    return this.cart.reduce(
      (sum, item) =>
        sum +
        Math.round(item.product.cashPrice * (item.quantity ?? 0) * 100) / 100,
      0,
    );
  }
  add(product: any) {
    const item = this.cart.find((entry) => entry.product.id === product.id);
    if (item) {
      this.adjustQuantity(item, 1);
      return;
    }
    this.cart.push({ product, quantity: 1 });
    this.invalidate();
  }
  private validQuantity(value: number | null): value is number {
    return (
      value !== null &&
      value >= 0.001 &&
      value <= 100000 &&
      value === Number(value.toFixed(3))
    );
  }
  canAdjustQuantity(item: CartItem, step: -1 | 1) {
    const quantity = item.quantity;
    if (quantity === null) return step === 1;
    return (
      this.validQuantity(quantity) &&
      this.validQuantity(Number((quantity + step).toFixed(3)))
    );
  }
  adjustQuantity(item: CartItem, step: -1 | 1) {
    if (!this.canAdjustQuantity(item, step)) return;
    item.quantity = Number(((item.quantity ?? 0) + step).toFixed(3));
    this.invalidate();
  }
  remove(id: number) {
    this.cart = this.cart.filter((item) => item.product.id !== id);
    this.invalidate();
  }
  invalidate() {
    this.revision++;
    this.simulation = null;
    this.operationKey = "";
    this.error = "";
    this.success = "";
  }
  payload() {
    return {
      accountId: this.accountId,
      mode: this.mode,
      months: Number(this.months),
      items: this.cart.map((item) => ({
        productId: item.product.id,
        quantity: item.quantity,
      })),
    };
  }
  async simulate() {
    if (this.busy) return;
    this.invalidate();
    if (this.cart.some((item) => !this.validQuantity(item.quantity))) {
      this.error =
        "Ingresa una cantidad entre 0.001 y 100000, con hasta tres decimales.";
      return;
    }
    const revision = this.revision;
    try {
      this.busy = true;
      this.error = "";
      try {
        const operationKey = createOperationKey();
        const simulation = await this.api.post(
          `/stores/${this.storeId()}/sales/simulate`,
          this.payload(),
        );
        if (revision !== this.revision) return;
        this.operationKey = operationKey;
        this.simulation = simulation;
      } catch (error: any) {
        if (revision === this.revision) {
          this.simulation = null;
          this.operationKey = "";
          this.error =
            error.error?.message ??
            (error instanceof Error
              ? error.message
              : "No fue posible simular la compra.");
        }
      } finally {
        this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async confirm() {
    try {
      if (this.busy || !this.simulation || !this.operationKey) return;
      this.busy = true;
      this.error = "";
      try {
        const purchase = await this.api.post(
          `/stores/${this.storeId()}/sales`,
          this.payload(),
          this.operationKey,
        );
        this.success = `Compra #${purchase.id} registrada. El cronograma ya está disponible en la cuenta corriente.`;
        this.cart = [];
        this.simulation = null;
        this.completed.emit();
      } catch (error: any) {
        this.error =
          error.error?.message ??
          "No se pudo confirmar. Reintenta para consultar la misma operación sin duplicarla.";
      } finally {
        this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
}

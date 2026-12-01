import { ChangeDetectorRef } from "@angular/core";
import { Component, input, inject, effect } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { CommonModule } from "@angular/common";
import { ApiService } from "../core/api.service";
import { createOperationKey } from "../core/operation-key";
import { FieldComponent } from "../shared/field.component";
@Component({
  selector: "fy-account",
  standalone: true,
  imports: [FormsModule, CommonModule, FieldComponent],
  template: ` <div class="section-heading">
      <div>
        <h2>Cuenta corriente</h2>
        <p>Capital pendiente, obligaciones y movimientos del cliente.</p>
      </div>
      @if (detail) {
        <a
          class="button secondary"
          [href]="
            '/api/stores/' +
            storeId() +
            '/accounts/' +
            accountId +
            '/export.csv'
          "
          >Exportar CSV</a
        >
      }
    </div>
    <fy-field
      label="Cuenta del cliente"
      help="Selecciona una cuenta autorizada del comercio. Ejemplo: Juan Pérez. Cada cuenta tiene una moneda y condiciones independientes."
      ><label class="sr-only" for="account-select">Cuenta del cliente</label
      ><select
        id="account-select"
        [(ngModel)]="accountId"
        (ngModelChange)="selectAccount($event)"
      >
        <option [ngValue]="null">Seleccionar cliente</option>
        @for (entry of customers(); track entry.account.id) {
          <option [ngValue]="entry.account.id">
            {{ entry.customer.firstName }} {{ entry.customer.lastName }} ·
            {{ entry.account.currency }}
          </option>
        }
      </select></fy-field
    >
    @if (error) {
      <p class="alert error" role="alert">{{ error }}</p>
    }
    @if (message) {
      <p class="alert success" role="status">{{ message }}</p>
    }
    @if (busy) {
      <p class="loading" role="status">Actualizando cuenta…</p>
    }
    @if (detail) {
      <div class="account-heading">
        <div class="avatar">
          {{ detail.customer.firstName.slice(0, 1)
          }}{{ detail.customer.lastName.slice(0, 1) }}
        </div>
        <div>
          <h3>
            {{ detail.customer.firstName }} {{ detail.customer.lastName }}
          </h3>
          <p>
            {{ detail.customer.documentType }}
            {{ detail.customer.documentNumber }} · {{ detail.account.currency }}
          </p>
        </div>
        <span class="tag">{{
          detail.customer.active ? "Cliente activo" : "Cliente inactivo"
        }}</span>
      </div>
      @if (detail.purchaseBalances) {
        <section class="panel account-card">
          <h3>Condiciones crediticias vigentes</h3>
          <dl class="account-facts">
            <div>
              <dt>Tasa compensatoria pactada</dt>
              <dd>{{ rateLabel(detail.terms.compensatory) }}</dd>
            </div>
            <div>
              <dt>Tasa moratoria pactada</dt>
              <dd>{{ rateLabel(detail.terms.penalty) }}</dd>
            </div>
            <div>
              <dt>Tasa efectiva mensual</dt>
              <dd>{{ detail.currentTem * 100 | number: "1.2-7" }} %</dd>
            </div>
            <div>
              <dt>Base de cálculo</dt>
              <dd>30/360 comercial</dd>
            </div>
          </dl>
        </section>
        <div class="account-card-grid">
          <section class="panel account-card">
            <h3>Línea de crédito</h3>
            <span class="fine">Crédito disponible</span>
            <strong class="account-card-amount green">{{
              money(detail.available)
            }}</strong>
            <div class="account-meter" aria-hidden="true">
              <span
                [style.width.%]="
                  share(detail.account.used, detail.terms.creditLimit)
                "
              ></span>
            </div>
            <dl class="account-facts">
              <div>
                <dt>Límite de crédito</dt>
                <dd>{{ money(detail.terms.creditLimit) }}</dd>
              </div>
              <div>
                <dt>Capital comprometido</dt>
                <dd>{{ money(detail.account.used) }}</dd>
              </div>
              @if (detail.terms.creditLimit > 0) {
                <div>
                  <dt>Utilización</dt>
                  <dd>
                    {{
                      (detail.account.used / detail.terms.creditLimit) * 100
                        | number: "1.0-2"
                    }}
                    %
                  </dd>
                </div>
              }
            </dl>
          </section>
          <section class="panel account-card">
            <h3>Capital pendiente consolidado</h3>
            <strong class="account-card-amount">{{
              money(detail.account.used)
            }}</strong>
            <p class="fine">
              Incluye la gracia capitalizada en compras a cuotas.
            </p>
            <dl class="account-facts">
              @for (
                balance of detail.purchaseBalances;
                track balance.purchaseId
              ) {
                @if (balance.remainingCapital > 0) {
                  <div>
                    <dt>Compra #{{ balance.purchaseId }}</dt>
                    <dd>
                      {{ money(balance.remainingCapital) }} ·
                      {{
                        share(balance.remainingCapital, detail.account.used)
                          | number: "1.0-2"
                      }}
                      %
                    </dd>
                    <div class="account-meter" aria-hidden="true">
                      <span
                        [style.width.%]="
                          share(balance.remainingCapital, detail.account.used)
                        "
                      ></span>
                    </div>
                  </div>
                }
              }
            </dl>
            @if (!detail.account.used) {
              <p class="fine">La cuenta no tiene capital pendiente.</p>
            }
          </section>
          <section class="panel account-card">
            <h3>Composición de la deuda</h3>
            <strong class="account-card-amount">{{
              money(detail.projectedDebt)
            }}</strong>
            <p class="fine">
              Total proyectado con la mora al {{ today | date: "dd/MM/yyyy" }}.
            </p>
            <div class="account-debt-bar" aria-hidden="true">
              <span
                [style.width.%]="
                  share(detail.account.used, detail.projectedDebt)
                "
              ></span>
              <span
                [style.width.%]="
                  share(detail.accruedInterest, detail.projectedDebt)
                "
              ></span>
              <span
                [style.width.%]="
                  share(detail.futureInterest, detail.projectedDebt)
                "
              ></span>
              <span
                [style.width.%]="share(detail.penalty, detail.projectedDebt)"
              ></span>
            </div>
            <dl class="account-facts">
              <div>
                <dt>Capital pendiente</dt>
                <dd>{{ money(detail.account.used) }}</dd>
              </div>
              <div>
                <dt>Compensatorio devengado pendiente</dt>
                <dd>{{ money(detail.accruedInterest) }}</dd>
              </div>
              <div>
                <dt>Compensatorio futuro</dt>
                <dd>{{ money(detail.futureInterest) }}</dd>
              </div>
              <div>
                <dt>Mora al corte</dt>
                <dd>{{ money(detail.penalty) }}</dd>
              </div>
              <div>
                <dt>Total exigible hoy</dt>
                <dd>{{ money(quote?.total ?? 0) }}</dd>
              </div>
              <div>
                <dt>Obligaciones futuras</dt>
                <dd>{{ money(detail.futureDebt) }}</dd>
              </div>
            </dl>
          </section>
        </div>
        <div class="two-columns account-payment-grid">
          <section class="panel account-card">
            <h3>Obligaciones exigibles</h3>
            @for (due of quote?.obligations ?? []; track due.obligation.id) {
              <details class="schedule-detail account-due">
                <summary>
                  Compra #{{ due.obligation.purchaseId }} · Cuota
                  {{ due.obligation.number }} · {{ money(due.total) }}
                </summary>
                <div class="schedule-body">
                  <p class="fine">
                    Vence el {{ due.obligation.dueDate | date: "dd/MM/yyyy" }}
                  </p>
                  <dl class="account-facts">
                    <div>
                      <dt>Capital</dt>
                      <dd>{{ money(due.obligation.principal) }}</dd>
                    </div>
                    <div>
                      <dt>Interés compensatorio</dt>
                      <dd>{{ money(due.obligation.interest) }}</dd>
                    </div>
                    <div>
                      <dt>Tiempo de atraso</dt>
                      <dd>{{ due.lateDays }} días comerciales</dd>
                    </div>
                    @if (due.penaltyRate) {
                      <div>
                        <dt>Tasa efectiva aplicada al atraso</dt>
                        <dd>
                          {{
                            due.effectivePenaltyRate * 100 | number: "1.2-10"
                          }}
                          %
                        </dd>
                      </div>
                    }
                    <div>
                      <dt>Importe de la mora</dt>
                      <dd>
                        <strong>{{ money(due.penalty) }}</strong>
                      </dd>
                    </div>
                    @if (due.penaltyRate) {
                      <div>
                        <dt>Tasa moratoria pactada en la compra</dt>
                        <dd>{{ rateLabel(due.penaltyRate) }}</dd>
                      </div>
                      <div>
                        <dt>Base de cálculo (capital + compensatorio)</dt>
                        <dd>{{ money(due.obligation.amount) }}</dd>
                      </div>
                    }
                  </dl>
                  @if (due.penaltyRate) {
                    <p class="fine">
                      La mora se obtiene multiplicando la base por la tasa
                      efectiva del atraso y redondeando a dos decimales.
                    </p>
                  }
                </div>
              </details>
            } @empty {
              <p class="fine">No hay obligaciones exigibles al corte.</p>
            }
          </section>
          <section class="panel account-card">
            <h3>Distribución del pago completo</h3>
            @if (quote?.total > 0) {
              <p>
                Importe a liquidar <strong>{{ money(quote.total) }}</strong>
              </p>
              <ol class="account-allocation">
                <li>
                  <span>Interés moratorio</span
                  ><strong>{{ money(quote.penalty) }}</strong>
                </li>
                <li>
                  <span>Interés compensatorio</span
                  ><strong>{{ money(quote.interest) }}</strong>
                </li>
                <li>
                  <span>Amortización de capital</span
                  ><strong>{{ money(quote.principal) }}</strong>
                </li>
              </ol>
              <dl class="account-facts">
                <div>
                  <dt>Crédito disponible después del pago</dt>
                  <dd>
                    {{
                      money(
                        asNumber(detail.available) + asNumber(quote.principal)
                      )
                    }}
                  </dd>
                </div>
              </dl>
            } @else {
              <p class="fine">
                La distribución se muestra cuando hay un importe exigible.
              </p>
            }
          </section>
        </div>
      }
      @if (!readOnly()) {
        <section class="panel settlement">
          <div>
            <h3>Liquidación de obligaciones exigibles</h3>
            <p>
              {{ quote?.obligations.length ?? 0 }} obligaciones · Mora, interés
              compensatorio y capital.
            </p>
            <strong class="settlement-total">{{
              money(quote?.total ?? 0)
            }}</strong>
          </div>
          <div class="settlement-controls">
            <fy-field
              label="Medio de pago"
              help="Forma de recepción del importe. Ejemplo: efectivo. No procesa cobros bancarios; registra la recepción verificada."
              ><label class="sr-only" for="payment-method">Medio de pago</label
              ><select id="payment-method" [(ngModel)]="method">
                <option value="CASH">Efectivo</option>
                <option value="TRANSFER">Transferencia</option>
                <option value="CARD">Tarjeta</option>
              </select></fy-field
            ><button
              type="button"
              [disabled]="busy || !quote?.total"
              (click)="confirming = true"
            >
              Registrar pago completo
            </button>
          </div>
        </section>
      }
      @if (confirming) {
        <section
          class="alert confirmation"
          role="alertdialog"
          aria-label="Confirmar pago"
        >
          <h3>Confirmar recepción de {{ money(quote.total) }}</h3>
          <p>
            Se registrará la cancelación completa de las obligaciones exigibles.
            Verifica que hayas recibido el dinero.
          </p>
          <div class="form-actions">
            <button
              class="secondary"
              type="button"
              (click)="confirming = false"
            >
              Cancelar</button
            ><button type="button" [disabled]="busy" (click)="pay()">
              Confirmar pago recibido
            </button>
          </div>
        </section>
      }
      <section class="panel">
        <h3>Obligaciones y cronogramas</h3>
        @if (detail.purchases.length) {
          <fy-field
            label="Cronograma por compra"
            help="Elige una compra para ver sus cuotas. Todas las compras muestra las obligaciones de la cuenta."
          >
            <label class="sr-only" for="schedule-purchase"
              >Cronograma por compra</label
            >
            <select id="schedule-purchase" [(ngModel)]="purchaseId">
              <option [ngValue]="null">Todas las compras</option>
              @for (purchase of detail.purchases; track purchase.id) {
                <option [ngValue]="purchase.id">
                  Compra #{{ purchase.id }} ·
                  {{ purchase.purchasedAt | date: "dd/MM/yyyy" }} ·
                  {{ money(purchase.financed) }}
                </option>
              }
            </select>
          </fy-field>
        }
        @if (selectedPurchase(); as purchase) {
          @if (selectedBalance(); as balance) {
            @let rows = scheduleObligations();
            <div class="two-columns purchase-insights">
              <article class="panel account-card">
                <h4>Resumen financiero · Compra #{{ purchase.id }}</h4>
                <dl class="account-facts">
                  <div>
                    <dt>Tasa compensatoria histórica</dt>
                    <dd>{{ rateLabel(balance.terms.compensatory) }}</dd>
                  </div>
                  <div>
                    <dt>Tasa moratoria histórica</dt>
                    <dd>{{ rateLabel(balance.terms.penalty) }}</dd>
                  </div>
                  <div>
                    <dt>TEM histórica</dt>
                    <dd>{{ balance.tem * 100 | number: "1.2-7" }} %</dd>
                  </div>
                  <div>
                    <dt>Capital original</dt>
                    <dd>{{ money(purchase.financed) }}</dd>
                  </div>
                  <div>
                    <dt>Capital financiado</dt>
                    <dd>{{ money(purchase.capitalized) }}</dd>
                  </div>
                  <div>
                    <dt>Capital pendiente</dt>
                    <dd>{{ money(balance.remainingCapital) }}</dd>
                  </div>
                  @if (purchase.mode === "INSTALLMENTS") {
                    <div>
                      <dt>Gracia incluida en capital</dt>
                      <dd>{{ money(purchase.graceInterest) }}</dd>
                    </div>
                    <div>
                      <dt>Gracia devengada al corte</dt>
                      <dd>{{ money(balance.accruedGrace) }}</dd>
                    </div>
                  }
                  <div>
                    <dt>Interés programado pendiente</dt>
                    <dd>{{ money(balance.scheduledInterest) }}</dd>
                  </div>
                  <div>
                    <dt>De ese interés, devengado</dt>
                    <dd>{{ money(balance.accruedInterest) }}</dd>
                  </div>
                  <div>
                    <dt>De ese interés, futuro</dt>
                    <dd>
                      {{
                        money(
                          balance.scheduledInterest - balance.accruedInterest
                        )
                      }}
                    </dd>
                  </div>
                  <div>
                    <dt>Total programado de la compra</dt>
                    <dd>{{ money(balance.total) }}</dd>
                  </div>
                  <div>
                    <dt>Cuotas pagadas</dt>
                    <dd>{{ balance.paidCount }} de {{ rows.length }}</dd>
                  </div>
                  <div>
                    <dt>Avance de amortización</dt>
                    <dd>
                      {{
                        share(
                          purchase.capitalized - balance.remainingCapital,
                          purchase.capitalized
                        ) | number: "1.0-2"
                      }}
                      %
                    </dd>
                  </div>
                </dl>
              </article>
              <article class="panel account-card">
                <h4>Línea de tiempo</h4>
                <div
                  class="schedule-scroll"
                  tabindex="0"
                  role="region"
                  aria-label="Fechas de la compra seleccionada"
                >
                  <ol class="schedule-timeline">
                    <li>
                      <span>Compra</span
                      ><strong>{{
                        purchase.purchasedAt | date: "dd/MM/yyyy"
                      }}</strong>
                    </li>
                    @if (purchase.mode === "INSTALLMENTS") {
                      <li>
                        <span>Fin de gracia</span
                        ><strong>{{
                          purchase.periodZero | date: "dd/MM/yyyy"
                        }}</strong>
                      </li>
                    }
                    @for (row of rows; track row.id) {
                      <li>
                        <span>Cuota {{ row.number }}</span
                        ><strong>{{ row.dueDate | date: "dd/MM/yyyy" }}</strong>
                      </li>
                    }
                  </ol>
                </div>
                <dl class="account-facts">
                  <div>
                    <dt>
                      {{
                        purchase.mode === "INSTALLMENTS"
                          ? "Gracia"
                          : "Plazo hasta el pago"
                      }}
                    </dt>
                    <dd>{{ balance.graceDays }} días comerciales</dd>
                  </div>
                  @if (purchase.mode === "INSTALLMENTS") {
                    <div>
                      <dt>Amortización</dt>
                      <dd>{{ balance.amortizationDays }} días comerciales</dd>
                    </div>
                    <div>
                      <dt>Plazo total</dt>
                      <dd>
                        {{ balance.graceDays + balance.amortizationDays }} días
                        comerciales
                      </dd>
                    </div>
                  }
                </dl>
              </article>
              <article class="panel account-card">
                <h4>Composición de las cuotas</h4>
                <p class="payment-chart-legend">
                  <span
                    ><i class="schedule-swatch principal" aria-hidden="true"></i
                    >Amortización</span
                  ><span
                    ><i class="schedule-swatch interest" aria-hidden="true"></i
                    >Interés</span
                  >
                </p>
                @let largest = largestPayment(rows);
                <ol class="payment-chart" role="list">
                  @for (row of rows; track row.id) {
                    <li class="payment-chart-row">
                      <strong>Cuota {{ row.number }}</strong>
                      <div>
                        <div class="payment-chart-track" aria-hidden="true">
                          <span
                            class="payment-chart-principal"
                            [style.width.%]="share(row.principal, largest)"
                          ></span
                          ><span
                            class="payment-chart-interest"
                            [style.width.%]="share(row.interest, largest)"
                          ></span>
                        </div>
                        <div class="payment-chart-values">
                          <span
                            ><span class="sr-only">Amortización </span
                            >{{ money(row.principal) }}</span
                          ><span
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
              </article>
              <article class="panel account-card">
                <h4>Evolución del saldo programado</h4>
                @if (rows.length) {
                  <svg
                    class="account-balance-chart"
                    viewBox="0 0 320 135"
                    role="img"
                    aria-label="Evolución programada del capital desde la compra hasta el último pago. Los importes por cuota figuran en la tabla."
                  >
                    <path d="M8 8V125H312" class="account-chart-axis" />
                    <polyline
                      [attr.points]="balancePoints(purchase, rows)"
                      class="account-chart-line"
                    />
                  </svg>
                  <dl class="account-facts">
                    <div>
                      <dt>Capital financiado</dt>
                      <dd>{{ money(purchase.capitalized) }}</dd>
                    </div>
                    <div>
                      <dt>Saldo final programado</dt>
                      <dd>{{ money(rows[rows.length - 1].closing) }}</dd>
                    </div>
                  </dl>
                } @else {
                  <p class="fine">Sin cuotas registradas para esta compra.</p>
                }
              </article>
            </div>
          }
        }
        <div class="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Compra / cuota</th>
                <th>Vencimiento</th>
                <th class="numeric">Saldo inicial</th>
                <th class="numeric">Capital</th>
                <th class="numeric">Interés</th>
                <th class="numeric">Importe</th>
                <th class="numeric">Saldo final</th>
                <th>Estado</th>
              </tr>
            </thead>
            <tbody>
              @for (row of scheduleObligations(); track row.id) {
                <tr>
                  <td>#{{ row.purchaseId }} / {{ row.number }}</td>
                  <td>{{ row.dueDate | date: "dd/MM/yyyy" }}</td>
                  <td class="numeric">{{ money(row.opening) }}</td>
                  <td class="numeric">{{ money(row.principal) }}</td>
                  <td class="numeric">{{ money(row.interest) }}</td>
                  <td class="numeric">
                    <strong>{{ money(row.amount) }}</strong>
                  </td>
                  <td class="numeric">{{ money(row.closing) }}</td>
                  <td>
                    <span
                      class="tag"
                      [class.danger]="!row.paid && isOverdue(row)"
                      >{{
                        row.paid
                          ? "Pagada"
                          : isOverdue(row)
                            ? "Vencida"
                            : "Pendiente"
                      }}</span
                    >
                  </td>
                </tr>
              } @empty {
                <tr>
                  <td colspan="8" class="empty">
                    {{
                      purchaseId === null
                        ? "Todavía no hay compras en esta cuenta."
                        : "Esta compra no tiene cuotas registradas."
                    }}
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </section>
      <div class="two-columns">
        <section class="panel">
          <h3>Compras registradas</h3>
          @for (purchase of detail.purchases; track purchase.id) {
            <div class="movement">
              <div>
                <strong>Compra #{{ purchase.id }}</strong
                ><small
                  >{{ purchase.purchasedAt | date: "dd/MM/yyyy HH:mm" }} ·
                  {{
                    purchase.mode === "INSTALLMENTS"
                      ? purchase.months + " cuotas"
                      : "Fin de mes"
                  }}</small
                ><small
                  >Periodo cero:
                  {{ purchase.periodZero | date: "dd/MM/yyyy" }}</small
                >
              </div>
              <strong>{{ money(purchase.financed) }}</strong>
            </div>
          } @empty {
            <p class="empty">Sin compras registradas.</p>
          }
        </section>
        <section class="panel">
          <h3>Pagos recibidos</h3>
          @for (payment of detail.payments; track payment.id) {
            <div class="movement">
              <div>
                <strong>Pago #{{ payment.id }}</strong
                ><small
                  >{{ payment.paidAt | date: "dd/MM/yyyy" }} ·
                  {{ paymentMethod(payment.method) }}</small
                ><small
                  >Capital {{ money(payment.principal) }} · Mora
                  {{ money(payment.penalty) }}</small
                >
              </div>
              <strong class="green">{{ money(payment.received) }}</strong>
            </div>
          } @empty {
            <p class="empty">Sin pagos registrados.</p>
          }
        </section>
      </div>
      <section class="panel">
        <h3>Estados de cuenta históricos</h3>
        @for (cycle of detail.cycles; track cycle.id) {
          <details class="cycle">
            <summary>
              Corte {{ cycle.cutoff | date: "dd/MM/yyyy HH:mm" }}
            </summary>
            <p>
              Generado el {{ cycle.generatedAt | date: "dd/MM/yyyy HH:mm" }}.
              Los importes y estados se conservan como estaban al generar este
              cierre.
            </p>
            <div class="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Compra / cuota</th>
                    <th>Vencimiento</th>
                    <th class="numeric">Capital</th>
                    <th class="numeric">Interés</th>
                    <th class="numeric">Importe</th>
                    <th>Estado al cierre</th>
                  </tr>
                </thead>
                <tbody>
                  @for (
                    obligation of cycleSnapshot(cycle).obligations;
                    track obligation.id
                  ) {
                    <tr>
                      <td>
                        #{{ obligation.purchaseId }} / {{ obligation.number }}
                      </td>
                      <td>{{ obligation.dueDate | date: "dd/MM/yyyy" }}</td>
                      <td class="numeric">{{ money(obligation.principal) }}</td>
                      <td class="numeric">{{ money(obligation.interest) }}</td>
                      <td class="numeric">{{ money(obligation.amount) }}</td>
                      <td>{{ obligation.paid ? "Pagada" : "Pendiente" }}</td>
                    </tr>
                  } @empty {
                    <tr>
                      <td colspan="6" class="empty">
                        Sin obligaciones en el periodo de este cierre.
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>
            <h4 class="spaced">Compras incluidas</h4>
            @for (
              purchase of cycleSnapshot(cycle).purchases;
              track purchase.id
            ) {
              <div class="movement">
                <div>
                  <strong>Compra #{{ purchase.id }}</strong
                  ><small
                    >{{ purchase.purchasedAt | date: "dd/MM/yyyy HH:mm" }} ·
                    {{
                      purchase.mode === "INSTALLMENTS"
                        ? purchase.months + " cuotas"
                        : "Fin de mes"
                    }}</small
                  >
                </div>
                <strong>{{ money(purchase.financed) }}</strong>
              </div>
            } @empty {
              <p>Sin compras incluidas.</p>
            }
          </details>
        } @empty {
          <p class="empty">Los estados se generan al cierre de cada ciclo.</p>
        }
      </section>
    }`,
})
export class AccountComponent {
  private changeDetector = inject(ChangeDetectorRef);
  private api = inject(ApiService);
  storeId = input.required<number>();
  customers = input.required<any[]>();
  readOnly = input(false);
  accountId: number | null = null;
  purchaseId: number | null = null;
  detail: any = null;
  quote: any = null;
  busy = false;
  error = "";
  message = "";
  method = "CASH";
  confirming = false;
  today = "";
  private operationKey = "";
  private loadVersion = 0;
  constructor() {
    effect(() => {
      const storeId = this.storeId();
      const entries = this.customers().filter(
        (entry) => entry.account.storeId === storeId,
      );
      if (!entries.length) {
        this.selectAccount(null);
        return;
      }
      if (!entries.some((entry) => entry.account.id === this.accountId)) {
        this.selectAccount(entries[0].account.id);
      }
    });
  }
  selectAccount(id: number | null) {
    this.accountId = id;
    this.purchaseId = null;
    this.detail = null;
    this.quote = null;
    this.confirming = false;
    this.error = "";
    this.message = "";
    this.operationKey = "";
    if (id === null) {
      this.loadVersion++;
      this.busy = false;
      return;
    }
    void this.load();
  }
  selectedPurchase() {
    return this.detail?.purchases.find(
      (purchase: { id: number }) => purchase.id === this.purchaseId,
    );
  }
  selectedBalance() {
    return this.detail?.purchaseBalances?.find(
      (balance: { purchaseId: number }) =>
        balance.purchaseId === this.purchaseId,
    );
  }
  asNumber(value: unknown) {
    return Number(value);
  }
  share(amount: number, denominator: number) {
    return denominator > 0
      ? Math.min(100, Math.max(0, (amount / denominator) * 100))
      : 0;
  }
  largestPayment(rows: readonly { amount: number }[]) {
    return Math.max(0, ...rows.map((row) => row.amount));
  }
  balancePoints(
    purchase: { financed: number; capitalized: number; mode: string },
    rows: readonly { closing: number }[],
  ) {
    const values = [purchase.financed];
    if (purchase.mode === "INSTALLMENTS") values.push(purchase.capitalized);
    values.push(...rows.map((row) => row.closing));
    const max = Math.max(...values, 1);
    return values
      .map(
        (value, index) =>
          `${8 + (index * 304) / (values.length - 1)},${125 - (value / max) * 111}`,
      )
      .join(" ");
  }
  rateLabel(rate: {
    type: string;
    percent: number;
    periodDays: number;
    capitalizationDays: number;
  }) {
    const percent = new Intl.NumberFormat("es-PE", {
      maximumFractionDigits: 10,
    }).format(rate.percent);
    return rate.type === "NOMINAL"
      ? `${percent} % nominal a ${rate.periodDays} días · Capitalización cada ${rate.capitalizationDays} días`
      : `${percent} % efectiva a ${rate.periodDays} días`;
  }
  scheduleObligations() {
    return this.purchaseId === null
      ? this.detail.obligations
      : this.detail.obligations.filter(
          (row: { purchaseId: number }) => row.purchaseId === this.purchaseId,
        );
  }
  isOverdue(row: any) {
    return row.dueDate < this.today;
  }
  paymentMethod(code: string) {
    return (
      (
        {
          CASH: "Efectivo",
          TRANSFER: "Transferencia",
          CARD: "Tarjeta",
        } as Record<string, string>
      )[code] ?? "Otro medio"
    );
  }
  cycleSnapshot(cycle: any): { purchases: any[]; obligations: any[] } {
    if (!cycle.view) {
      try {
        cycle.view = JSON.parse(cycle.snapshotJson);
      } catch {
        cycle.view = { purchases: [], obligations: [] };
      }
    }
    return cycle.view;
  }
  money(value: any) {
    return new Intl.NumberFormat("es-PE", {
      style: "currency",
      currency: this.detail?.account.currency ?? "PEN",
    }).format(Number(value));
  }
  async load() {
    if (!this.accountId) return;
    const version = ++this.loadVersion;
    const base = `/stores/${this.storeId()}/accounts/${this.accountId}`;
    try {
      this.busy = true;
      this.error = "";
      try {
        const [detail, quote, clock] = await Promise.all([
          this.api.get(base),
          this.api.get(base + "/quote"),
          this.api.get("/clock"),
        ]);
        if (version !== this.loadVersion) return;
        this.detail = detail;
        this.quote = detail.liquidation ?? quote;
        this.today = detail.asOf ?? clock.dateTime.substring(0, 10);
        if (
          !detail.purchases.some(
            (purchase: { id: number }) => purchase.id === this.purchaseId,
          )
        )
          this.purchaseId = null;
        this.operationKey = createOperationKey();
      } catch (error: any) {
        if (version === this.loadVersion)
          this.error =
            error.error?.message ?? "No se pudo consultar la cuenta.";
      } finally {
        if (version === this.loadVersion) this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async pay() {
    try {
      this.busy = true;
      this.error = "";
      try {
        const result = await this.api.post(
          `/stores/${this.storeId()}/payments`,
          {
            accountId: this.accountId,
            received: Number(this.quote.total),
            method: this.method,
          },
          this.operationKey,
        );
        this.confirming = false;
        this.message = `Pago #${result.id} registrado. Capital pendiente: ${this.money(result.remainingCapital)}.`;
        await this.load();
      } catch (error: any) {
        this.error =
          error.error?.message ??
          "No se pudo registrar. Reintenta para verificar la misma operación.";
      } finally {
        this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
}

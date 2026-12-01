import { ChangeDetectorRef } from "@angular/core";
import { Component, input, inject } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { CommonModule } from "@angular/common";
import { ApiService } from "../core/api.service";
import { FieldComponent } from "../shared/field.component";
@Component({
  selector: "fy-yield",
  standalone: true,
  imports: [CommonModule, FormsModule, FieldComponent],
  styleUrl: "./yield.component.css",
  template: ` <section class="panel spaced">
    <h2>Rendimiento efectivo del financiamiento</h2>
    <p>
      Compara el capital entregado con las cuotas contratadas y sus fechas. Esta
      medida excluye costos del negocio y mora; no representa utilidad.
    </p>
    <div class="form-grid">
      <fy-field
        label="Cliente del reporte"
        help="Cuenta cuyas compras se analizarán. Ejemplo: Juan Pérez. Solo cuentas autorizadas en el establecimiento."
        ><label class="sr-only" for="yield-customer">Cliente del reporte</label
        ><select
          id="yield-customer"
          [(ngModel)]="accountId"
          (ngModelChange)="loadPurchases()"
        >
          <option [ngValue]="null">Seleccionar cliente</option>
          @for (entry of customers(); track entry.account.id) {
            <option [ngValue]="entry.account.id">
              {{ entry.customer.firstName }} {{ entry.customer.lastName }}
            </option>
          }
        </select></fy-field
      ><fy-field
        label="Compra financiada"
        help="Operación original que se desea analizar. Ejemplo: Compra #1. Se utilizan sus flujos contractuales y fechas con base 30/360."
        ><label class="sr-only" for="yield-purchase">Compra financiada</label
        ><select
          id="yield-purchase"
          [(ngModel)]="purchaseId"
          (ngModelChange)="calculate()"
        >
          <option [ngValue]="null">Seleccionar compra</option>
          @for (purchase of purchases; track purchase.id) {
            <option [ngValue]="purchase.id">
              #{{ purchase.id }} ·
              {{ purchase.purchasedAt | date: "dd/MM/yyyy" }} ·
              {{ purchase.currency }} {{ purchase.financed | number: "1.2-2" }}
            </option>
          }
        </select></fy-field
      >
    </div>
    @if (error) {
      <p class="alert error" role="alert">{{ error }}</p>
    }
    @if (result && selectedPurchase(); as purchase) {
      @let installments = purchase.mode === "INSTALLMENTS";
      <div class="yield-result">
        <header class="yield-result-heading">
          <h3>{{ customerName() }} · Compra #{{ purchase.id }}</h3>
          <p>
            {{
              installments
                ? "Método francés · " + purchase.months + " cuotas mensuales"
                : "Fin de mes · Pago único"
            }}
            · Base 30/360
          </p>
        </header>
        <dl class="yield-dates">
          <div>
            <dt>Fecha de compra</dt>
            <dd>{{ purchase.purchasedAt | date: "dd/MM/yyyy" }}</dd>
          </div>
          <div>
            <dt>Fecha de corte</dt>
            <dd>{{ purchase.cutoff | date: "dd/MM/yyyy" }}</dd>
          </div>
          @if (installments) {
            <div>
              <dt>Fin del período de gracia</dt>
              <dd>{{ purchase.periodZero | date: "dd/MM/yyyy" }}</dd>
            </div>
          }
          <div>
            <dt>Último cobro pactado</dt>
            <dd>{{ result.cashFlows.at(-1).date | date: "dd/MM/yyyy" }}</dd>
          </div>
        </dl>
        <dl class="yield-totals">
          <div>
            <dt>Capital original</dt>
            <dd>{{ money(purchase.financed, purchase.currency) }}</dd>
          </div>
          <div>
            <dt>Capital financiado</dt>
            <dd>{{ money(purchase.capitalized, purchase.currency) }}</dd>
          </div>
          <div>
            <dt>Intereses totales</dt>
            <dd>{{ money(result.contractedInterest, purchase.currency) }}</dd>
          </div>
          <div>
            <dt>Cobros contratados</dt>
            <dd>{{ money(result.contractedReceipts, purchase.currency) }}</dd>
          </div>
        </dl>

        <h4>Flujo financiero contractual</h4>
        <p class="fine yield-scroll-hint">Desliza para ver todos los flujos.</p>
        <div
          class="yield-scroll"
          role="region"
          tabindex="0"
          aria-label="Línea de tiempo de flujos contractuales"
        >
          <ol class="yield-timeline" role="list">
            <li class="yield-point yield-origin">
              <span class="yield-point-date">{{
                result.cashFlows[0].date | date: "dd/MM/yy"
              }}</span>
              <span class="yield-arrow" aria-hidden="true"></span>
              <strong class="yield-flow-value">{{
                signedMoney(result.cashFlows[0].amount, purchase.currency)
              }}</strong>
              <span class="yield-point-label">Compra</span>
            </li>
            @if (installments) {
              <li class="yield-point yield-grace">
                <span class="yield-grace-band"
                  >{{ result.graceDays }} días de gracia</span
                >
                <span class="yield-point-date">{{
                  purchase.periodZero | date: "dd/MM/yy"
                }}</span>
                <span class="yield-point-label">Período cero</span>
              </li>
            }
            @for (flow of result.cashFlows; track $index; let index = $index) {
              @if (index > 0) {
                <li class="yield-point yield-receipt">
                  <strong class="yield-flow-value">{{
                    signedMoney(flow.amount, purchase.currency)
                  }}</strong>
                  <span class="yield-arrow" aria-hidden="true"></span>
                  <span class="yield-point-date">{{
                    flow.date | date: "dd/MM/yy"
                  }}</span>
                  <span class="yield-point-label">{{
                    installments ? "Cuota " + index : "Pago único"
                  }}</span>
                </li>
              }
            }
          </ol>
        </div>
        <dl class="yield-outcome">
          <div>
            <dt>Plazo comercial total</dt>
            <dd>{{ result.termDays }} días</dd>
          </div>
          <div>
            <dt>Rendimiento efectivo del plazo</dt>
            <dd class="yield-positive">
              {{ result.periodEffectiveYield * 100 | number: "1.7-7" }} %
            </dd>
          </div>
          <div>
            <dt>Rendimiento anual efectivo contractual</dt>
            <dd class="yield-positive">
              {{ result.annualEffectiveYield * 100 | number: "1.7-7" }} %
            </dd>
          </div>
        </dl>
        <h4>Detalle de flujos contratados</h4>
        <div class="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">Fecha</th>
                <th scope="col" class="numeric">Días acumulados</th>
                <th scope="col" class="numeric">Flujo</th>
              </tr>
            </thead>
            <tbody>
              @for (flow of result.cashFlows; track $index) {
                <tr>
                  <td>{{ flow.date | date: "dd/MM/yyyy" }}</td>
                  <td class="numeric">{{ flow.elapsedDays }}</td>
                  <td
                    class="numeric"
                    [class.yield-negative]="flow.amount < 0"
                    [class.yield-positive]="flow.amount > 0"
                  >
                    {{ signedMoney(flow.amount, purchase.currency) }}
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </div>
    }
    @if (accountId) {
      <div class="form-actions">
        <a
          class="button secondary"
          [href]="
            '/api/stores/' +
            storeId() +
            '/accounts/' +
            accountId +
            '/export.csv'
          "
          >Exportar cuenta en CSV</a
        >
      </div>
    }
  </section>`,
})
export class YieldComponent {
  private changeDetector = inject(ChangeDetectorRef);
  private api = inject(ApiService);
  storeId = input.required<number>();
  customers = input.required<any[]>();
  accountId: number | null = null;
  purchaseId: number | null = null;
  purchases: any[] = [];
  result: any = null;
  error = "";
  selectedPurchase() {
    return this.purchases.find((purchase) => purchase.id === this.purchaseId);
  }
  customerName() {
    const customer = this.customers().find(
      (entry) => entry.account.id === this.accountId,
    )?.customer;
    return customer
      ? [customer.firstName, customer.lastName].filter(Boolean).join(" ")
      : "";
  }
  money(amount: number, currency: string) {
    return new Intl.NumberFormat("es-PE", {
      style: "currency",
      currency,
    }).format(amount);
  }
  signedMoney(amount: number, currency: string) {
    const sign = amount < 0 ? "− " : amount > 0 ? "+ " : "";
    return sign + this.money(Math.abs(amount), currency);
  }
  private revision = 0;
  async loadPurchases() {
    const revision = ++this.revision;
    this.result = null;
    this.purchaseId = null;
    this.purchases = [];
    this.error = "";
    if (!this.accountId) return;
    try {
      const account = await this.api.get(
        `/stores/${this.storeId()}/accounts/${this.accountId}`,
      );
      if (revision === this.revision) this.purchases = account.purchases;
    } catch (error: any) {
      if (revision === this.revision)
        this.error =
          error.error?.message ?? "No se pudieron consultar las compras.";
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async calculate() {
    const revision = ++this.revision;
    this.error = "";
    this.result = null;
    if (!this.purchaseId) return;
    try {
      const result = await this.api.get(
        `/stores/${this.storeId()}/purchases/${this.purchaseId}/yield`,
      );
      if (revision === this.revision) this.result = result;
    } catch (error: any) {
      if (revision === this.revision)
        this.error =
          error.error?.message ?? "No se pudo calcular el rendimiento.";
    } finally {
      this.changeDetector.markForCheck();
    }
  }
}

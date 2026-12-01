import { ChangeDetectorRef } from "@angular/core";
import { YieldComponent } from "./reporting/yield.component";
import {
  Component,
  ElementRef,
  HostListener,
  inject,
  OnInit,
  ViewChild,
} from "@angular/core";
import { DismissHelpDirective } from "./shared/dismiss-help.directive";
import { CommonModule } from "@angular/common";
import { FormsModule } from "@angular/forms";
import { ApiService } from "./core/api.service";
import { AuthComponent } from "./iam/auth.component";
import { EditorComponent, EditorField } from "./shared/editor.component";
import { FieldComponent } from "./shared/field.component";
import { PointOfSaleComponent } from "./sales/point-of-sale.component";
import { AccountComponent } from "./accounts/account.component";
import {
  customerFields,
  productFields,
  storeFields,
  defaultCustomer,
  customerPayload,
  flattenCustomer,
} from "./core/form-definitions";
@Component({
  selector: "app-root",
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    AuthComponent,
    EditorComponent,
    FieldComponent,
    PointOfSaleComponent,
    AccountComponent,
    YieldComponent,
    DismissHelpDirective,
  ],
  templateUrl: "./app.component.html",
})
export class AppComponent implements OnInit {
  private changeDetector = inject(ChangeDetectorRef);
  api = inject(ApiService);
  user: any = null;
  initialized = false;
  stores: any[] = [];
  registrations: any[] = [];
  reviewStore: any = null;
  reviewStatus = "APPROVED";
  reviewReason = "";
  historyStoreId: number | null = null;
  reviewHistory: any[] = [];
  readonly reviewLabels: Record<string, string> = {
    PENDING: "Pendiente",
    APPROVED: "Aprobado",
    OBSERVED: "Observado",
    REJECTED: "Rechazado",
  };
  readonly reviewActions: Record<string, string> = {
    STORE_REGISTERED: "Alta registrada",
    STORE_EDITED: "Datos editados",
    STORE_OBSERVED: "Observado",
    STORE_RESUBMITTED: "Correcciones reenviadas",
    STORE_APPROVED: "Aprobado",
    STORE_REJECTED: "Rechazado",
  };
  customers: any[] = [];
  products: any[] = [];
  dashboard: any = null;
  articles: any[] = [];
  tickets: any[] = [];
  users: any[] = [];
  audit: any[] = [];
  cycleStatus: any = null;
  selectedClosure: any = null;
  closureObligations: any[] = [];
  closingCycles = false;
  limits: any[] = [];
  storeId: number | null = null;
  page = "dashboard";
  busy = false;
  error = "";
  message = "";
  query = "";
  editorType = "";
  editingId: number | null = null;
  fields: EditorField[] = [];
  initial: Record<string, any> = {};
  clock: any = null;
  clockValue = "";
  currency = "PEN";
  mobileNav = false;
  @ViewChild("navigation") private navigation?: ElementRef<HTMLElement>;
  @ViewChild("navigationToggle")
  private navigationToggle?: ElementRef<HTMLButtonElement>;

  @HostListener("document:pointerdown", ["$event"])
  dismissNavigationOutside(event: PointerEvent) {
    if (!this.mobileNav) return;
    const path = event.composedPath();
    if (
      path.includes(this.navigation?.nativeElement as EventTarget) ||
      path.includes(this.navigationToggle?.nativeElement as EventTarget)
    )
      return;
    this.mobileNav = false;
    this.changeDetector.markForCheck();
  }

  @HostListener("document:keydown.escape")
  dismissNavigationWithEscape() {
    if (!this.mobileNav) return;
    this.mobileNav = false;
    this.navigationToggle?.nativeElement.focus();
    this.changeDetector.markForCheck();
  }
  assignUserId: number | null = null;
  assignStoreId: number | null = null;
  supportSubject = "";
  supportMessage = "";
  nav = [
    { id: "dashboard", label: "Resumen", icon: "◫" },
    { id: "stores", label: "Establecimientos", icon: "▦" },
    { id: "registration", label: "Registrar negocio", icon: "+" },
    { id: "customers", label: "Clientes", icon: "♙" },
    { id: "products", label: "Catálogo", icon: "▤" },
    { id: "sales", label: "Nueva venta", icon: "+" },
    { id: "accounts", label: "Cuentas y pagos", icon: "≡" },
    { id: "reports", label: "Reportes", icon: "▥" },
    { id: "help", label: "Ayuda y soporte", icon: "?" },
    { id: "settings", label: "Configuración", icon: "⚙" },
  ];
  async ngOnInit() {
    try {
      try {
        await this.api.get("/auth/csrf");
        this.user = await this.api.get("/auth/me");
        await this.load();
      } catch {
      } finally {
        this.initialized = true;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  isCustomer() {
    return (
      this.user?.role === "CUSTOMER" ||
      (this.user?.role === "STORE_ADMIN" &&
        this.storeId !== null &&
        !this.user.managedStoreIds?.includes(this.storeId))
    );
  }
  isPlatform() {
    return this.user?.role === "PLATFORM_ADMIN";
  }
  visibleNav() {
    if (this.isPlatform() || (this.storeId && !this.isCustomer()))
      return this.nav;
    return this.nav.filter(
      (item) =>
        item.id === "registration" ||
        item.id === "settings" ||
        (this.storeId && item.id === "accounts"),
    );
  }
  listedStores() {
    const registeredIds = new Set(this.registrations.map((store) => store.id));
    return [
      ...this.registrations,
      ...this.stores.filter((store) => !registeredIds.has(store.id)),
    ];
  }
  canEditStore(store: any) {
    return (
      (this.isPlatform() || this.user.managedStoreIds?.includes(store.id)) &&
      (store.active || !store.applicantId || store.reviewStatus === "APPROVED")
    );
  }
  store() {
    return this.stores.find((store) => store.id === this.storeId);
  }
  stats() {
    return this.dashboard?.currencies?.[this.currency];
  }
  accountCustomerName(accountId: number) {
    const customer = this.customers.find(
      (entry) => entry.account.id === accountId,
    )?.customer;
    return (
      [customer?.firstName, customer?.lastName]
        .filter(Boolean)
        .join(" ")
        .trim() || "Cliente sin nombre"
    );
  }
  title() {
    return this.nav.find((item) => item.id === this.page)?.label ?? "FiadoYa";
  }
  money(value: any, currency = this.currency) {
    return new Intl.NumberFormat("es-PE", {
      style: "currency",
      currency,
    }).format(Number(value ?? 0));
  }
  async authenticated(user: any) {
    try {
      this.user = user;
      this.page = this.isCustomer() ? "accounts" : "dashboard";
      await this.load();
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async load() {
    try {
      this.busy = true;
      try {
        [this.user, this.stores, this.registrations] = await Promise.all([
          this.api.get("/auth/me"),
          this.api.get("/stores"),
          this.api.get("/store-registrations"),
        ]);
        this.clock = await this.api.get("/clock");
        this.clockValue = this.clock.dateTime.slice(0, 16);
        if (!this.storeId || !this.stores.some((s) => s.id === this.storeId))
          this.storeId = this.stores[0]?.id ?? null;
        if (
          !this.storeId &&
          this.registrations.length &&
          ["accounts", "dashboard"].includes(this.page)
        )
          this.page = "stores";
        else if (
          !(this.page === "stores" && this.registrations.length) &&
          !this.visibleNav().some((item) => item.id === this.page)
        )
          this.page =
            this.storeId && !this.isCustomer() ? "dashboard" : "accounts";
        await this.loadStore();
      } catch (error: any) {
        this.showError(error);
      } finally {
        this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async loadStore() {
    const storeId = this.storeId;
    try {
      if (!storeId) {
        this.customers = [];
        this.products = [];
        this.dashboard = null;
        return;
      }
      this.busy = true;
      try {
        const customerView = this.isCustomer();
        const base = `/stores/${storeId}`;
        const [customers, products, dashboard] = await Promise.all([
          this.api.get(base + "/customers"),
          customerView ? [] : this.api.get(base + "/products"),
          customerView ? null : this.api.get(base + "/dashboard"),
        ]);
        if (this.storeId !== storeId || this.isCustomer() !== customerView)
          return;
        this.customers = customers;
        this.products = products;
        this.dashboard = dashboard;
      } catch (error: any) {
        if (this.storeId === storeId) this.showError(error);
      } finally {
        if (this.storeId === storeId) this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  switchStore() {
    this.editorType = "";
    this.reviewStore = null;
    this.historyStoreId = null;
    this.error = "";
    this.message = "";
    this.page = this.isCustomer() ? "accounts" : "dashboard";
    this.customers = [];
    this.products = [];
    this.dashboard = null;
    void this.loadStore();
  }
  async navigate(page: string) {
    try {
      this.page = page;
      this.editorType = "";
      this.reviewStore = null;
      this.historyStoreId = null;
      this.selectedClosure = null;
      this.error = "";
      this.message = "";
      this.query = "";
      this.mobileNav = false;
      try {
        if (page === "registration") {
          this.openEditor("registration");
          return;
        }
        if (page === "stores") {
          await this.load();
          return;
        }
        this.clock = await this.api.get("/clock");
        if (["dashboard", "reports"].includes(page)) await this.loadStore();
        if (page === "help") {
          [this.articles, this.tickets] = await Promise.all([
            this.api.get("/help"),
            this.api.get("/support"),
          ]);
        }
        if (page === "settings" && !this.isCustomer()) {
          this.limits = await this.api.get("/rate-limits");
          if (this.isPlatform()) this.users = await this.api.get("/users");
        }
        if (page === "reports" && this.storeId) {
          const storeId = this.storeId;
          this.audit = [];
          this.cycleStatus = null;
          const [audit, status] = await Promise.all([
            this.api.get(`/stores/${storeId}/audit`),
            this.api.get(`/stores/${storeId}/cycles`),
          ]);
          if (this.storeId === storeId && this.page === "reports") {
            this.audit = audit;
            this.cycleStatus = status;
          }
        }
      } catch (error: any) {
        this.showError(error);
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  cancelEditor() {
    if (this.page === "registration") {
      void this.navigate(this.isCustomer() ? "accounts" : "dashboard");
      return;
    }
    this.editorType = "";
  }
  filteredCustomers() {
    return this.customers.filter((entry) =>
      (
        entry.customer.firstName +
        " " +
        entry.customer.lastName +
        " " +
        entry.customer.documentNumber
      )
        .toLowerCase()
        .includes(this.query.toLowerCase()),
    );
  }
  filteredProducts() {
    return this.products.filter((product) =>
      (product.name + " " + product.code)
        .toLowerCase()
        .includes(this.query.toLowerCase()),
    );
  }
  openEditor(type: string, entry?: any) {
    this.editorType = type;
    this.error = "";
    this.message = "";
    this.editingId = entry?.id ?? entry?.customer?.id ?? null;
    if (["store", "registration", "correction"].includes(type)) {
      this.fields =
        type === "store" &&
        this.isPlatform() &&
        entry?.reviewStatus !== "PENDING"
          ? storeFields
          : storeFields.filter((field) => field.key !== "active");
      this.initial = entry ?? {
        name: "",
        businessType: "",
        address: "",
        phone: "",
        active: true,
      };
    }
    if (type === "product") {
      this.fields = productFields;
      this.initial = entry ?? {
        code: "",
        name: "",
        description: "",
        supplier: "",
        brand: "",
        unit: "unidad",
        imageUrl: "",
        cashPrice: null,
        creditPrice: null,
        currency: "PEN",
        mode: "BOTH",
        active: true,
      };
    }
    if (type === "customer") {
      this.fields = customerFields;
      this.initial = entry ? flattenCustomer(entry) : { ...defaultCustomer };
    }
    if (type === "article") {
      this.fields = [
        {
          key: "title",
          label: "Título",
          help: "Título de ayuda. Ejemplo: Registrar una compra. Obligatorio, hasta 150 caracteres.",
        },
        {
          key: "content",
          label: "Contenido",
          type: "textarea",
          help: "Instrucciones visibles a usuarios. Texto claro, ejemplo y restricciones; hasta 4000 caracteres.",
        },
      ];
      this.initial = entry;
    }
    if (type === "limit") {
      this.editingId = null;
      this.fields = [
        {
          key: "currency",
          label: "Moneda",
          options: [
            { value: "PEN", label: "PEN" },
            { value: "USD", label: "USD" },
          ],
          help: "Moneda afectada por el límite. Ejemplo: PEN. Seleccione soles o dólares.",
        },
        {
          key: "kind",
          label: "Concepto",
          options: [
            { value: "COMPENSATORY", label: "Compensatorio" },
            { value: "PENALTY", label: "Moratorio" },
          ],
          help: "Tipo de tasa limitada. Ejemplo: compensatoria. Se verifica al registrar nuevas compras.",
        },
        {
          key: "maxTeaPercent",
          label: "TEA máxima (%)",
          type: "number",
          min: 0,
          help: "Límite verificado como porcentaje anual efectivo. Ejemplo de formato: 10.0000000. No ingrese valores sin fuente.",
        },
        {
          key: "validFrom",
          label: "Vigente desde",
          type: "date",
          help: "Inicio de vigencia inclusivo. Formato fecha, ejemplo: 2026-01-01.",
        },
        {
          key: "validUntil",
          label: "Vigente hasta",
          type: "date",
          help: "Fin de vigencia inclusivo. Ejemplo: 2026-06-30. No puede preceder al inicio.",
        },
        {
          key: "source",
          label: "Fuente verificable",
          help: "Referencia oficial de la tasa y vigencia. Ejemplo: URL de publicación BCRP. Obligatoria, hasta 255 caracteres.",
        },
      ];
      this.initial = { currency: "PEN", kind: "COMPENSATORY" };
    }
  }
  async save(values: Record<string, any>) {
    try {
      this.busy = true;
      this.error = "";
      try {
        const onboarding = ["registration", "correction"].includes(
          this.editorType,
        );
        const creating = this.editorType === "registration";
        const path = onboarding
          ? "/store-registrations"
          : this.editorType === "store"
            ? "/stores"
            : this.editorType === "article"
              ? "/help"
              : this.editorType === "limit"
                ? "/rate-limits"
                : `/stores/${this.storeId}/${this.editorType === "customer" ? "customers" : "products"}`;
        const payload =
          this.editorType === "customer" ? customerPayload(values) : values;
        if (creating) {
          const store = await this.api.post(path, payload);
          this.storeId = store.id;
          this.page = "dashboard";
          this.message =
            "Establecimiento activo. Puedes operar mientras se revisa el alta.";
        } else if (this.editingId)
          await this.api.put(path + "/" + this.editingId, payload);
        else await this.api.post(path, payload);
        if (!creating)
          this.message = onboarding
            ? "Correcciones enviadas. El establecimiento sigue suspendido hasta la aprobación."
            : "Cambios guardados correctamente.";
        this.editorType = "";
        await this.load();
        if (this.page === "help" || this.page === "settings")
          await this.navigate(this.page);
      } catch (error: any) {
        if (error instanceof RangeError) this.error = error.message;
        else this.showError(error);
      } finally {
        this.busy = false;
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  openReview(store: any) {
    this.reviewStore = store;
    this.reviewStatus = "APPROVED";
    this.reviewReason = "";
    this.error = "";
    this.message = "";
  }
  async submitReview() {
    if (this.busy || !this.reviewStore) return;
    this.busy = true;
    this.error = "";
    try {
      await this.api.post(
        `/store-registrations/${this.reviewStore.id}/review`,
        {
          status: this.reviewStatus,
          revision: this.reviewStore.reviewRevision,
          reason: this.reviewReason,
        },
      );
      this.reviewStore = null;
      this.historyStoreId = null;
      this.message = "Decisión de revisión guardada.";
      await this.load();
    } catch (error: any) {
      this.showError(error);
    } finally {
      this.busy = false;
      this.changeDetector.markForCheck();
    }
  }
  async showReviewHistory(id: number) {
    this.historyStoreId = null;
    try {
      this.reviewHistory = await this.api.get(
        `/store-registrations/${id}/history`,
      );
      this.historyStoreId = id;
    } catch (error: any) {
      this.showError(error);
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async assign() {
    try {
      if (!this.assignUserId || !this.assignStoreId) return;
      try {
        await this.api.post(
          `/stores/${this.assignStoreId}/admins/${this.assignUserId}`,
          {},
        );
        this.message = "Administrador asignado al establecimiento.";
      } catch (error: any) {
        this.showError(error);
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async setClock() {
    try {
      try {
        this.clock = await this.api.post("/clock", {
          dateTime: this.clockValue + ":00",
        });
        await this.loadStore();
        this.message = "Fecha de demostración actualizada.";
      } catch (error: any) {
        this.showError(error);
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async closeCycles() {
    const storeId = this.storeId;
    if (!storeId || this.closingCycles) return;
    this.closingCycles = true;
    this.error = "";
    this.message = "";
    try {
      const { generated, status } = await this.api.post(
        `/stores/${storeId}/cycles/close`,
        {},
      );
      if (this.storeId !== storeId || this.page !== "reports") return;
      const previousIds = new Set(
        this.cycleStatus?.closures.map((entry: any) => entry.cycle.id),
      );
      const previousSelection = this.selectedClosure?.cycle.id;
      this.cycleStatus = status;
      if (generated) {
        this.message =
          generated === 1
            ? "Se generó 1 cierre."
            : `Se generaron ${generated} cierres.`;
        this.viewClosure(
          status.closures.find(
            (entry: any) => !previousIds.has(entry.cycle.id),
          ) ?? status.closures[0],
        );
      } else if (status.accountCount === 0) {
        this.message = "El establecimiento aún no tiene cuentas que cerrar.";
      } else {
        this.message = status.closures.length
          ? "No hay cierres pendientes. Puedes abrir los cierres guardados."
          : "Todavía no se ha alcanzado la fecha del primer corte.";
        if (status.closures.length)
          this.viewClosure(
            status.closures.find(
              (entry: any) => entry.cycle.id === previousSelection,
            ) ?? status.closures[0],
          );
      }
    } catch (error: any) {
      if (this.storeId === storeId && this.page === "reports")
        this.showError(error);
    } finally {
      this.closingCycles = false;
      this.changeDetector.markForCheck();
    }
  }
  viewClosure(entry: any) {
    this.selectedClosure = entry;
    this.closureObligations = entry
      ? JSON.parse(entry.cycle.snapshotJson).obligations
      : [];
  }
  async support() {
    try {
      try {
        await this.api.post("/support", {
          subject: this.supportSubject,
          message: this.supportMessage,
        });
        this.supportSubject = "";
        this.supportMessage = "";
        this.tickets = await this.api.get("/support");
        this.message = "Solicitud guardada para revisión del equipo.";
      } catch (error: any) {
        this.showError(error);
      }
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  async logout() {
    try {
      await this.api.post("/auth/logout", {});
      this.user = null;
      this.storeId = null;
      this.stores = [];
      this.registrations = [];
      this.editorType = "";
      this.reviewStore = null;
      this.historyStoreId = null;
      this.customers = [];
      this.products = [];
    } finally {
      this.changeDetector.markForCheck();
    }
  }
  showError(error: any) {
    this.error =
      error.error?.message ??
      "No se pudo completar la operación. Revisa la conexión e inténtalo de nuevo.";
  }
}

import {
  ChangeDetectorRef,
  Component,
  inject,
  input,
  OnChanges,
  output,
} from "@angular/core";
import { ApiService } from "../core/api.service";

interface LinkableAccount {
  id: number;
  email: string;
}

@Component({
  selector: "fy-customer-link",
  standalone: true,
  template: `
    @if (selectedEmail()) {
      <p>Cuenta seleccionada: {{ selectedEmail() }}</p>
      <button type="button" class="text-button" (click)="selected.emit(null)">
        Quitar vínculo
      </button>
    }
    <button
      type="button"
      class="secondary"
      [disabled]="busy"
      (click)="search()"
    >
      {{ busy ? "Buscando…" : "Buscar cuenta por correo" }}
    </button>
    @if (candidate) {
      <button type="button" class="text-button" (click)="selectCandidate()">
        Seleccionar {{ candidate.email }}
      </button>
    }
    @if (message) {
      <p role="status">{{ message }}</p>
    }
  `,
})
export class CustomerLinkComponent implements OnChanges {
  private api = inject(ApiService);
  private changeDetector = inject(ChangeDetectorRef);
  private searchVersion = 0;
  storeId = input.required<number>();
  email = input("");
  selectedEmail = input("");
  selected = output<LinkableAccount | null>();
  candidate: LinkableAccount | null = null;
  message = "";
  busy = false;

  ngOnChanges() {
    this.searchVersion++;
    this.candidate = null;
    this.message = "";
    this.busy = false;
  }

  async search() {
    const email = this.email().trim();
    this.candidate = null;
    if (!email) {
      this.message = "Ingresa el correo completo en la ficha del cliente.";
      return;
    }
    this.message = "";
    this.busy = true;
    const version = ++this.searchVersion;
    try {
      const account = await this.api.post<LinkableAccount>(
        `/stores/${this.storeId()}/customers/account-lookup`,
        { email },
      );
      if (version === this.searchVersion) this.candidate = account;
    } catch (error: any) {
      if (version === this.searchVersion)
        this.message =
          error.status === 400
            ? "Ingresa un correo electrónico válido."
            : (error.error?.message ?? "No se pudo buscar la cuenta.");
    } finally {
      if (version === this.searchVersion) this.busy = false;
      this.changeDetector.markForCheck();
    }
  }

  selectCandidate() {
    if (!this.candidate) return;
    this.selected.emit(this.candidate);
    this.candidate = null;
  }
}

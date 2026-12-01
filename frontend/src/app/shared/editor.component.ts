import { Component, input, output, effect } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { FieldComponent } from "./field.component";
import { CustomerLinkComponent } from "./customer-link.component";
export interface EditorField {
  key: string;
  label: string;
  help: string;
  type?: string;
  required?: boolean;
  options?: { value: string | number; label: string }[];
  min?: number;
  max?: number;
  step?: string;
  section?: string;
  visibleWhen?: (values: Record<string, any>) => boolean;
}
@Component({
  selector: "fy-editor",
  standalone: true,
  imports: [FormsModule, FieldComponent, CustomerLinkComponent],
  template: ` <form (ngSubmit)="submit()" class="editor">
    <div class="form-grid">
      @for (field of fields(); track field.key) {
        @if (!field.visibleWhen || field.visibleWhen(values)) {
          @if (field.section) {
            <h3 class="form-section">{{ field.section }}</h3>
          }
          <fy-field [label]="field.label" [help]="field.help">
            @if (field.type !== "customer-link") {
              <label class="sr-only" [for]="'edit-' + field.key">{{
                field.label
              }}</label>
            }
            @if (field.type === "customer-link") {
              @if (storeId(); as id) {
                <fy-customer-link
                  [storeId]="id"
                  [email]="values['email'] || ''"
                  [selectedEmail]="values['linkedAccountEmail'] || ''"
                  (selected)="
                    values['userId'] = $event?.id ?? null;
                    values['linkedAccountEmail'] = $event?.email ?? ''
                  "
                />
              }
            } @else if (field.options) {
              <select
                [id]="'edit-' + field.key"
                [name]="field.key"
                [(ngModel)]="values[field.key]"
                [required]="field.required ?? true"
              >
                @for (option of field.options; track option.value) {
                  <option [ngValue]="option.value">{{ option.label }}</option>
                }
              </select>
            } @else if (field.type === "checkbox") {
              <input
                [id]="'edit-' + field.key"
                [name]="field.key"
                type="checkbox"
                [(ngModel)]="values[field.key]"
              />
            } @else if (field.type === "textarea") {
              <textarea
                [id]="'edit-' + field.key"
                [name]="field.key"
                [(ngModel)]="values[field.key]"
                [required]="field.required ?? true"
                maxlength="4000"
              ></textarea>
            } @else {
              <input
                [id]="'edit-' + field.key"
                [name]="field.key"
                [type]="field.type ?? 'text'"
                [(ngModel)]="values[field.key]"
                [required]="field.required ?? true"
                [min]="field.min ?? 0"
                [max]="field.max ?? 999999999"
                [step]="field.step ?? 'any'"
                [attr.maxlength]="field.type === 'password' ? 72 : 250"
              />
            }
          </fy-field>
        }
      }
    </div>
    <div class="form-actions">
      <button type="button" class="secondary" (click)="cancel.emit()">
        Cancelar</button
      ><button type="submit" [disabled]="busy()">
        {{ busy() ? "Guardando…" : submitLabel() }}
      </button>
    </div>
  </form>`,
})
export class EditorComponent {
  fields = input.required<EditorField[]>();
  initial = input<Record<string, any>>({});
  storeId = input<number | null>(null);
  busy = input(false);
  submitLabel = input("Guardar");
  saved = output<Record<string, any>>();
  cancel = output();
  values: Record<string, any> = {};
  constructor() {
    effect(() => (this.values = { ...this.initial() }));
  }
  submit() {
    this.saved.emit({ ...this.values });
  }
}

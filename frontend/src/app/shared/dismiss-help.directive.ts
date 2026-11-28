import { Directive, ElementRef, HostListener, inject } from "@angular/core";

/** Keeps native details/summary keyboard behavior and dismisses transient help. */
@Directive({ selector: "details[fyDismissHelp]", standalone: true })
export class DismissHelpDirective {
  private element = inject<ElementRef<HTMLDetailsElement>>(ElementRef);

  @HostListener("toggle")
  @HostListener("window:resize")
  positionHelp() {
    const details = this.element.nativeElement;
    if (!details.open) return;
    const popup = details.querySelector("p");
    if (!popup) return;
    popup.style.transform = "";
    const bounds = popup.getBoundingClientRect();
    const viewport = details.ownerDocument.documentElement.clientWidth;
    const shift = bounds.left < 16 ? 16 - bounds.left : Math.min(0, viewport - 16 - bounds.right);
    if (shift) popup.style.transform = `translateX(${shift}px)`;
  }

  @HostListener("document:pointerdown", ["$event"])
  onOutsidePointer(event: PointerEvent) {
    const details = this.element.nativeElement;
    if (details.open && !event.composedPath().includes(details)) {
      details.open = false;
    }
  }

  @HostListener("focusout", ["$event"])
  onFocusOut(event: FocusEvent) {
    const details = this.element.nativeElement;
    if (event.relatedTarget && !details.contains(event.relatedTarget as Node)) {
      details.open = false;
    }
  }

  @HostListener("document:keydown.escape", ["$event"])
  onEscape(event: Event) {
    const details = this.element.nativeElement;
    if (!details.open) return;
    details.open = false;
    if (details.contains(details.ownerDocument.activeElement)) {
      details.querySelector("summary")?.focus();
      event.preventDefault();
    }
  }

  @HostListener("click", ["$event"])
  onSummaryClick(event: MouseEvent) {
    const details = this.element.nativeElement;
    const summary = details.querySelector("summary");
    if (!summary || !event.composedPath().includes(summary) || details.open)
      return;
    // Also covers keyboard activation, where no pointerdown event occurs.
    details.ownerDocument
      .querySelectorAll<HTMLDetailsElement>("details[fyDismissHelp][open]")
      .forEach((other) => {
        if (other !== details) other.open = false;
      });
  }
}

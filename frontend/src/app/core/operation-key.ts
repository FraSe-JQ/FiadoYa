/** Idempotency keys also work on HTTP LAN origins without crypto.randomUUID. */
export function createOperationKey(): string {
  if (typeof globalThis.crypto?.randomUUID === "function") {
    return globalThis.crypto.randomUUID();
  }
  if (typeof globalThis.crypto?.getRandomValues !== "function") {
    throw new Error(
      "El navegador no permite generar la clave de operación. Usa un navegador actualizado o accede mediante HTTPS.",
    );
  }
  const bytes = globalThis.crypto.getRandomValues(new Uint8Array(16));
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join(
    "",
  );
}

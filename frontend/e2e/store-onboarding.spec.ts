import { expect, test, Page } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parseEnv } from "node:util";

async function login(page: Page, email: string, password: string) {
  await page.getByLabel("Correo electrónico", { exact: true }).fill(email);
  await page.getByLabel("Contraseña", { exact: true }).fill(password);
  await page
    .getByRole("button", { name: "Iniciar sesión", exact: true })
    .click();
}

async function establishments(page: Page) {
  const nav = page.getByRole("navigation", { name: "Navegación principal" });
  const stores = nav.getByRole("button", { name: /Establecimientos/ });
  if (await stores.isVisible()) await stores.click();
  else {
    await nav.getByRole("button", { name: /Registrar negocio/ }).click();
    await page.getByRole("button", { name: "Ver mis solicitudes" }).click();
  }
  await expect(
    page.getByRole("heading", { name: "Establecimientos", exact: true }),
  ).toBeVisible();
}

test("alta inmediata y corrección de un comercio observado desde la misma sesión", async ({
  page,
  browser,
}) => {
  const environment = parseEnv(
    readFileSync(resolve(__dirname, "../../.env"), "utf8"),
  );
  const email = `alta-${randomUUID()}@fiadoya.test`;
  const password = randomUUID();
  const name = `Bodega ${randomUUID()}`;
  const reason = "Completa el número de la dirección.";
  await page.goto("/");
  await page.getByRole("button", { name: "Regístrate", exact: true }).click();
  await page
    .getByLabel("Nombre completo", { exact: true })
    .fill("Comerciante de prueba");
  await page.getByLabel("Correo electrónico", { exact: true }).fill(email);
  await page.getByLabel("Contraseña", { exact: true }).fill(password);
  await page
    .getByRole("button", { name: "Registrar usuario", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Tu espacio está listo" }),
  ).toBeVisible();
  const nav = page.getByRole("navigation", { name: "Navegación principal" });
  await expect(nav.getByRole("button")).toHaveCount(2);
  await nav.getByRole("button", { name: /Configuración/ }).click();
  await expect(page.getByRole("heading", { name: "Mi cuenta" })).toBeVisible();
  await expect(page.locator("main")).toContainText(email);
  await expect(
    page.getByRole("heading", { name: "Límites de tasas" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: /Registrar negocio/ }),
  ).toHaveCount(1);
  await page
    .getByRole("navigation", { name: "Navegación principal" })
    .getByRole("button", { name: /Registrar negocio/ })
    .click();
  await expect(
    page.getByRole("heading", { name: "Registrar establecimiento" }),
  ).toBeVisible();
  await page.getByLabel("Nombre del comercio", { exact: true }).fill(name);
  await page.getByLabel("Giro comercial", { exact: true }).fill("Bodega");
  await page.getByLabel("Dirección", { exact: true }).fill("Av. Lima");
  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Así va tu comercio" }),
  ).toBeVisible();
  await establishments(page);
  const ownerRow = page.getByRole("row").filter({ hasText: name });
  await expect(ownerRow.getByText("Pendiente", { exact: true })).toBeVisible();
  await expect(ownerRow.getByText("Activo", { exact: true })).toBeVisible();

  const platformContext = await browser.newContext({
    baseURL: new URL(page.url()).origin,
  });
  try {
    const platform = await platformContext.newPage();
    await platform.goto("/");
    await login(
      platform,
      environment.BOOTSTRAP_EMAIL,
      environment.BOOTSTRAP_PASSWORD,
    );
    await establishments(platform);
    const reviewRow = platform.getByRole("row").filter({ hasText: name });
    await reviewRow
      .getByRole("button", { name: "Revisar", exact: true })
      .click();
    await platform
      .getByLabel("Decisión", { exact: true })
      .selectOption("OBSERVED");
    await platform.getByLabel("Motivo", { exact: true }).fill(reason);
    await platform.getByRole("button", { name: "Guardar decisión" }).click();
    await expect(
      reviewRow.getByRole("cell", { name: /^Observado/ }),
    ).toBeVisible();

    await establishments(page);
    await expect(ownerRow.getByText(reason, { exact: true })).toBeVisible();
    await expect(
      ownerRow.getByText("Suspendido", { exact: true }),
    ).toBeVisible();
    await ownerRow.getByRole("button", { name: "Corregir y reenviar" }).click();
    await page.getByLabel("Dirección", { exact: true }).fill("Av. Lima 120");
    await page.getByRole("button", { name: "Enviar correcciones" }).click();
    await expect(
      ownerRow.getByText("Pendiente", { exact: true }),
    ).toBeVisible();
    await expect(
      ownerRow.getByText("Suspendido", { exact: true }),
    ).toBeVisible();

    await establishments(platform);
    await expect(
      reviewRow.getByText("Av. Lima 120", { exact: true }),
    ).toBeVisible();
    await reviewRow
      .getByRole("button", { name: "Revisar", exact: true })
      .click();
    await platform.getByRole("button", { name: "Guardar decisión" }).click();
    await expect(
      reviewRow.getByText("Aprobado", { exact: true }),
    ).toBeVisible();

    await establishments(page);
    await expect(ownerRow.getByText("Activo", { exact: true })).toBeVisible();
    await ownerRow.getByRole("button", { name: "Historial" }).click();
    await expect(
      page.getByRole("heading", { name: "Historial de revisión" }),
    ).toBeVisible();
    await expect(page.getByText(reason, { exact: true })).toBeVisible();
    await page
      .getByRole("navigation", { name: "Navegación principal" })
      .getByRole("button", { name: /Resumen/ })
      .click();
    await expect(
      page.getByRole("heading", { name: "Así va tu comercio" }),
    ).toBeVisible();

    const session = await (await page.request.get("/api/auth/me")).json();
    const { token } = await (
      await platform.request.get("/api/auth/csrf")
    ).json();
    const headers = { "X-XSRF-TOKEN": token };
    const customerStoreName = `Comercio asociado ${randomUUID()}`;
    const created = await platform.request.post("/api/stores", {
      headers,
      data: { name: customerStoreName, businessType: "Bodega", active: true },
    });
    expect(created.ok()).toBeTruthy();
    const customerStore = await created.json();
    const linked = await platform.request.post(
      `/api/stores/${customerStore.id}/customers`,
      {
        headers,
        data: {
          userId: session.id,
          documentType: "DNI",
          documentNumber: "77999999",
          firstName: "Cliente",
          lastName: "Vinculado",
          email,
          consent: true,
          active: true,
          terms: {
            currency: "PEN",
            creditLimit: 1000,
            maxMonths: 3,
            cutoffDay: 15,
            cutoffTime: "23:59",
            paymentDay: 25,
            compensatory: {
              percent: 24,
              type: "NOMINAL",
              periodDays: 360,
              capitalizationDays: 30,
            },
            penalty: {
              percent: 35,
              type: "EFFECTIVE",
              periodDays: 360,
              capitalizationDays: 0,
            },
          },
        },
      },
    );
    expect(linked.ok()).toBeTruthy();
    await establishments(page);
    const selector = page.locator("#store-switch");
    await expect(selector.getByRole("option")).toHaveText([
      name,
      customerStoreName,
    ]);
    await selector.selectOption({ label: customerStoreName });
    await expect(
      page.getByRole("heading", { name: "Cuenta corriente", exact: true }),
    ).toBeVisible();
    await expect(nav.getByRole("button")).toHaveCount(3);
    await expect(
      nav.getByRole("button", { name: /Cuentas y pagos/ }),
    ).toBeVisible();
    await expect(
      nav.getByRole("button", { name: /Registrar negocio/ }),
    ).toBeVisible();
    await selector.selectOption({ label: name });
    await expect(
      page.getByRole("heading", { name: "Así va tu comercio" }),
    ).toBeVisible();
    await expect(nav.getByRole("button", { name: /Catálogo/ })).toBeVisible();
    await expect(
      nav.getByRole("button", { name: /Nueva venta/ }),
    ).toBeVisible();
  } finally {
    await platformContext.close();
  }
});

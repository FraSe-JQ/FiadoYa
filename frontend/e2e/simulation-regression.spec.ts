import { test, expect } from "@playwright/test";

const schedule = {
  graceDays: 19,
  periodZero: "2026-12-25",
  tem: 0.02,
  total: 12.51,
  rows: [
    {
      number: 1,
      dueDate: "2027-01-25",
      opening: 12.15,
      interest: 0.24,
      principal: 6.02,
      amount: 6.26,
      closing: 6.13,
    },
    {
      number: 2,
      dueDate: "2027-02-25",
      opening: 6.13,
      interest: 0.12,
      principal: 6.13,
      amount: 6.25,
      closing: 0,
    },
  ],
};

test.beforeEach(async ({ page }) => {
  // Reproduce the missing browser API seen on insecure LAN origins.
  await page.addInitScript(() =>
    Object.defineProperty(crypto, "randomUUID", {
      value: undefined,
      configurable: true,
    }),
  );
  await page.route("**/api/**", async (route) => {
    const path = new URL(route.request().url()).pathname;
    let json: any = {};
    if (path.endsWith("/auth/me"))
      json = {
        id: 1,
        name: "Administrador de prueba",
        role: "STORE_ADMIN",
        managedStoreIds: [7],
      };
    else if (path === "/api/stores")
      json = [{ id: 7, name: "Comercio de prueba", active: true }];
    else if (path.endsWith("/clock"))
      json = { dateTime: "2026-12-06T10:00:00", demo: true };
    else if (path.endsWith("/customers"))
      json = [
        {
          customer: {
            active: true,
            firstName: "Cliente",
            lastName: "de prueba",
          },
          account: { id: 9, storeId: 7, currency: "PEN", used: 36 },
          terms: {
            creditLimit: 1500,
            maxMonths: 6,
            compensatory: { percent: 24, type: "NOMINAL", periodDays: 360 },
          },
        },
      ];
    else if (path.endsWith("/products"))
      json = [
        {
          id: 1,
          name: "Aceite de prueba",
          code: "AC-01",
          unit: "unidad",
          active: true,
          cashPrice: 12,
          currency: "PEN",
        },
      ];
    else if (path.endsWith("/sales/simulate")) json = schedule;
    await route.fulfill({ json });
  });
});

async function openSale(page: any) {
  await page.goto("/");
  await page.getByRole("button", { name: "Nueva venta", exact: true }).click();
  await page.getByLabel("Cliente", { exact: true }).selectOption({ index: 1 });
  await page.getByRole("button", { name: /Aceite de prueba/ }).click();
  await page.getByLabel("Número de cuotas", { exact: true }).fill("2");
}

for (const width of [1440, 390]) {
  test(`simula sin randomUUID y conserva la clave al reintentar (${width}px)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 1000 });
    if (width === 390) {
      await page.goto("/");
      // Use the desktop navigation to enter, then inspect the mobile surface.
      await page.setViewportSize({ width: 1440, height: 1000 });
    }
    await openSale(page);
    await page.setViewportSize({ width, height: 1000 });
    await page
      .getByRole("button", { name: "Simular financiamiento", exact: true })
      .click();
    await expect(
      page.getByRole("heading", {
        name: "Revisa el cronograma antes de confirmar",
      }),
    ).toBeVisible();
    await expect(page.getByRole("alert")).toHaveCount(0);
    await page.screenshot({ path: `../.local/simulation-regression-${width}.png`, fullPage: true });
    const keys: string[] = [];
    await page.route("**/api/stores/7/sales", async (route) => {
      keys.push(route.request().headers()["idempotency-key"]);
      await route.fulfill({
        status: 503,
        json: { message: "Servicio temporalmente no disponible" },
      });
    });
    const confirm = page.getByRole("button", {
      name: "Confirmar y registrar compra",
      exact: true,
    });
    await confirm.click();
    await expect(page.getByRole("alert")).toContainText(
      "Servicio temporalmente",
    );
    await confirm.click();
    await expect.poll(() => keys.length).toBe(2);
    expect(keys[0]).toMatch(/^[a-f0-9]{32}$/);
    expect(keys[1]).toBe(keys[0]);
  });
}

test("una simulación fallida elimina el cronograma y la confirmación anterior", async ({
  page,
}) => {
  await openSale(page);
  await page
    .getByRole("button", { name: "Simular financiamiento", exact: true })
    .click();
  await expect(
    page.getByRole("heading", {
      name: "Revisa el cronograma antes de confirmar",
    }),
  ).toBeVisible();
  await page.route("**/api/stores/7/sales/simulate", (route) =>
    route.fulfill({
      status: 400,
      json: { message: "Modalidad no permitida por el producto" },
    }),
  );
  await page
    .getByRole("button", { name: "Simular financiamiento", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText("Modalidad no permitida");
  await expect(
    page.getByRole("button", {
      name: "Confirmar y registrar compra",
      exact: true,
    }),
  ).toHaveCount(0);
});

test("descarta una respuesta si cambia la cantidad durante el cálculo", async ({
  page,
}) => {
  let release!: () => void;
  const pending = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/stores/7/sales/simulate", async (route) => {
    await pending;
    await route.fulfill({ json: schedule });
  });
  await openSale(page);
  const response = page.waitForResponse("**/api/stores/7/sales/simulate");
  await page
    .getByRole("button", { name: "Simular financiamiento", exact: true })
    .click();
  await page
    .getByLabel("Cantidad de Aceite de prueba", { exact: true })
    .fill("2");
  release();
  await response;
  await expect(
    page.getByRole("button", { name: "Simular financiamiento", exact: true }),
  ).toBeEnabled();
  await expect(
    page.getByRole("button", {
      name: "Confirmar y registrar compra",
      exact: true,
    }),
  ).toHaveCount(0);
});

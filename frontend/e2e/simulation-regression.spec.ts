import { test, expect } from "@playwright/test";

const schedule = {
  financed: 12,
  capitalized: 12.15,
  graceInterest: 0.15,
  graceDays: 19,
  purchaseDate: "2026-12-06",
  compensatoryRate: { percent: 2, type: "EFFECTIVE", periodDays: 30, capitalizationDays: 0 },
  effectiveGraceRate: 0.0125,
  tea: 0.26824179456,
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
    else if (path === "/api/store-registrations")
      json = [];
    else if (path.endsWith("/clock"))
      json = { dateTime: "2026-12-06T10:00:00", demo: true };
    else if (path.endsWith("/dashboard"))
      json = { activeCustomers: 1, currencies: { PEN: {
        capital: 36, interest: 0, penalty: 0, collected: 0, receivables: 36, overdue: 0,
        upcoming: [{ id: 21, accountId: 9, purchaseId: 5, dueDate: "2027-01-25", number: 1, amount: 36 }],
        projection: {},
      } } };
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

test("los próximos vencimientos identifican al cliente por su nombre", async ({ page }) => {
  await page.goto("/");
  const row = page.getByRole("row").filter({ hasText: "Compra #5" });
  await expect(row.getByText("Cliente de prueba", { exact: true })).toBeVisible();
});

test("reportes muestra el nombre del usuario y permite abrir cierres guardados", async ({ page }) => {
  const saved = {
    customerName: "Cliente de prueba", currency: "USD",
    cycle: { id: 3, cutoff: "2026-11-15T23:59:00", generatedAt: "2026-11-15T23:59:00",
      snapshotJson: JSON.stringify({ obligations: [
        { id: 7, purchaseId: 5, number: 1, dueDate: "2026-11-25", principal: 25, interest: 1, amount: 26, paid: false },
      ] }) },
  };
  const status = { accountCount: 1, nextCutoff: "2026-12-15T23:59:00", closures: [saved] };
  await page.route("**/stores/7/audit", (route) => route.fulfill({ json: [
    { id: 1, actorId: 123, actorName: "Comerciante de prueba", occurredAt: "2026-11-15T23:59:00", action: "PURCHASE", resource: "5" },
  ] }));
  await page.route("**/stores/7/cycles", (route) => route.fulfill({ json: status }));
  await page.route("**/stores/7/cycles/close", (route) => route.fulfill({ json: { generated: 0, status } }));
  await page.goto("/");
  await page.getByRole("button", { name: "Reportes", exact: true }).click();
  await expect(page.getByRole("cell", { name: "Comerciante de prueba" })).toBeVisible();
  const panel = page.locator("section").filter({ has: page.getByRole("heading", { name: "Cierres de cuenta" }) });
  await expect(panel.getByText(/Próximo corte.*15\/12\/2026/)).toBeVisible();
  await panel.getByRole("button", { name: "Generar cierres pendientes" }).click();
  await expect(page.getByText("No hay cierres pendientes. Puedes abrir los cierres guardados.")).toBeVisible();
  await expect(panel.getByLabel("Cierre guardado", { exact: true }).locator("option:checked")).toContainText("Cliente de prueba");
  await expect(panel.getByRole("cell", { name: "#5 / 1" })).toBeVisible();
  await expect(panel.getByRole("cell", { name: /26.00/ })).toBeVisible();
});

test("rendimiento muestra las fechas, el desembolso y los cobros de la compra", async ({ page }) => {
  await page.route("**/stores/7/audit", (route) => route.fulfill({json: []}));
  await page.route("**/stores/7/cycles", (route) => route.fulfill({json: {closures: []}}));
  await page.route("**/accounts/9", (route) => route.fulfill({json: {purchases: [{
    id: 5, purchasedAt: "2026-10-06T10:38:00", currency: "PEN", financed: 164,
    capitalized: 166.07, mode: "INSTALLMENTS", months: 3,
    cutoff: "2026-10-15T23:59:00", periodZero: "2026-10-25",
  }]}}));
  await page.route("**/purchases/5/yield", (route) => route.fulfill({json: {
    annualEffectiveYield: 0.268368745, periodEffectiveYield: 0.07463369239, termDays: 109, graceDays: 19,
    contractedReceipts: 172.76, contractedInterest: 8.76,
    cashFlows: [
      {date:"2026-10-06",elapsedDays:0,amount:-164},
      {date:"2026-11-25",elapsedDays:49,amount:57.59},
      {date:"2026-12-25",elapsedDays:79,amount:57.59},
      {date:"2027-01-25",elapsedDays:109,amount:57.58},
    ],
  }}));
  await page.goto("/");
  await page.getByRole("button", {name:"Reportes",exact:true}).click();
  const panel=page.locator("fy-yield");
  await panel.getByLabel("Cliente del reporte",{exact:true}).selectOption({index:1});
  await panel.getByLabel("Compra financiada",{exact:true}).selectOption({index:1});
  await expect(panel.getByText("Cliente de prueba · Compra #5")).toBeVisible();
  await expect(panel.getByText("109 días",{exact:true})).toBeVisible();
  await expect(panel.getByText("Rendimiento efectivo del plazo",{exact:true})).toBeVisible();
  await expect(panel.getByText("7.4633692 %",{exact:true})).toBeVisible();
  await expect(panel.getByText("19 días de gracia")).toBeVisible();
  await expect(panel.getByRole("cell",{name:"− S/ 164.00",exact:true})).toBeVisible();
  await expect(panel.getByRole("row").filter({hasText:"25/11/2026"}).getByRole("cell",{name:"49",exact:true})).toBeVisible();
  await expect(panel.getByRole("cell",{name:"+ S/ 57.58",exact:true})).toBeVisible();
  await page.setViewportSize({width:390,height:1000});
  const timeline=panel.getByRole("region",{name:"Línea de tiempo de flujos contractuales"});
  expect(await timeline.evaluate(el=>el.scrollWidth>el.clientWidth)).toBeTruthy();
});

test("cuenta corriente filtra las cuotas por compra y reinicia el filtro al cambiar de cuenta", async ({ page }) => {
  const customers = [9, 10].map((id) => ({
    customer: { firstName: "Cliente", lastName: String(id), active: true },
    account: { id, storeId: 7, currency: "PEN", used: 36 },
    terms: {
      creditLimit: 1500,
      compensatory: { percent: 12, type: "NOMINAL", periodDays: 360, capitalizationDays: 30 },
      penalty: { percent: 18, type: "EFFECTIVE", periodDays: 360 },
    },
  }));
  await page.route("**/stores/7/customers", (route) => route.fulfill({ json: customers }));
  await page.route(/\/accounts\/\d+\/quote$/, (route) => route.fulfill({ json: {
    total: 37.56, penalty: 1.11, interest: 0.45, principal: 36,
    obligations: [{
      obligation: { id: 4, purchaseId: 1, number: 1, dueDate: "2026-10-25", principal: 36, interest: 0.45, amount: 36.45 },
      lateDays: 36, penalty: 1.11, total: 37.56,
      penaltyRate: { percent: 35, type: "EFFECTIVE", periodDays: 360 },
      effectivePenaltyRate: 1.35 ** (36 / 360) - 1,
    }],
  } }));
  await page.route(/\/accounts\/\d+$/, (route) => {
    const accountId = Number(route.request().url().split("/").at(-1));
    const purchases = (accountId === 9 ? [1, 2] : [3]).map((id) => ({
      id, purchasedAt: "2026-12-06T10:00:00", mode: "INSTALLMENTS", months: 1, capitalized: 12,
      periodZero: "2026-12-25", financed: 12,
    }));
    return route.fulfill({ json: {
      ...customers.find((entry) => entry.account.id === accountId),
      purchases, payments: [], cycles: [], available: 1464, interest: 1, penalty: 0,
      currentTem: 0.01, accruedInterest: 0.25, futureInterest: 0.75, projectedDebt: 37, futureDebt: 37,
      purchaseBalances: purchases.map(({ id }) => ({
        purchaseId: id, remainingCapital: 12, graceDays: 19, amortizationDays: 30,
        terms: {
          compensatory: { percent: id === 1 ? 24 : 36, type: "NOMINAL", periodDays: 360, capitalizationDays: 30 },
          penalty: { percent: 35, type: "EFFECTIVE", periodDays: 360 },
        },
        tem: id === 1 ? 0.02 : 0.03, total: 12, accruedGrace: 0,
        scheduledInterest: 1, accruedInterest: 0.25, paidCount: id === 2 ? 1 : 0,
      })),
      obligations: purchases.map(({ id }) => ({
        id, purchaseId: id, number: 1, dueDate: "2027-01-25", opening: 12,
        principal: 12, interest: 0, amount: 12, closing: 0, paid: id === 2,
      })),
    }});
  });
  await page.goto("/");
  await page.getByRole("button", { name: "Cuentas y pagos" }).click();
  const section = page.locator("section").filter({ has: page.getByRole("heading", { name: "Obligaciones y cronogramas" }) });
  const selector = section.getByLabel("Cronograma por compra", { exact: true });
  const rows = section.locator("tbody tr");
  await expect(rows).toHaveCount(2);
  await expect(page.getByText("12 % nominal a 360 días · Capitalización cada 30 días")).toBeVisible();
  await expect(page.getByText("Compensatorio devengado pendiente")).toBeVisible();
  await expect(page.getByText("Compensatorio futuro", { exact: true })).toBeVisible();
  const due = page.locator(".account-due").first();
  await due.locator("summary").click();
  await expect(due.getByText("35 % efectiva a 360 días")).toBeVisible();
  await expect(due.getByText("Tasa efectiva aplicada al atraso")).toBeVisible();
  await expect(due.getByText("36 días comerciales", { exact: true })).toBeVisible();
  await expect(due.getByText("Importe de la mora", { exact: true })).toBeVisible();
  await expect(due.getByText("S/ 1.11", { exact: true })).toBeVisible();
  await expect(due).toContainText("S/ 36.45");
  await selector.selectOption({ index: 2 });
  await expect(rows).toHaveCount(1);
  await expect(rows.first()).toContainText("#2 / 1");
  await expect(rows.first()).toContainText("Pagada");
  await expect(section.getByText("36 % nominal a 360 días · Capitalización cada 30 días")).toBeVisible();
  await expect(section.getByRole("img", { name: /Evolución programada/ })).toBeVisible();
  await selector.selectOption({ label: "Todas las compras" });
  await expect(rows).toHaveCount(2);
  await selector.selectOption({ index: 1 });
  await page.getByLabel("Cuenta del cliente", { exact: true }).selectOption({ label: "Cliente 10 · PEN" });
  await expect(selector.locator("option:checked")).toHaveText("Todas las compras");
  await expect(rows.first()).toContainText("#3 / 1");
});

test("la revisión abre el cronograma y permite consultar las barras de cada cuota", async ({ page }) => {
  await openSale(page);
  await page.getByRole("button", { name: "Simular financiamiento" }).click();
  const review = page.locator(".schedule-panel");
  const details = review.locator("details");
  await expect(details).toHaveCount(5);
  await expect(details.nth(3)).toHaveAttribute("open", "");
  await expect(details.nth(4)).not.toHaveAttribute("open", "");
  for (const label of ["Datos de la operación", "Períodos y fechas", "Detalle del cálculo financiero"]) {
    const section = details.filter({ hasText: label });
    await expect(section).not.toHaveAttribute("open", "");
    await section.locator("summary").click();
    await expect(section).toHaveAttribute("open", "");
  }
  await expect(review.getByText("06/12/2026", { exact: true }).first()).toBeVisible();
  await expect(review.getByText("Tasa efectiva durante la gracia", { exact: true })).toBeVisible();
  await expect(review.getByRole("cell", { name: "0 · Gracia", exact: true })).toBeVisible();
  await expect(review.getByRole("button", { name: "Confirmar y registrar compra" })).toBeVisible();
  await details.nth(4).getByText("Comportamiento de las cuotas", { exact: true }).click();
  const chart = details.nth(4).locator(".payment-chart");
  await expect(chart.getByRole("listitem")).toHaveCount(2);
  await expect(chart.getByRole("listitem").first()).toContainText("S/ 6.02");
  await expect(chart.getByRole("listitem").first()).toContainText("S/ 0.24");
  await expect(chart.getByRole("listitem").first()).toContainText("S/ 6.26");
  const interestWidths = await chart.locator(".payment-chart-interest")
    .evaluateAll((bars) => bars.map((bar) => bar.getBoundingClientRect().width));
  expect(interestWidths[0]).toBeGreaterThan(interestWidths[1]);
  await page.setViewportSize({ width: 390, height: 1000 });
  await expect(review).toBeVisible();
  expect(await review.evaluate((panel) => panel.scrollWidth <= panel.clientWidth + 1)).toBeTruthy();
  await chart.screenshot({ path: "../.local/payment-chart-mobile.png" });
});

test("el pago único presenta su vencimiento y el interés sin una fila de gracia separada", async ({ page }) => {
  await openSale(page);
  await page.route("**/sales/simulate", (route) => route.fulfill({ json: {
    ...schedule, capitalized: 12, graceInterest: 0, total: 12.15,
    rows: [{ number: 1, dueDate: "2026-12-25", opening: 12, interest: 0.15, principal: 12, amount: 12.15, closing: 0 }],
  }}));
  await page.locator("#sale-mode").selectOption("MONTH_END");
  await page.getByRole("button", { name: "Simular financiamiento" }).click();
  const review = page.locator(".schedule-panel");
  await expect(review.getByRole("cell", { name: "0 · Gracia", exact: true })).toHaveCount(0);
  await expect(review.getByRole("cell", { name: "25/12/2026", exact: true })).toBeVisible();
  await review.getByText("Detalle del cálculo financiero", { exact: true }).click();
  await expect(review.getByRole("heading", { name: "Cálculo del pago único" })).toBeVisible();
});

test("la cantidad cambia en unidades y conserva los decimales escritos", async ({ page }) => {
  await openSale(page);
  const quantity = page.getByLabel("Cantidad de Aceite de prueba", { exact: true });
  const plus = page.getByRole("button", { name: "Sumar una unidad de Aceite de prueba" });
  const minus = page.getByRole("button", { name: "Restar una unidad de Aceite de prueba" });
  const simulate = page.getByRole("button", { name: "Simular financiamiento", exact: true });
  await expect(quantity).toHaveValue("1");
  await expect(minus).toBeDisabled();
  await plus.click();
  await expect(quantity).toHaveValue("2");
  await quantity.fill("1.003");
  await plus.click();
  await expect(quantity).toHaveValue("2.003");
  await quantity.press("ArrowDown");
  await expect(quantity).toHaveValue("1.003");
  await minus.click();
  await expect(quantity).toHaveValue("0.003");
  await expect(minus).toBeDisabled();
  await quantity.fill("100000");
  await expect(plus).toBeDisabled();
  await quantity.fill("1.0001");
  await simulate.click();
  await expect(page.getByRole("alert")).toContainText("hasta tres decimales");
  await quantity.fill("1.375");
  const request = page.waitForRequest("**/sales/simulate");
  await simulate.click();
  expect((await request).postDataJSON().items).toEqual([{ productId: 1, quantity: 1.375 }]);
  await expect(page.getByRole("heading", { name: "Revisa el cronograma antes de confirmar" })).toBeVisible();
  await plus.click();
  await expect(page.getByRole("heading", { name: "Revisa el cronograma antes de confirmar" })).toHaveCount(0);
});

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

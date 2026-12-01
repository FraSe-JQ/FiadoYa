import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parseEnv } from "node:util";

test("crea y edita tasas de crédito con períodos comerciales personalizados", async ({
  page,
}) => {
  const env = parseEnv(readFileSync(resolve(__dirname, "../../.env"), "utf8"));
  await page.goto("/");
  await page
    .getByLabel("Correo electrónico", { exact: true })
    .fill(env.BOOTSTRAP_EMAIL);
  await page
    .getByLabel("Contraseña", { exact: true })
    .fill(env.BOOTSTRAP_PASSWORD);
  await page
    .getByRole("button", { name: "Iniciar sesión", exact: true })
    .click();
  const nav = page.getByRole("navigation", { name: "Navegación principal" });
  await nav.getByRole("button", { name: /Clientes/ }).waitFor();
  const { token } = await (await page.request.get("/api/auth/csrf")).json();
  const name = `Prueba de tasas ${randomUUID()}`;
  const created = await page.request.post("/api/stores", {
    headers: { "X-XSRF-TOKEN": token },
    data: { name, businessType: "Bodega", active: true },
  });
  expect(created.ok()).toBeTruthy();
  const store = await created.json();
  await nav.getByRole("button", { name: /Establecimientos/ }).click();
  await page.locator("#store-switch").selectOption({ label: name });
  await nav.getByRole("button", { name: /Clientes/ }).click();
  await page.getByRole("button", { name: /Registrar cliente/ }).click();
  const field = (key: string) => page.locator("#edit-" + key);
  await field("documentNumber").fill("73739301");
  await field("firstName").fill("Rosa");
  await field("lastName").fill("Pérez");
  const save = page.getByRole("button", { name: "Guardar", exact: true });
  const options = [
    "15 días",
    "30 días",
    "60 días",
    "90 días",
    "180 días",
    "360 días",
    "Otros: ___ días",
  ];
  await expect(field("compensatoryPeriod").locator("option")).toHaveText(
    options,
  );
  await expect(
    field("compensatoryCapitalization").locator("option"),
  ).toHaveText(options);
  await expect(
    field("compensatoryCapitalization").locator("option:checked"),
  ).toHaveText("30 días");
  await expect(field("penaltyCapitalization")).toHaveCount(0);
  await field("compensatoryCapitalization").selectOption({ label: options[6] });
  for (const invalid of ["0", "361", "7.5"]) {
    await field("compensatoryCapitalizationOther").fill(invalid);
    await save.click();
    await expect(page.getByRole("alert")).toContainText(
      "La capitalización compensatoria debe expresarse en días enteros entre 1 y 360",
    );
  }
  await field("compensatoryCapitalizationOther").fill("7");
  await field("penaltyPeriod").selectOption({ label: options[6] });
  await field("penaltyPeriodOther").fill("361");
  await save.click();
  await expect(page.getByRole("alert")).toContainText(
    "La periodicidad moratoria debe expresarse en días enteros entre 1 y 360",
  );
  await field("penaltyPeriodOther").fill("17");
  await save.click();
  await expect(
    page.getByRole("heading", { name: "Clientes", exact: true }),
  ).toBeVisible();

  const customerPath = `/api/stores/${store.id}/customers`;
  const readCustomer = async () =>
    (await (await page.request.get(customerPath)).json())[0];
  const initial = await readCustomer();
  expect(initial.terms.compensatory).toMatchObject({
    type: "NOMINAL",
    periodDays: 360,
    capitalizationDays: 7,
  });
  expect(initial.terms.penalty).toMatchObject({
    type: "EFFECTIVE",
    periodDays: 17,
    capitalizationDays: 0,
  });
  await page.getByRole("button", { name: "Editar condiciones" }).click();
  await expect(field("compensatoryCapitalizationOther")).toHaveValue("7");
  await expect(field("penaltyPeriodOther")).toHaveValue("17");
  await field("compensatoryType").selectOption({ label: "EFFECTIVE" });
  await expect(field("compensatoryCapitalization")).toHaveCount(0);
  await expect(field("compensatoryCapitalizationOther")).toHaveCount(0);
  await field("penaltyType").selectOption({ label: "NOMINAL" });
  await expect(field("penaltyCapitalization")).toBeVisible();
  await field("penaltyCapitalization").selectOption({ label: "30 días" });
  await save.click();
  await expect(page.getByRole("alert")).toContainText(
    "La capitalización moratoria debe ser menor o igual a su periodicidad",
  );
  await field("penaltyCapitalization").selectOption({ label: options[6] });
  await field("penaltyCapitalizationOther").fill("7");
  await save.click();
  await expect(
    page.getByRole("heading", { name: "Clientes", exact: true }),
  ).toBeVisible();
  const edited = await readCustomer();
  expect(edited.customer.id).toBe(initial.customer.id);
  expect(edited.terms.compensatory).toMatchObject({
    type: "EFFECTIVE",
    periodDays: 360,
    capitalizationDays: 0,
  });
  expect(edited.terms.penalty).toMatchObject({
    type: "NOMINAL",
    periodDays: 17,
    capitalizationDays: 7,
  });

  const invalidApiEdit = await page.request.put(
    `${customerPath}/${initial.customer.id}`,
    {
      headers: { "X-XSRF-TOKEN": token },
      data: {
        ...edited.customer,
        terms: {
          ...edited.terms,
          penalty: { ...edited.terms.penalty, capitalizationDays: 7.5 },
        },
      },
    },
  );
  expect(invalidApiEdit.status()).toBe(400);
  expect((await readCustomer()).terms.penalty.capitalizationDays).toBe(7);
});

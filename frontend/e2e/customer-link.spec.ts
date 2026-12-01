import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("vincula una ficha por correo al crearla y conserva la selección al editarla", async ({
  page,
}) => {
  const merchantEmail = `comerciante-${randomUUID()}@fiadoya.test`;
  const customerEmail = `cliente-${randomUUID()}@fiadoya.test`;
  const password = randomUUID();
  const { token } = await (await page.request.get("/api/auth/csrf")).json();
  const headers = { "X-XSRF-TOKEN": token };
  for (const email of [merchantEmail, customerEmail]) {
    const response = await page.request.post("/api/auth/register", {
      headers,
      data: { email, password, name: "Usuario de prueba" },
    });
    expect(response.ok()).toBeTruthy();
  }
  const login = await page.request.post("/api/auth/login", {
    headers,
    data: { email: merchantEmail, password },
  });
  expect(login.ok()).toBeTruthy();
  const business = await page.request.post("/api/store-registrations", {
    headers,
    data: { name: `Comercio ${randomUUID()}`, businessType: "Bodega" },
  });
  expect(business.ok()).toBeTruthy();
  const { id } = await business.json();
  await page.goto("/");
  await page.getByRole("button", { name: /Clientes/ }).click();
  await page.getByRole("button", { name: "Registrar cliente" }).click();
  await expect(page.getByLabel("ID de usuario vinculado")).toHaveCount(0);
  await page.locator("#edit-documentNumber").fill("74849251");
  await page.locator("#edit-firstName").fill("Rosa");
  await page.locator("#edit-lastName").fill("Pérez");
  const email = page.getByLabel("Correo electrónico", { exact: true });
  const search = page.getByRole("button", { name: "Buscar cuenta por correo" });
  const save = page.getByRole("button", { name: "Guardar", exact: true });
  const link = page.locator("fy-customer-link");
  await email.fill("no-existe@fiadoya.test");
  await search.click();
  await expect(link.getByRole("status")).toHaveText(
    "No existe una cuenta activa con ese correo",
  );
  await email.fill(customerEmail);
  await search.click();
  await link
    .getByRole("button", { name: `Seleccionar ${customerEmail}` })
    .click();
  await save.click();
  await expect(page.getByRole("alert")).toContainText(
    "Registra el consentimiento",
  );
  await page.getByLabel("Consentimiento registrado", { exact: true }).check();
  await email.fill(merchantEmail);
  await save.click();
  await expect(page.getByRole("alert")).toContainText(
    "El correo de la ficha no coincide",
  );
  await email.fill(customerEmail);
  await save.click();
  await page.getByRole("button", { name: "Editar condiciones" }).click();
  await expect(link).toContainText(customerEmail);
  await link.getByRole("button", { name: "Quitar vínculo" }).click();
  await search.click();
  await link
    .getByRole("button", { name: `Seleccionar ${customerEmail}` })
    .click();
  await save.click();
  await expect(
    page.getByRole("heading", { name: "Clientes", exact: true }),
  ).toBeVisible();
  const customers = await page.request.get(`/api/stores/${id}/customers`);
  expect(customers.ok()).toBeTruthy();
  const [saved] = await customers.json();
  expect(saved.customer).toMatchObject({ email: customerEmail, consent: true });
  expect(saved.customer.userId).toEqual(expect.any(Number));
});

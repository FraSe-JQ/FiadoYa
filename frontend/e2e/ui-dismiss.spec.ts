import { test, expect } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const credentials = JSON.parse(
  fs.readFileSync(
    path.resolve(__dirname, "../../.local/demo-credentials.json"),
    "utf8",
  ),
);

test.beforeEach(async ({ page }) => {
  const admin = credentials.find(
    (entry: any) => entry.email === "bodega@fiadoya.test",
  );
  await page.goto("/");
  await page
    .getByLabel("Correo electrónico", { exact: true })
    .fill(admin.email);
  await page.getByLabel("Contraseña", { exact: true }).fill(admin.password);
  await page
    .getByRole("button", { name: "Iniciar sesión", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Salir", exact: true }),
  ).toBeVisible();
});

for (const width of [1440, 390]) {
  test(`ayudas: fuera, dentro, otra ayuda, Escape y Tab (${width}px)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 1000 });
    const help = page.getByLabel("Ayuda: establecimiento activo", {
      exact: true,
    });
    const details = page.locator("#store-help");
    await help.click();
    await expect(details).toHaveAttribute("open", "");
    await details.locator("p").click();
    await expect(details).toHaveAttribute("open", "");
    await page.locator(".demo-banner").click({ position: { x: 330, y: 15 } });
    await expect(details).not.toHaveAttribute("open", "");
    await help.focus();
    await page.keyboard.press("Enter");
    await expect(details).toHaveAttribute("open", "");
    await page.keyboard.press("Escape");
    await expect(details).not.toHaveAttribute("open", "");
    await expect(help).toBeFocused();
    await page.keyboard.press("Enter");
    await page.keyboard.press("Tab");
    await expect(details).not.toHaveAttribute("open", "");
    if (width === 390)
      await page
        .getByRole("button", { name: "Abrir navegación", exact: true })
        .click();
    await page
      .getByRole("button", { name: "Nueva venta", exact: true })
      .click();
    const customerHelp = page.getByLabel("Ayuda: Cliente", { exact: true });
    const searchHelp = page.getByLabel("Ayuda: Buscar en catálogo", {
      exact: true,
    });
    const customerDetails = customerHelp.locator("..");
    await customerHelp.click();
    await expect(customerDetails).toHaveAttribute("open", "");
    await help.click();
    await expect(customerDetails).not.toHaveAttribute("open", "");
    await expect(details).toHaveAttribute("open", "");
    await searchHelp.click();
    await expect(details).not.toHaveAttribute("open", "");
    await expect(customerDetails).not.toHaveAttribute("open", "");
    await expect(searchHelp.locator("..")).toHaveAttribute("open", "");
    await expect.poll(async () => searchHelp.locator("..").locator("p").evaluate(element => {
      const bounds = element.getBoundingClientRect();
      return bounds.left >= 15 && bounds.right <= document.documentElement.clientWidth - 15;
    })).toBe(true);
    await page.screenshot({
      path: `../.local/ui-dismiss-help-${width}.png`,
      fullPage: true,
    });
    await page.keyboard.press("Escape");
    await expect(searchHelp.locator("..")).not.toHaveAttribute("open", "");
    await expect(searchHelp).toBeFocused();
  });
}

test("menú móvil: toque exterior, Escape, botón y navegación", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 1000 });
  const sidebar = page.locator("#main-navigation");
  const toggle = page.locator(".mobile-toggle");
  await expect(sidebar).toBeHidden();
  await toggle.tap();
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(sidebar).toBeVisible();
  await sidebar.locator(".sidebar-caption").tap();
  await expect(sidebar).toBeVisible();
  await page.locator(".demo-banner").tap({ position: { x: 330, y: 15 } });
  await expect(sidebar).toBeHidden();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await toggle.tap();
  await page.keyboard.press("Escape");
  await expect(sidebar).toBeHidden();
  await expect(toggle).toBeFocused();
  await toggle.tap();
  await toggle.tap();
  await expect(sidebar).toBeHidden();
  await toggle.tap();
  await page.screenshot({
    path: "../.local/ui-dismiss-menu-mobile.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Nueva venta", exact: true }).tap();
  await expect(sidebar).toBeHidden();
  await expect(
    page.getByRole("heading", { name: "Nueva venta a crédito", exact: true }),
  ).toBeVisible();
});

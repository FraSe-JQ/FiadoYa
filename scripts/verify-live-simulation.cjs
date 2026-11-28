/* Read-only financial verification against the running application. */
const { chromium, expect } = require('../frontend/node_modules/@playwright/test');
const fs = require('fs');
const path = require('path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const base = process.env.FIADOYA_URL || 'http://localhost:4200';

(async () => {
  const credentials = JSON.parse(fs.readFileSync(path.join(root, '.local/demo-credentials.json'), 'utf8'));
  const account = credentials.find(row => row.email === 'bodega@fiadoya.test');
  assert(account, 'Faltan las credenciales locales de demostración');
  const browser = await chromium.launch({ headless: true });
  const checks = [];
  try {
    for (const fallback of [false, true]) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
      if (fallback) await context.addInitScript(() => Object.defineProperty(crypto, 'randomUUID', { value: undefined, configurable: true }));
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(base);
      await page.getByLabel('Correo electrónico', { exact: true }).fill(account.email);
      await page.getByLabel('Contraseña', { exact: true }).fill(account.password);
      await page.getByRole('button', { name: 'Iniciar sesión', exact: true }).click();
      await expect(page.getByRole('button', { name: 'Nueva venta', exact: true })).toBeVisible();
      const read = async endpoint => {
        const response = await context.request.get(base + '/api' + endpoint);
        assert.equal(response.status(), 200, endpoint);
        return response.json();
      };
      const stores = await read('/stores');
      const store = stores.find(row => row.name === 'Bodega El Vecino');
      assert(store, 'No se encontró el comercio de demostración');
      const customers = await read(`/stores/${store.id}/customers`);
      const customer = customers.find(row => row.customer.firstName.includes('María'));
      assert(customer, 'No se encontró la cuenta de María');
      const endpoint = `/stores/${store.id}/accounts/${customer.account.id}`;
      const before = await read(endpoint);
      await page.getByRole('button', { name: 'Nueva venta', exact: true }).click();
      await page.getByLabel('Cliente', { exact: true }).selectOption({ label: `${customer.customer.firstName} ${customer.customer.lastName} · PEN` });
      await page.getByRole('button', { name: /Aceite vegetal/ }).click();
      await page.getByLabel('Número de cuotas', { exact: true }).fill('2');
      const responsePromise = page.waitForResponse(response => response.url().endsWith(`/stores/${store.id}/sales/simulate`));
      await page.getByRole('button', { name: 'Simular financiamiento', exact: true }).click();
      const response = await responsePromise;
      assert.equal(response.status(), 200);
      const simulation = await response.json();
      await expect(page.getByRole('heading', { name: 'Revisa el cronograma antes de confirmar' })).toBeVisible();
      await expect(page.getByRole('alert')).toHaveCount(0);
      await expect(page.getByRole('button', { name: 'Confirmar y registrar compra', exact: true })).toBeEnabled();
      assert.equal(simulation.rows.length, 2);
      assert.equal(Number(simulation.financed), 12);
      assert.equal(Number(simulation.rows.at(-1).closing), 0);
      await page.screenshot({ path: path.join(root, `docs/evidencias/simulacion-corregida-${fallback ? 'sin-randomUUID' : 'normal'}.png`), fullPage: true });
      await page.getByRole('button', { name: 'Cuentas y pagos', exact: true }).click();
      await page.getByLabel('Cuenta del cliente', { exact: true }).selectOption({ label: `${customer.customer.firstName} ${customer.customer.lastName} · PEN` });
      await expect(page.getByRole('heading', { name: `${customer.customer.firstName} ${customer.customer.lastName}`, exact: true })).toBeVisible();
      await expect(page.getByText('Actualizando cuenta…', { exact: true })).toHaveCount(0);
      await expect(page.getByRole('alert')).toHaveCount(0);
      const after = await read(endpoint);
      assert.equal(after.purchases.length, before.purchases.length);
      assert.equal(after.payments.length, before.payments.length);
      assert.equal(Number(after.account.used), Number(before.account.used));
      assert.deepEqual(errors, []);
      checks.push({ modo: fallback ? 'sin crypto.randomUUID' : 'normal', estado_http: response.status(), simulacion: simulation, compras_antes: before.purchases.length, compras_despues: after.purchases.length, pagos_antes: before.payments.length, pagos_despues: after.payments.length, capital_antes: before.account.used, capital_despues: after.account.used, carga_cuenta_sin_error: true, errores_javascript: errors });
      await context.close();
    }
    fs.writeFileSync(path.join(root, 'docs/evidencias/simulacion-corregida-verificacion.json'), JSON.stringify({ fecha: '2026-11-28', entorno: base, api_real: true, compras_ni_pagos_registrados: true, checks }, null, 2));
    console.log(JSON.stringify({ resultado: 'correcto', verificaciones: checks.map(check => ({ modo: check.modo, http: check.estado_http, capital: check.simulacion.financed, total: check.simulacion.total })), datos_financieros_sin_cambios: true }));
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });

import { test, expect } from "@playwright/test";

test.describe("LIMS — Fluxo Ponta a Ponta de Fiscalização Pós-Mercado", () => {
  test("deve exibir a tela de login com conformidade regulatória", async ({ page }) => {
    await page.goto("/login");
    await expect(page).toHaveTitle(/LIMS/i);
    await expect(page.locator("text=Assinatura eletrônica")).toBeVisible();
    await expect(page.locator("text=Trilha de auditoria")).toBeVisible();
    await expect(page.locator("text=Rastreabilidade ponta a ponta")).toBeVisible();
  });

  test("deve permitir navegação para a rota de verificação pública de laudo", async ({ page }) => {
    await page.goto("/public/verify");
    await expect(page.locator("text=Verificação Pública")).toBeVisible();
  });
});

test.describe("Regressão da verificação pública", () => {
  test("consulta inexistente no backend real não confirma integridade", async ({ page }) => {
    await page.goto("/public/verify");
    await page.getByLabel("Token ou hash SHA-256").fill("pz-inexistente-" + crypto.randomUUID());
    const response = page.waitForResponse(r => r.url().includes("/api/v1/public/reports/verify/"));
    await page.getByRole("button", { name: "Verificar", exact: true }).click();
    expect((await response).status()).toBe(404);
    await expect(page.getByRole("alert")).toHaveText("Laudo não localizado.");
    await expect(page.getByText("Integridade confirmada pelo serviço.")).toHaveCount(0);
  });

  test("apresenta aviso de versão substituída com resposta simulada", async ({ page }) => {
    await page.route("**/api/v1/public/reports/verify/*", route => route.fulfill({
      json: { is_valid: true, report_number: "TESTE-001", version: 1,
        is_latest: false, latest_report_number: "TESTE-002" },
    }));
    await page.goto("/public/verify");
    await page.getByLabel("Token ou hash SHA-256").fill("token-simulado");
    await page.getByRole("button", { name: "Verificar", exact: true }).click();
    await expect(page.getByRole("status")).toContainText("Versão substituída");
    await expect(page.getByRole("status")).toContainText("TESTE-002");
  });

  test("não confirma integridade quando serviço informa falha", async ({ page }) => {
    await page.route("**/api/v1/public/reports/verify/*", route => route.fulfill({
      json: { is_valid: false, report_number: "TESTE-003", version: 1, is_latest: true },
    }));
    await page.goto("/public/verify");
    await page.getByLabel("Token ou hash SHA-256").fill("token-simulado");
    await page.getByRole("button", { name: "Verificar", exact: true }).click();
    await expect(page.getByRole("status")).toContainText("Integridade não confirmada.");
  });

  test("rota interna continua protegida para visitante anônimo", async ({ page }) => {
    await page.goto("/solicitations");
    await expect(page).toHaveURL(/\/login$/);
  });
});

import { test, expect } from '@playwright/test';

test.describe('Core E-commerce Flows', () => {
  // We assume the backend is running and seeded for these tests to pass.
  // Using generic selectors since UI classes can change dynamically.

  test('User can browse products, add to cart, and proceed to checkout', async ({ page }) => {
    // 1. Visit Homepage
    await page.goto('/');
    await expect(page).toHaveTitle(/SportX/);
    
    // 2. Navigate to Shop
    await page.click('text=Mua Sắm Ngay');
    await expect(page.url()).toContain('/shop');
    
    // Validate products are loaded (assuming some product cards exist)
    const productCard = page.locator('.product-card').first();
    await expect(productCard).toBeVisible({ timeout: 10000 }); // give API time to respond

    // 3. Go to Product Details
    await productCard.click();
    
    // Wait for the specific product title to appear
    await expect(page.locator('h1')).toBeVisible();

    // 4. Select attributes (if they exist) and Add to cart
    // Since seed data might vary, we just click the first available size if any
    const sizeButtons = page.locator('button', { hasText: /^(S|M|L|XL|39|40|41|42)$/ });
    if (await sizeButtons.count() > 0) {
      await sizeButtons.first().click();
    }
    
    const colorButtons = page.locator('button[style*="background-color"]');
    if (await colorButtons.count() > 0) {
      await colorButtons.first().click();
    }

    // Add to Cart
    await page.click('button:has-text("Thêm Vào Giỏ")');

    // 5. Verify Drawer opens and contains item
    const drawer = page.locator('text=Giỏ Hàng').first();
    await expect(drawer).toBeVisible();
    await expect(page.locator('text=Tạm tính').first()).toBeVisible();

    // 6. Navigate to Checkout
    await page.click('text=Đặt Hàng');
    await expect(page.url()).toContain('/checkout');

    // 7. Verify Checkout Page basics
    await expect(page.locator('h1:has-text("Thanh Toán")')).toBeVisible();
    await expect(page.locator('text=Thông Tin Giao Hàng')).toBeVisible();
  });
});

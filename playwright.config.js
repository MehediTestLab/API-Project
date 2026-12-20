// @ts-check
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests/playwright_tests',
  testMatch: /.*\.spec\.js/,
  timeout: 30 * 1000,
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'reports/playwright-report', open: 'never' }],
    ['./tests/playwright_tests/graphical-reporter.js'],
  ],
  use: {
    extraHTTPHeaders: {
      Accept: 'application/json',
    },
  },
});

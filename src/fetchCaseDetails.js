// fetchCaseDetails.js
const puppeteer = require("puppeteer");
const fs = require("fs");
const readline = require("readline");

async function prompt(question) {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
  });
  return new Promise(resolve =>
    rl.question(question, answer => {
      rl.close();
      resolve(answer);
    })
  );
}

(async () => {
  const browser = await puppeteer.launch({
    headless: false, // So you can see the browser
    defaultViewport: null,
    args: ["--start-maximized"]
  });

  const page = await browser.newPage();
  await page.goto("https://delhihighcourt.nic.in/case.asp");

  console.log("Navigated to Delhi High Court Case Status page.");

  // Select the case type
  await page.select('select[name="ctype"]', "WP(C)"); // e.g., WP(C) for Writ Petition (Civil)
  console.log("Selected Case Type.");

  // Enter case number
  await page.type('input[name="cno"]', "1234");
  console.log("Entered Case Number.");

  // Enter case year
  await page.type('input[name="cyear"]', "2023");
  console.log("Entered Year.");

  // Save CAPTCHA image locally so you can read it
  const captchaImageSelector = 'img[src*="CaptchaCode"]';
  await page.waitForSelector(captchaImageSelector);
  const captchaElement = await page.$(captchaImageSelector);
  await captchaElement.screenshot({ path: "captcha.png" });
  console.log("Saved captcha.png. Please open and read the code.");

  // Prompt user to enter CAPTCHA
  const captchaValue = await prompt("Enter CAPTCHA: ");

  // Enter CAPTCHA
  await page.type('input[name="txtCaptcha"]', captchaValue);
  console.log("Entered CAPTCHA.");

  // Submit the form
  await Promise.all([
    page.click('input[type="submit"][value="Submit"]'),
    page.waitForNavigation({ waitUntil: "networkidle0" })
  ]);
  console.log("Submitted form and navigated to results.");

  // Extract case details table
  const detailsSelector = 'table[cellspacing="1"][cellpadding="3"]';
  await page.waitForSelector(detailsSelector);

  const caseDetailsHTML = await page.$eval(detailsSelector, el => el.outerHTML);
  fs.writeFileSync("caseDetails.html", caseDetailsHTML);
  console.log("Saved caseDetails.html.");

  // Also extract text for convenience
  const caseDetailsText = await page.$$eval(`${detailsSelector} tr`, rows =>
    rows.map(row =>
      Array.from(row.querySelectorAll("td")).map(cell => cell.innerText.trim())
    )
  );

  console.log("Extracted Case Details Table:");
  console.table(caseDetailsText);

  // Extract order/judgment table if present
  const ordersTableSelector = 'table[cellpadding="3"][cellspacing="1"][border="1"]';

  const hasOrdersTable = await page.$(ordersTableSelector);
  if (hasOrdersTable) {
    const orders = await page.$$eval(`${ordersTableSelector} tr`, rows =>
      rows.slice(1).map(row => {
        const cells = row.querySelectorAll("td");
        return {
          date: cells[0].innerText.trim(),
          remarks: cells[1].innerText.trim(),
          downloadLink: cells[2].querySelector("a")?.href || ""
        };
      })
    );

    console.log("Orders/Judgments:");
    console.table(orders);

    // Optionally download PDFs
    for (const order of orders) {
      if (order.downloadLink) {
        const pdfPage = await browser.newPage();
        const response = await pdfPage.goto(order.downloadLink);
        const buffer = await response.buffer();
        const fileName = `order_${order.date.replace(/\//g, "-")}.pdf`;
        fs.writeFileSync(fileName, buffer);
        console.log(`Downloaded ${fileName}`);
        await pdfPage.close();
      }
    }
  } else {
    console.log("No orders/judgments found.");
  }

  await browser.close();
  console.log("Browser closed.");
})();

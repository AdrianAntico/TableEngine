async (page) => {
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const button = name => page.getByRole("button", {name, exact: true});
  const status = page.locator("#status");
  await page.setViewportSize({width: 1200, height: 700});
  await page.getByRole("grid").waitFor();
  await page.getByLabel("Aggregation for amount").selectOption("count");
  await button("Preview changes").focus();
  await page.keyboard.press("Enter");
  await status.getByText(/Validated preview/).waitFor();
  await button("Apply preview").click();
  await status.getByText(/Applied design/).waitFor();
  await Promise.all([page.waitForResponse(response => response.request().method() === "POST"), button("Undo").click()]);
  await status.getByText(/Applied design/).waitFor();
  if (await page.getByLabel("Aggregation for amount").inputValue() !== "sum")
    throw Error("Undo did not restore measure authority.");
  await Promise.all([page.waitForResponse(response => response.request().method() === "POST"), button("Redo").click()]);
  await status.getByText(/Applied design/).waitFor();
  if (await page.getByLabel("Aggregation for amount").inputValue() !== "count")
    throw Error("Redo did not restore the measure.");
  await button("Save").click();
  await status.getByText(/Saved revision/).waitFor();
  await button("Reopen").click();
  await status.getByText(/Reopened saved revision/).waitFor();
  await page.reload();
  await page.getByRole("grid").waitFor();
  if (await page.getByLabel("Aggregation for amount").inputValue() !== "count")
    throw Error("The saved measure did not reopen.");
  await page.getByText("Arrange with keyboard controls", {exact: true}).click();
  await page.getByLabel("Field", {exact: true}).selectOption("zone");
  await page.getByLabel("Destination", {exact: true}).selectOption("filters");
  await button("Add field").click();
  await page.getByLabel("Analytical category for zone").waitFor();
  await page.getByLabel("Workspace theme").selectOption("nocturne");
  await button("Preview changes").click();
  await status.getByText(/Validated preview/).waitFor();
  await page.locator('body[data-design="nocturne"]').waitFor();
  await page.screenshot({path: "pivot-business-dark.png"});
  for (const viewport of [{width:1200,height:500},{width:768,height:650},{width:390,height:800}]) {
    await page.setViewportSize(viewport);
    if (!await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      throw Error("Page overflow at " + JSON.stringify(viewport));
  }
  await page.screenshot({path: "pivot-business-phone.png"});
  if (errors.length) throw Error(errors.join("\n"));
  return {measureChange:true, savedReopened:true, filter:true, dark:true, errors};
}

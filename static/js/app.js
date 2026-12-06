"use strict";

(async function () {
  const status = document.getElementById("status");
  try {
    const response = await fetch("/config", { cache: "no-store" });
    if (!response.ok) throw new Error("Configuration unavailable");
    const settings = await response.json();
    document.getElementById("application-title").textContent = settings.web.title;
    document.title = settings.web.title;
    status.textContent = "Initial system ready. Configuration loaded.";
  } catch {
    status.textContent = "Configuration unavailable. Check the server and reload the page.";
  }
}());

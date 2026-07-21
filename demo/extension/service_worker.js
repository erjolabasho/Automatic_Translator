
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "translate-selection",
    title: "Përkthe përzgjedhjen (sq→en)",
    contexts: ["selection"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "translate-selection" && info.selectionText) {
    const resp = await fetch("http://localhost:8000/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: info.selectionText }),
    });
    const data = await resp.json();
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: (translation) => alert("Përkthimi: " + translation),
      args: [data.translation],
    });
  }
});

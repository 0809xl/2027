// Optional 2-minute live Google Sheets webhook (no Google Cloud console needed!)
// 1. Open your Google Sheet -> Extensions -> Apps Script.
// 2. Paste this script, save, then Deploy -> New deployment -> Web app
//    (Execute as: Me, Who has access: Anyone).
// 3. Copy the Web app URL into .streamlit/secrets.toml (or Streamlit Cloud Secrets):
//      gsheet_webhook_url = "https://script.google.com/macros/s/YOUR_ID/exec"

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(["Index", "Name", "Language", "Portal", "Timestamp (UTC+8)"]);
    }

    var body = JSON.parse(e.postData.contents || "{}");
    var name = String(body.name || "").trim();
    var language = String(body.language || "");
    var portal = String(body.portal || "");
    var timestamp = String(body.timestamp || "");

    // Compute next sequential numerical index (1, 2, 3, ...)
    var lastRow = sheet.getLastRow();
    var nextIndex = 1;
    if (lastRow >= 2) {
      var colA = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
      var highest = 0;
      for (var i = 0; i < colA.length; i++) {
        var n = parseInt(colA[i][0], 10);
        if (!isNaN(n) && n > highest) highest = n;
      }
      nextIndex = Math.max(highest, lastRow - 1) + 1;
    }

    sheet.appendRow([nextIndex, name, language, portal, timestamp]);

    return ContentService.createTextOutput(
      JSON.stringify({ ok: true, index: nextIndex, name: name })
    ).setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

// Live Google Sheets webhook for 2027 Portal Visitors
// 1. Open your Google Sheet -> Extensions -> Apps Script.
// 2. Delete everything in Code.gs (including myFunction), paste this ENTIRE file,
//    and press Ctrl+S / Cmd+S (Save) BEFORE deploying.
// 3. Click Deploy -> Manage deployments -> Edit (pencil icon) -> Version: "New version" -> Deploy
//    (or Deploy -> New deployment -> Web app -> Execute as: Me, Who has access: Anyone).
// 4. Test by opening the /exec URL in your browser: you should see {"ok":true,"status":"ready"}.

var SPREADSHEET_ID = "1VFci47AgPWSmTgzEMDISgFg8VLpE0TahZ6RUs5BRc98";

function getTargetSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet() || SpreadsheetApp.openById(SPREADSHEET_ID);
  return ss.getSheets()[0];
}

function getConfigSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet() || SpreadsheetApp.openById(SPREADSHEET_ID);
  var cfgSheet = ss.getSheetByName("Config");
  if (!cfgSheet) {
    cfgSheet = ss.insertSheet("Config");
    cfgSheet.appendRow(["Key", "Value", "Updated (UTC+8)"]);
  }
  return cfgSheet;
}

function doGet(e) {
  try {
    var action = (e && e.parameter && e.parameter.action) ? String(e.parameter.action) : "";
    if (action === "get_config") {
      var cfgSheet = getConfigSheet_();
      var raw = String(cfgSheet.getRange(2, 2).getValue() || "").trim();
      var parsed = raw ? JSON.parse(raw) : null;
      return ContentService.createTextOutput(
        JSON.stringify({ ok: true, config: parsed })
      ).setMimeType(ContentService.MimeType.JSON);
    }
    return ContentService.createTextOutput(
      JSON.stringify({ ok: true, status: "ready", columns: 9, config_supported: true })
    ).setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(
      JSON.stringify({ ok: false, error: String(err) })
    ).setMimeType(ContentService.MimeType.JSON);
  }
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var rawBody = (e && e.postData && e.postData.contents) ? e.postData.contents : "{}";
    var body = JSON.parse(rawBody);

    // Handle live config saves from the secret `adminedit` editor
    if (body && body.action === "save_config") {
      var cfgSheet = getConfigSheet_();
      if (cfgSheet.getLastRow() === 0) {
        cfgSheet.appendRow(["Key", "Value", "Updated (UTC+8)"]);
      }
      var serialized = JSON.stringify(body.config || {});
      var updatedAt = String(body.updated_at || "");
      cfgSheet.getRange(2, 1, 1, 3).setValues([["portal_config", serialized, updatedAt]]);
      return ContentService.createTextOutput(
        JSON.stringify({ ok: true, saved: true, updated_at: updatedAt })
      ).setMimeType(ContentService.MimeType.JSON);
    }

    var sheet = getTargetSheet_();
    var headers = ["Index", "Name", "Language", "Portal", "Timestamp (UTC+8)", "Device Type", "Brand", "Model", "OS"];
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(headers);
    } else {
      var curF = String(sheet.getRange(1, 6).getValue() || "").trim();
      var curI = String(sheet.getRange(1, 9).getValue() || "").trim();
      if (!curF || curF === "Device" || !curI) {
        sheet.getRange(1, 6, 1, 4).setValues([["Device Type", "Brand", "Model", "OS"]]);
      }
    }

    var name = String(body.name || "").trim();
    var language = String(body.language || "");
    var portal = String(body.portal || "");
    var timestamp = String(body.timestamp || "");
    var deviceType = String(body.device_type || body.device || "");
    var brand = String(body.brand || "");
    var model = String(body.model || "");
    var osName = String(body.os || "");

    if (!name) {
      return ContentService.createTextOutput(
        JSON.stringify({ ok: false, error: "Empty name" })
      ).setMimeType(ContentService.MimeType.JSON);
    }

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

    sheet.appendRow([nextIndex, name, language, portal, timestamp, deviceType, brand, model, osName]);

    return ContentService.createTextOutput(
      JSON.stringify({
        ok: true,
        index: nextIndex,
        name: name,
        device_type: deviceType,
        brand: brand,
        model: model,
        os: osName,
      })
    ).setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(
      JSON.stringify({ ok: false, error: String(err) })
    ).setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

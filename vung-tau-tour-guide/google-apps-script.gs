/**
 * Google Apps Script - Đồng bộ nhóm miễn phí cho Sổ Tay Du Lịch Nhóm
 * Lưu toàn bộ dữ liệu chuyến đi vào tab "TripSync" của Google Sheets.
 */

var SHEET_NAME = "TripSync";

function getSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
    sheet.getRange("A1").setValue("{}");
    sheet.getRange("B1").setValue(new Date().toISOString());
    sheet.getRange("A2").setValue("Khong xoa o A1 - day la du lieu dong bo cua web So Tay Du Lich Nhom.");
  }
  return sheet;
}

function jsonResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  try {
    var sheet = getSheet();
    var raw = sheet.getRange("A1").getValue();
    var updatedAt = sheet.getRange("B1").getValue();
    var data = raw ? JSON.parse(raw) : {};
    return jsonResponse({
      ok: true,
      updatedAt: updatedAt ? String(updatedAt) : null,
      data: data
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err) });
  }
}

function doPost(e) {
  try {
    var sheet = getSheet();
    var body = e && e.postData && e.postData.contents ? e.postData.contents : "{}";
    var parsed = JSON.parse(body);
    var payload = parsed.data ? parsed.data : parsed;
    var now = new Date().toISOString();

    sheet.getRange("A1").setValue(JSON.stringify(payload));
    sheet.getRange("B1").setValue(now);

    return jsonResponse({ ok: true, updatedAt: now });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err) });
  }
}

/**
 * RemoveScrollBar.jsx - Tự động Xóa Thanh Cuộn (Scrollbar) Chụp Màn Hình Điện Thoại
 * Tích hợp Reverse Alpha-Blending Computer Vision (scroll_remover.py):
 *   1. Chế độ A (Có vùng chọn Marquee): Xử lý đúng vùng đang khoanh.
 *   2. Chế độ B (Không có vùng chọn): Tự động quét toàn bộ dải mép phải (chia chunk dọc) trên layer nền đã clean text ('Background (Clean)' / 'Background' / 'Layer 0').
 *   3. Tạo/cập nhật layer non-destructive "Scroll Cleaned" phía trên layer nền gốc, không phá ảnh gốc.
 *   4. Tự động lưu ảnh đối chiếu Before | Mask | After vào thư mục debug_previews_scroll/.
 */

#target photoshop

function main() {
    if (app.documents.length === 0) {
        alert("Chưa mở file PSD/ảnh nào!");
        return;
    }

    var doc = app.activeDocument;
    var origDialogMode = app.displayDialogs;
    var prevRulerUnits = app.preferences.rulerUnits;
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;

    try {
        // 1. Xác định layer nguồn (ưu tiên nền đã clean text: 'Background (Clean)' > 'Background' > 'Layer 0' > activeLayer)
        var srcLayer = findCleanSourceLayer(doc);
        if (!srcLayer) {
            srcLayer = doc.activeLayer;
        }
        if (!srcLayer || srcLayer.typename === "LayerSet") {
            alert("Vui lòng chọn 1 Art Layer (hoặc đảm bảo có layer 'Background' / 'Background (Clean)')!");
            return;
        }

        var scriptFolder = ($.global.AI_TYPESET_DIR) ? new Folder($.global.AI_TYPESET_DIR).fsName : new File($.fileName).parent.fsName;
        var pyPath = scriptFolder + "\\scroll_remover.py";
        var inputPath = scriptFolder + "\\scroll_inputs.json";
        var resultPath = scriptFolder + "\\scroll_results.json";

        if (!File(pyPath).exists) {
            alert("Không tìm thấy scroll_remover.py tại:\n" + scriptFolder);
            return;
        }

        cleanTempScrollFiles(scriptFolder);

        // 2. Kiểm tra người dùng có đang khoanh vùng chọn Marquee (M) không
        var hasSelection = false;
        var selBounds = null;
        try {
            selBounds = doc.selection.bounds;
            var sw = selBounds[2].as('px') - selBounds[0].as('px');
            var sh = selBounds[3].as('px') - selBounds[1].as('px');
            if (sw >= 8 && sh >= 14) {
                hasSelection = true;
            }
        } catch (eSel) {
            hasSelection = false;
        }

        var docW = Math.round(doc.width.as('px'));
        var docH = Math.round(doc.height.as('px'));
        var pngSaveOpts = new PNGSaveOptions();
        pngSaveOpts.compression = 0;
        pngSaveOpts.interlaced = false;

        // 3. Trích xuất các dải ảnh cần quét từ layer nguồn
        var prevSrcVisible = srcLayer.visible;
        srcLayer.visible = true;
        doc.activeLayer = srcLayer;

        var regions = [];
        if (hasSelection) {
            var sx1 = Math.max(0, Math.round(selBounds[0].as('px')));
            var sy1 = Math.max(0, Math.round(selBounds[1].as('px')));
            var sx2 = Math.min(docW, Math.round(selBounds[2].as('px')));
            var sy2 = Math.min(docH, Math.round(selBounds[3].as('px')));
            regions.push({ x1: sx1, y1: sy1, x2: sx2, y2: sy2, search_right_px: sx2 - sx1 });
        } else {
            // Quét dải 64px sát mép phải, chia thành từng đoạn cao 2400px (gối nhau 160px để không cắt ngang thanh scroll)
            var stripW = Math.min(64, docW);
            var rx1 = Math.max(0, docW - stripW);
            var rx2 = docW;
            var chunkH = 2400;
            var overlap = 160;
            var yCur = 0;
            while (yCur < docH) {
                var yEnd = Math.min(docH, yCur + chunkH);
                if (yEnd - yCur >= 20) {
                    regions.push({ x1: rx1, y1: yCur, x2: rx2, y2: yEnd, search_right_px: stripW });
                }
                if (yEnd >= docH) break;
                yCur += (chunkH - overlap);
            }
        }

        var inputItems = [];
        for (var i = 0; i < regions.length; i++) {
            var r = regions[i];
            var cw = r.x2 - r.x1;
            var ch = r.y2 - r.y1;
            if (cw < 8 || ch < 14) continue;

            var selRegion = [
                [r.x1, r.y1],
                [r.x2, r.y1],
                [r.x2, r.y2],
                [r.x1, r.y2]
            ];
            doc.selection.select(selRegion);
            try {
                doc.selection.copy();
            } catch (eCopy) {
                try { doc.selection.copy(true); } catch (eCopy2) { continue; }
            }

            var cropName = "scroll_input_" + i + ".png";
            var cropFilePath = scriptFolder + "\\" + cropName;
            var tempDoc = app.documents.add(cw, ch, doc.resolution, "TempScrollCrop", NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
            tempDoc.paste();
            tempDoc.saveAs(new File(cropFilePath), pngSaveOpts, true, Extension.LOWERCASE);
            tempDoc.close(SaveOptions.DONOTSAVECHANGES);

            app.activeDocument = doc;
            inputItems.push({
                index: i,
                crop_file: cropName,
                offset_x: r.x1,
                offset_y: r.y1,
                width: cw,
                height: ch,
                search_right_px: r.search_right_px
            });

            if ((i + 1) % 8 === 0) {
                try { app.purge(PurgeTarget.CLIPBOARDCACHE); } catch (ePurge) {}
            }
        }

        try { doc.selection.deselect(); } catch (eDesel) {}
        try { app.purge(PurgeTarget.CLIPBOARDCACHE); } catch (ePurge2) {}

        if (inputItems.length === 0) {
            srcLayer.visible = prevSrcVisible;
            alert("Không trích xuất được vùng ảnh nào để kiểm tra thanh scroll.");
            return;
        }

        // Ghi scroll_inputs.json
        var inF = new File(inputPath);
        inF.open("w");
        inF.encoding = "UTF-8";
        inF.write(itemsToJSONString(inputItems));
        inF.close();

        // 4. Gọi Python scroll_remover.py
        var cmd = 'cmd /c python "' + pyPath + '" "' + scriptFolder + '"';
        app.system(cmd);

        // 5. Đọc kết quả từ scroll_results.json
        var resFile = new File(resultPath);
        if (!resFile.exists) {
            srcLayer.visible = prevSrcVisible;
            alert("Không nhận được kết quả từ scroll_remover.py!\nHãy kiểm tra lại Python và OpenCV.");
            return;
        }

        resFile.open("r");
        var jsonText = resFile.read();
        resFile.close();

        var results;
        try {
            results = eval("(" + jsonText + ")");
        } catch (eJson) {
            srcLayer.visible = prevSrcVisible;
            alert("Lỗi đọc scroll_results.json!");
            return;
        }

        var foundItems = [];
        for (var k = 0; k < results.length; k++) {
            if (results[k] && results[k].found && results[k].cleaned_file) {
                foundItems.push(results[k]);
            }
        }

        if (foundItems.length === 0) {
            cleanTempScrollFiles(scriptFolder);
            srcLayer.visible = prevSrcVisible;
            alert("Không phát hiện thanh scroll nào trong vùng quét!");
            return;
        }

        // 6. Tạo hoặc cập nhật layer non-destructive "Scroll Cleaned" nằm ngay trên srcLayer
        var cleanLayer = findLayerByName(doc, "Scroll Cleaned");
        if (!cleanLayer) {
            cleanLayer = srcLayer.duplicate(srcLayer, ElementPlacement.PLACEBEFORE);
            cleanLayer.name = "Scroll Cleaned";
        }
        cleanLayer.visible = true;
        doc.activeLayer = cleanLayer;

        var totalBars = 0;
        for (var fIdx = 0; fIdx < foundItems.length; fIdx++) {
            var res = foundItems[fIdx];
            var cleanFile = new File(scriptFolder + "\\" + res.cleaned_file);
            if (!cleanFile.exists) continue;

            var itemMeta = findInputByIndex(inputItems, res.index);
            if (!itemMeta) continue;

            var px1 = itemMeta.offset_x;
            var py1 = itemMeta.offset_y;
            var px2 = px1 + itemMeta.width;
            var py2 = py1 + itemMeta.height;

            var pasteRegion = [
                [px1, py1],
                [px2, py1],
                [px2, py2],
                [px1, py2]
            ];

            var cDoc = app.open(cleanFile);
            cDoc.selection.selectAll();
            cDoc.selection.copy();
            cDoc.close(SaveOptions.DONOTSAVECHANGES);

            app.activeDocument = doc;
            doc.activeLayer = cleanLayer;
            doc.selection.select(pasteRegion);
            doc.paste();
            try { doc.activeLayer.merge(); } catch (eMerge) {}

            totalBars += (res.detections ? res.detections.length : 1);
        }

        try { doc.selection.deselect(); } catch (eDesel2) {}
        try { app.purge(PurgeTarget.CLIPBOARDCACHE); } catch (ePurge3) {}
        cleanTempScrollFiles(scriptFolder);
        srcLayer.visible = prevSrcVisible;

        alert("Hoàn tất! Đã phát hiện và xóa " + totalBars + " thanh scroll trên layer 'Scroll Cleaned'.\n(Đã xuất ảnh đối chiếu Before | Mask | After vào debug_previews_scroll/ để kiểm tra).");

    } catch (e) {
        alert("Lỗi thực thi RemoveScrollBar: " + e.message + " (line " + e.line + ")");
    } finally {
        app.preferences.rulerUnits = prevRulerUnits;
        app.displayDialogs = origDialogMode;
    }
}

function findCleanSourceLayer(doc) {
    // Thứ tự ưu tiên: Background (Clean) -> Background (kể cả isBackgroundLayer) -> Layer 0 -> fallback raw
    var byPriority = [null, null, null, null];

    function scan(parent) {
        for (var i = 0; i < parent.layers.length; i++) {
            var lyr = parent.layers[i];
            if (lyr.typename === "LayerSet") {
                scan(lyr);
                continue;
            }
            var n = lyr.name.toLowerCase();
            if (n === "background (clean)" && !byPriority[0]) {
                byPriority[0] = lyr;
            } else if ((n === "background" || lyr.isBackgroundLayer) && !byPriority[1]) {
                byPriority[1] = lyr;
            } else if (n === "layer 0" && !byPriority[2]) {
                byPriority[2] = lyr;
            } else if (n === "raw" && !byPriority[3]) {
                byPriority[3] = lyr;
            }
        }
    }

    scan(doc);
    for (var p = 0; p < byPriority.length; p++) {
        if (byPriority[p]) return byPriority[p];
    }
    return null;
}

function findLayerByName(parent, targetName) {
    for (var i = 0; i < parent.layers.length; i++) {
        var lyr = parent.layers[i];
        if (lyr.name === targetName) return lyr;
        if (lyr.typename === "LayerSet") {
            var sub = findLayerByName(lyr, targetName);
            if (sub) return sub;
        }
    }
    return null;
}

function findInputByIndex(items, idx) {
    for (var i = 0; i < items.length; i++) {
        if (items[i].index === idx) return items[i];
    }
    return null;
}

function itemsToJSONString(items) {
    var parts = [];
    for (var i = 0; i < items.length; i++) {
        var it = items[i];
        parts.push(
            '{"index":' + it.index +
            ',"crop_file":"' + it.crop_file + '"' +
            ',"offset_x":' + it.offset_x +
            ',"offset_y":' + it.offset_y +
            ',"width":' + it.width +
            ',"height":' + it.height +
            ',"search_right_px":' + it.search_right_px + '}'
        );
    }
    return "[" + parts.join(",") + "]";
}

function cleanTempScrollFiles(folderPath) {
    var f = new Folder(folderPath);
    var files = f.getFiles(function (file) {
        return (file instanceof File) && /^(scroll_input_|scroll_cleaned_|scroll_inputs\.json|scroll_results\.json)/.test(file.name);
    });
    for (var i = 0; i < files.length; i++) {
        try { files[i].remove(); } catch (e) {}
    }
}

main();

/**
 * SentenceCase.jsx - Chuyển nội dung Text Layer đang chọn thành lowercase (viết hoa đầu câu)
 * Hỗ trợ đầy đủ tiếng Việt có dấu, tự tắt All Caps / Small Caps (TextCase.NORMAL) nếu đang bật.
 */

#target photoshop

function main() {
    if (app.documents.length === 0) {
        alert("Chưa mở file PSD nào!");
        return;
    }

    var doc = app.activeDocument;
    var origDialogMode = app.displayDialogs;
    app.displayDialogs = DialogModes.NO;

    try {
        var selectedTextLayers = getCurrentlySelectedTextLayers(doc);
        if (selectedTextLayers.length === 0) {
            alert("Vui lòng chọn ít nhất 1 Text Layer!");
            return;
        }

        for (var i = 0; i < selectedTextLayers.length; i++) {
            var lyr = selectedTextLayers[i];
            try {
                var tItem = lyr.textItem;

                // Tắt All Caps / Small Caps nếu đang bật để hiển thị đúng chữ thường
                try {
                    if (tItem.capitalization !== TextCase.NORMAL) {
                        tItem.capitalization = TextCase.NORMAL;
                    }
                } catch (eCap) {}

                var oldText = tItem.contents;
                if (oldText && oldText.length > 0) {
                    var newText = toSentenceCase(oldText);
                    if (newText !== oldText) {
                        tItem.contents = newText;
                    }
                }
            } catch (eLyr) {}
        }
    } finally {
        app.displayDialogs = origDialogMode;
    }
}

/**
 * Chuyển chuỗi sang lowercase và viết hoa chữ cái đầu câu.
 * Hỗ trợ đầy đủ ký tự tiếng Việt có dấu (Đ, Ă, Â, Ê, Ô, Ơ, Ư, v.v.).
 */
function toSentenceCase(text) {
    var lower = text.toLowerCase();
    var out = [];
    var capitalizeNext = true;
    var len = lower.length;

    for (var i = 0; i < len; i++) {
        var ch = lower.charAt(i);
        var prevCh = (i > 0) ? lower.charAt(i - 1) : "";
        var nextCh = (i + 1 < len) ? lower.charAt(i + 1) : "";

        if (capitalizeNext) {
            if (isLetter(ch)) {
                out.push(ch.toUpperCase());
                capitalizeNext = false;
            } else if (ch >= "0" && ch <= "9") {
                out.push(ch);
                capitalizeNext = false;
            } else {
                out.push(ch);
            }
        } else {
            out.push(ch);
            if (ch === "!" || ch === "?") {
                capitalizeNext = true;
            } else if (ch === ".") {
                // Bỏ qua dấu ba chấm (...) và số thập phân (1.5)
                if (prevCh !== "." && nextCh !== "." &&
                    (nextCh === "" || isWhitespace(nextCh) || isClosingQuoteOrBracket(nextCh))) {
                    capitalizeNext = true;
                }
            }
        }
    }

    return out.join("");
}

function isLetter(ch) {
    if (!ch) return false;
    return ch.toLowerCase() !== ch.toUpperCase();
}

function isWhitespace(ch) {
    return ch === " " || ch === "\t" || ch === "\r" || ch === "\n" || ch === "\u00A0";
}

function isClosingQuoteOrBracket(ch) {
    return ch === '"' || ch === "'" || ch === "\u201D" || ch === "\u2019" || ch === ")" || ch === "]" || ch === "}";
}

function getCurrentlySelectedTextLayers(doc) {
    var selectedLayers = [];

    try {
        var ref = new ActionReference();
        ref.putProperty(charIDToTypeID("Prpr"), stringIDToTypeID("targetLayersIDs"));
        ref.putEnumerated(charIDToTypeID("Dcmn"), charIDToTypeID("Ordn"), charIDToTypeID("Trgt"));
        var desc = executeActionGet(ref);

        if (desc.hasKey(stringIDToTypeID("targetLayersIDs"))) {
            var list = desc.getList(stringIDToTypeID("targetLayersIDs"));
            for (var i = 0; i < list.count; i++) {
                var id = list.getReference(i).getIdentifier();
                var lyr = findLayerInContainerByID(doc, id);
                if (lyr && lyr.typename === "ArtLayer" && lyr.kind === LayerKind.TEXT) {
                    selectedLayers.push(lyr);
                }
            }
        }
    } catch (e) {}

    if (selectedLayers.length === 0 && doc.activeLayer) {
        if (doc.activeLayer.typename === "ArtLayer" && doc.activeLayer.kind === LayerKind.TEXT) {
            selectedLayers.push(doc.activeLayer);
        }
    }

    return selectedLayers;
}

function findLayerInContainerByID(container, id) {
    for (var i = 0; i < container.layers.length; i++) {
        var item = container.layers[i];
        if (item.id === id) return item;
        if (item.typename === "LayerSet") {
            var sub = findLayerInContainerByID(item, id);
            if (sub) return sub;
        }
    }
    return null;
}

if (app.documents.length === 0) {
    alert("Chưa mở file PSD nào!");
} else {
    app.activeDocument.suspendHistory("Lowercase (Viết hoa đầu câu)", "main()");
}

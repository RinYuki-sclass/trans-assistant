#target photoshop

/**
 * Script Áp Dụng Các Thoại Đã QC từ Google Doc (Chap 188)
 * - Đã đối chiếu trực tiếp với từng Text Layer thực tế trong 1.psb..9.psb (kể cả các bóng bị tách đôi/tách ba).
 * - Chỉ cập nhật đúng các layer có thay đổi nội dung (Comment QC + Tô Đỏ), bỏ qua các bóng đã khớp sẵn.
 * - Không đụng vào bất kỳ Text Layer nào khác.
 * - Giữ nguyên 100% Font, Size, Warp, Vị trí & Layer Styles.
 */

var QC_DATA = {
    "1": {
        totalLayers: 26,
        edits: [
            { layerIdx: 10, tag: "Comment #0",       match: "THẢM HẠI",       text: "...Tôi biết. Hôm đó tôi trông rất thảm hại," },
            { layerIdx: 11, tag: "Comment #1",       match: "bộ vest",        text: "Lại còn làm bẩn bộ vest đắt tiền của người ta nữa..." },
            { layerIdx: 23, tag: "Tô đỏ",            match: "CHĂM CHÚT",      text: "Cần tốn thời gian để chăm chút thật tỉ mỉ và chắc chắn." },
            { layerIdx: 25, tag: "Comment #2 (1/2)", match: "VỪA MẮT",        text: "Đối tác như tôi chưa đạt chuẩn, anh muốn gạt ra cũng là điều dễ hiểu," },
            { layerIdx: 26, tag: "Comment #2 (2/2)", match: "CỨU THẾ",        text: "Nhưng thế giới đang gặp nguy, ít nhất cũng nên hợp tác chút chứ..." }
        ]
    },
    "2": {
        totalLayers: 24,
        edits: [
            { layerIdx: 1,  tag: "Tô đỏ",              match: "CHẮP",         text: "Biết làm sao được? Tôi cũng chỉ biết chắp vá che đậy qua ngày thôi." },
            { layerIdx: 3,  tag: "Comment #3 + Đỏ",    match: "GIẤU GIẾM",    text: "Những thứ Han Yoojin-gun giấu giếm, tôi vẫn chẳng hiểu được." },
            { layerIdx: 4,  tag: "Tô đỏ (1/3)",        match: "PHƠI BÀY",     text: "Cần làm gì để phơi bày chúng đây." },
            { layerIdx: 5,  tag: "Tô đỏ (2/3)",        match: "BÓC TRẦN",     text: "Nếu bóc trần ra sẽ khiến Han Yoojin-gun sụp đổ ngay lập tức—" },
            { layerIdx: 6,  tag: "Comment #4 (3/3)",   match: "TRỤ ĐỠ",       text: "nên trước tiên cần phải tạo dựng một chỗ dựa vững chắc." },
            { layerIdx: 7,  tag: "Tô đỏ",              match: "TRỤ ĐỠ",       text: "Chỗ dựa sao?" },
            { layerIdx: 9,  tag: "Comment #5 + Đỏ",    match: "ĐỀ NGHỊ",      text: "Tôi có đề nghị như thế này" },
            { layerIdx: 10, tag: "Tô đỏ",              match: "NƠI NGHỈ",     text: "Là người bảo hộ, tôi sẽ lo cho Han Yoojin-gun nơi để nghỉ ngơi và hồi phục," },
            { layerIdx: 16, tag: "Tô đỏ",              match: "RỐT CUỘC",     text: "rốt cuộc anh muốn làm gì hả?" },
            { layerIdx: 21, tag: "Comment #6 + Đỏ",    match: "BIẾT NHỊN",    text: "Tôi vốn cũng không phải kẻ biết kiềm lại tính tò mò," },
            { layerIdx: 23, tag: "Comment #7 + Đỏ",    match: "KIÊN NHẪN",    text: "tôi thấy việc kiên nhẫn chờ đợi cũng không hề tệ..." }
        ]
    },
    "3": {
        totalLayers: 12,
        edits: [
            { layerIdx: 5,  tag: "Tô đỏ",              match: "BUỒN CƯỜI",    text: "Anh thật khéo nói đùa, người bảo hộ gì chứ. Nghe ngại chết, tôi có phải con nít đâu." },
            { layerIdx: 8,  tag: "Comment #8 (1/3)",   match: "ÔM ĐỒM",       text: "Han Yoojin-gun đã luôn chăm sóc những thợ săn cấp S trưởng thành," },
            { layerIdx: 9,  tag: "Comment #8 (2/3)",   match: "CHỞ CHE",      text: "Khi ở tuổi đáng ra cần được người lớn che chở" },
            { layerIdx: 10, tag: "Comment #8 (3/3)",   match: "GỒNG GÁNH",    text: "Thì lại phải cố gắng gồng gánh và cam chịu" },
            { layerIdx: 12, tag: "Comment #9 + Đỏ",    match: "GÁNH VÁC",     text: "vì tôi còn có đứa em trai cần phải chăm sóc" }
        ]
    },
    "4": {
        totalLayers: 13,
        edits: [
            { layerIdx: 1,  tag: "Comment #10 (1/3)",  match: "CẮN RĂNG",     text: "Cứ nhẫn nhịn," },
            { layerIdx: 2,  tag: "Comment #10 (2/3)",  match: "NHẪN NHỊN",    text: "chịu đựng" },
            { layerIdx: 3,  tag: "Comment #10 (3/3)",  match: "NUỐT TỦI",     text: "hết chuyện này đến chuyện khác" },
            { layerIdx: 8,  tag: "QC (1/2)",           match: "KHAO KHÁT",    text: "Đó có lẽ là lời mà tôi từng khao khát được nghe nhất." },
            { layerIdx: 9,  tag: "Comment #11 + Đỏ",   match: "CHA MẸ",       text: "điều mà cha mẹ tôi cũng chưa từng nói," }
        ]
    },
    "5": {
        totalLayers: 16,
        edits: [
            { layerIdx: 5,  tag: "Tô đỏ",              match: "NGHỈ NGƠI",    text: "lựa chọn dừng bước và nghỉ ngơi…" },
            { layerIdx: 7,  tag: "Comment #12 + Đỏ",   match: "HÍ HỬNG",      text: "10 năm, à không, 20 năm trước ấy. Nếu thế thì tôi đã vui vẻ đi theo anh rồi!" },
            { layerIdx: 12, tag: "Tô đỏ",              match: "ĐÓN",          text: "Nếu không hồi quy, có lẽ tôi đã chấp nhận lời đề nghị của Sung Hyunjae." },
            { layerIdx: 14, tag: "Tô đỏ",              match: "ĐỀ NGHỊ",      text: "nếu tôi không hồi quy, anh ta cũng đâu có lý do gì để đưa ra đề nghị này với tôi." }
        ]
    },
    "7": {
        totalLayers: 15,
        edits: [
            { layerIdx: 1,  tag: "Comment #13 (1/2)",  match: "KIÊN NHẪN",    text: "Nếu anh đã sẵn lòng kiên nhẫn với tôi" },
            { layerIdx: 2,  tag: "Comment #13 (2/2)",  match: "ĐỐI TÁC",      text: "Vậy thì không cần làm người bảo hộ đâu, hãy chờ tôi với tư cách một đối tác đi" },
            { layerIdx: 5,  tag: "Comment #14 + Đỏ",   match: "VỊ TRÍ ẤY",    text: "Cho đến khi tôi bước đến" },
            { layerIdx: 10, tag: "Tô đỏ",              match: "MỌI NGƯỜI",    text: "Hửm? Anh còn đưa ra lời đề nghị này cho ai nữa vậy?" },
            { layerIdx: 11, tag: "Tô đỏ",              match: "CHỐNG",        text: "Tôi từng ngỏ ý chống lưng cho Cục trưởng Song và cũng bị từ chối," },
            { layerIdx: 13, tag: "Tô đỏ",              match: "TỘI GHÊ",      text: "Quào, tội ghê… Không phải anh, tội Cục trưởng Song ấy." }
        ]
    },
    "8": {
        totalLayers: 25,
        edits: [
            { layerIdx: 3,  tag: "Comment #15 + Đỏ",   match: "CHỢ THỢ SĂN",  text: "Mọi người về rồi à? Buổi đi dạo chợ Thợ săn thế nào rồi?" },
            { layerIdx: 19, tag: "Tô đỏ",              match: "ĐI",           text: "Anh đã đi đâu vậy? Mãi mới thấy anh quay lại." }
        ]
    },
    "9": {
        totalLayers: 21,
        edits: [
            { layerIdx: 4,  tag: "Tô đỏ",              match: "CHƠI BẨN",     text: "Á à Han Yoohyun chơi bẩn! Ahjussi, tôi nữa!" }
        ]
    }
};

function toViUpper(str) {
    // ExtendScript toUpperCase() hỗ trợ Unicode BMP, bổ sung map để chắc chắn 100% với tiếng Việt
    var lower = "aàáảãạăằắẳẵặâầấẩẫậeèéẻẽẹêềếểễệiìíỉĩịoòóỏõọôồốổỗộơờớởỡợuùúủũụưừứửữựyỳýỷỹỵđ";
    var upper = "AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬEÈÉẺẼẸÊỀẾỂỄỆIÌÍỈĨỊOÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢUÙÚỦŨỤƯỪỨỬỮỰYỲÝỶỸỴĐ";
    var res = "";
    for (var i = 0; i < str.length; i++) {
        var ch = str.charAt(i);
        var idx = lower.indexOf(ch);
        res += (idx !== -1) ? upper.charAt(idx) : ch.toUpperCase();
    }
    return res;
}

function isLayerAllCaps(lyr) {
    try {
        if (lyr.textItem.capitalization === TextCase.ALLCAPS) {
            return true;
        }
    } catch (e) {}

    var txt = lyr.textItem.contents;
    var upperChars = "ABCDEFGHIJKLMNOPQRSTUVWXYZÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐ";
    var lowerChars = "abcdefghijklmnopqrstuvwxyzàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ";
    var uCount = 0;
    var lCount = 0;
    for (var i = 0; i < txt.length; i++) {
        var ch = txt.charAt(i);
        if (upperChars.indexOf(ch) !== -1) uCount++;
        else if (lowerChars.indexOf(ch) !== -1) lCount++;
    }
    if (uCount === 0) return false;
    // Nếu toàn bộ chữ là hoa hoặc phần lớn (>= 75%) là chữ hoa (trừ vài chữ gõ sót thường như "không", "CHắc")
    return (lCount === 0) || (uCount >= lCount * 3);
}

function findTextLayersInDoc(doc) {
    var targetGroup = null;
    try {
        targetGroup = doc.layerSets.getByName("Group 1");
    } catch (e) {
        for (var i = 0; i < doc.layerSets.length; i++) {
            var grp = doc.layerSets[i];
            for (var j = 0; j < grp.artLayers.length; j++) {
                if (grp.artLayers[j].kind === LayerKind.TEXT) {
                    targetGroup = grp;
                    break;
                }
            }
            if (targetGroup) break;
        }
    }

    var textLayers = [];
    if (targetGroup) {
        for (var k = 0; k < targetGroup.artLayers.length; k++) {
            var lyr = targetGroup.artLayers[k];
            if (lyr.kind === LayerKind.TEXT) {
                textLayers.push(lyr);
            }
        }
    }
    return { groupName: targetGroup ? targetGroup.name : "(không tìm thấy)", layers: textLayers };
}

function getPageKey(docName) {
    return docName.replace(/\.[^\.]+$/, "");
}

function main() {
    if (app.documents.length === 0) {
        alert("Vui lòng mở file PSD/PSB cần cập nhật (1.psb, 2.psb, 3.psd, ..., 9.psb) trước!");
        return;
    }

    var doc = app.activeDocument;
    var pageKey = getPageKey(doc.name);
    var pageInfo = QC_DATA[pageKey];

    if (!pageInfo) {
        alert("File '" + doc.name + "' không có câu thoại nào cần cập nhật!");
        return;
    }

    var found = findTextLayersInDoc(doc);
    if (found.layers.length === 0) {
        alert("Không tìm thấy Text Layer nào trong '" + found.groupName + "' của file " + doc.name);
        return;
    }

    // Mặc định thứ tự Từ Dưới lên Trên trong Group 1 (tương ứng thứ tự đọc 1..N)
    var orderedBottomUp = [];
    for (var i = found.layers.length - 1; i >= 0; i--) {
        orderedBottomUp.push(found.layers[i]);
    }

    var dlg = new Window("dialog", "Áp Dụng QC Google Doc — " + doc.name);
    dlg.orientation = "column";
    dlg.alignChildren = ["fill", "top"];
    dlg.preferredSize.width = 720;

    var infoText = "File: " + doc.name + " | Folder: " + found.groupName +
        " (" + found.layers.length + " Text Layers, dự kiến: " + pageInfo.totalLayers + ")";
    dlg.add("statictext", undefined, infoText);

    var pnlOrder = dlg.add("panel", undefined, "Thứ tự đếm Layer");
    pnlOrder.orientation = "row";
    var rbBottomUp = pnlOrder.add("radiobutton", undefined, "Từ Dưới lên Trên (Mặc định)");
    var rbTopDown = pnlOrder.add("radiobutton", undefined, "Từ Trên xuống Dưới");
    rbBottomUp.value = true;

    var rows = [];
    var pageSize = 4;
    if (pageInfo.edits.length <= pageSize) {
        var pnlOuter = dlg.add("panel", undefined, "Các layer cần cập nhật (" + pageInfo.edits.length + " layer) — Các layer khác giữ nguyên 100%:");
        pnlOuter.orientation = "column";
        pnlOuter.alignChildren = ["fill", "top"];
        addEditRows(pnlOuter, 0, pageInfo.edits.length);
    } else {
        dlg.add("statictext", undefined, "Các layer cần cập nhật (" + pageInfo.edits.length + " layer, chia theo tab để xem hết) — Các layer khác giữ nguyên 100%:");
        var tabs = dlg.add("tabbedpanel");
        tabs.alignChildren = ["fill", "top"];
        for (var start = 0; start < pageInfo.edits.length; start += pageSize) {
            var end = Math.min(start + pageSize, pageInfo.edits.length);
            var tab = tabs.add("tab", undefined, "Mục " + (start + 1) + "–" + end);
            tab.orientation = "column";
            tab.alignChildren = ["fill", "top"];
            addEditRows(tab, start, end);
        }
        tabs.selection = tabs.children[0];
    }

    function addEditRows(container, startIdx, endIdx) {
        for (var e = startIdx; e < endIdx; e++) {
            var ed = pageInfo.edits[e];
            var box = container.add("panel", undefined, "Layer #" + ed.layerIdx + " [" + ed.tag + "]");
            box.orientation = "column";
            box.alignChildren = ["fill", "top"];

            var grpTop = box.add("group");
            grpTop.orientation = "row";
            var chk = grpTop.add("checkbox", undefined, "Áp dụng");
            chk.value = true;
            var lblOld = grpTop.add("statictext", undefined, "");
            lblOld.characters = 65;

            var txtNew = box.add("edittext", [0, 0, 650, 42], ed.text, { multiline: true, scrollable: true });

            rows.push({ edit: ed, chk: chk, lblOld: lblOld, txtNew: txtNew });
        }
    }

    function refreshOldPreview() {
        var list = rbBottomUp.value ? orderedBottomUp : found.layers;
        for (var r = 0; r < rows.length; r++) {
            var idx0 = rows[r].edit.layerIdx - 1;
            if (idx0 >= 0 && idx0 < list.length) {
                var lyr = list[idx0];
                var rawOld = lyr.textItem.contents;
                var flatOld = rawOld.replace(/\r?\n/g, " / ");
                if (flatOld.length > 56) flatOld = flatOld.substring(0, 53) + "...";
                var okMatch = toViUpper(rawOld).indexOf(toViUpper(rows[r].edit.match)) !== -1;
                var allCaps = isLayerAllCaps(lyr);
                rows[r].lblOld.text = (okMatch ? "✅ " : "⚠️ ") + (allCaps ? "[HOA] " : "[Thường] ") + "PSD: \"" + flatOld + "\"";
                rows[r].txtNew.text = allCaps ? toViUpper(rows[r].edit.text) : rows[r].edit.text;
                if (!okMatch) rows[r].chk.value = false;
            } else {
                rows[r].lblOld.text = "⚠️ Không tìm thấy Layer #" + rows[r].edit.layerIdx;
                rows[r].chk.value = false;
            }
        }
    }

    rbBottomUp.onClick = refreshOldPreview;
    rbTopDown.onClick = refreshOldPreview;
    refreshOldPreview();

    var grpBtns = dlg.add("group");
    grpBtns.alignment = "right";
    grpBtns.add("button", undefined, "Áp Dụng Các Mục Đã Chọn", { name: "ok" });
    grpBtns.add("button", undefined, "Hủy", { name: "cancel" });

    if (dlg.show() === 1) {
        var activeList = rbBottomUp.value ? orderedBottomUp : found.layers;
        var updatedCount = 0;

        doc.suspendHistory("Apply QC Edits (Chap 188)", "applySelectedQC()");

        function applySelectedQC() {
            for (var r = 0; r < rows.length; r++) {
                if (!rows[r].chk.value) continue;
                var idx0 = rows[r].edit.layerIdx - 1;
                if (idx0 >= 0 && idx0 < activeList.length) {
                    var newText = rows[r].txtNew.text.replace(/\r?\n/g, "\r");
                    activeList[idx0].textItem.contents = newText;
                    updatedCount++;
                }
            }
        }

        alert("Đã cập nhật " + updatedCount + " Text Layer QC trong " + doc.name + "!\nCác bóng thoại khác được giữ nguyên 100%.");
    }
}

main();

import { app } from "../../scripts/app.js";

function extractExifJsonFromJpeg(buffer) {
    const view = new DataView(buffer);
    if (view.getUint16(0, false) !== 0xFFD8) return null;

    let offset = 2;
    const length = view.byteLength;
    while (offset < length) {
        if (view.getUint8(offset) !== 0xFF) break;
        const marker = view.getUint8(offset + 1);
        if (marker === 0xDA || marker === 0xD9) break;

        const segLen = view.getUint16(offset + 2, false);
        if (marker === 0xE1) {
            const segStart = offset + 4;
            const segBytes = new Uint8Array(buffer, segStart, segLen - 2);
            const text = new TextDecoder("ascii", { fatal: false }).decode(segBytes);
            const markerIdx = text.indexOf("ASCII\0\0\0");
            if (markerIdx !== -1) {
                let jsonStr = text.slice(markerIdx + 8);
                const nullIdx = jsonStr.indexOf("\0");
                if (nullIdx !== -1) jsonStr = jsonStr.slice(0, nullIdx);
                const firstBrace = jsonStr.indexOf("{");
                const lastBrace = jsonStr.lastIndexOf("}");
                if (firstBrace !== -1 && lastBrace !== -1) {
                    try {
                        return JSON.parse(jsonStr.slice(firstBrace, lastBrace + 1));
                    } catch (e) {
                        console.warn("[SaveImageHeouzen] Gagal parse JSON EXIF:", e);
                    }
                }
            }
        }
        offset += 2 + segLen;
    }
    return null;
}

app.registerExtension({
    name: "Heouzen.JpgMetadataDrop",
    async setup() {
        window.addEventListener("drop", async (e) => {
            const files = e.dataTransfer?.files;
            if (!files || files.length === 0) return;

            const file = files[0];
            const name = file.name.toLowerCase();
            if (!name.endsWith(".jpg") && !name.endsWith(".jpeg")) return;

            const buffer = await file.arrayBuffer();
            const data = extractExifJsonFromJpeg(buffer);
            if (!data) return;

            const workflow = data?.extra_pnginfo?.workflow || data?.workflow;
            if (workflow) {
                e.preventDefault();
                e.stopPropagation();
                await app.loadGraphData(workflow);
                console.log("[SaveImageHeouzen] Workflow berhasil dimuat dari JPEG EXIF.");
            }
        }, true);
    },
});

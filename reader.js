// Invoice reader: opens a real PDF or image and finds the supplier, date and total.
//  - Text PDFs: the text is read straight from the file with pdf.js.
//  - Scanned PDFs and photos have no text inside, so the page is turned into an image and read with OCR (Tesseract.js).
// The fields are then found with simple rules ("I alt", "Total amount due", "Beløb at betale" ...), and amounts and dates
// are parsed with the same functions as the Data Cleaner tool. Nothing here knows the right answers.
"use strict";

pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

const READER = (() => {
  const MONTHS = { jan: 1, januar: 1, january: 1, feb: 2, februar: 2, february: 2, mar: 3, marts: 3, march: 3, apr: 4, april: 4,
    maj: 5, may: 5, jun: 6, juni: 6, june: 6, jul: 7, juli: 7, july: 7, aug: 8, august: 8, sep: 9, sept: 9, september: 9,
    okt: 10, oct: 10, oktober: 10, october: 10, nov: 11, november: 11, dec: 12, december: 12 };

  // From the Data Cleaner tool (index.html in nihin22/data-cleaner)
  function parseNumber(s, mode) {
    let t = String(s).trim().toLowerCase();
    if (!t) return null;
    let neg = false;
    if (/^\(.*\)$/.test(t)) { neg = true; t = t.slice(1, -1); }
    t = t.replace(/(dkk|kr\.?|eur|usd|€|\$|£)/g, "").replace(/[\s ']/g, "");
    if (t.endsWith("-")) { neg = true; t = t.slice(0, -1); }
    if (t.startsWith("-")) { neg = !neg; t = t.slice(1); }
    if (!/^[\d.,]+$/.test(t) || !/\d/.test(t)) return null;
    const lastDot = t.lastIndexOf("."), lastComma = t.lastIndexOf(",");
    let dec = null;
    if (mode === "comma") dec = ",";
    else if (mode === "point") dec = ".";
    else if (lastDot >= 0 && lastComma >= 0) dec = lastDot > lastComma ? "." : ",";
    else if (lastDot >= 0 || lastComma >= 0) {
      const sepc = lastDot >= 0 ? "." : ",";
      const parts = t.split(sepc);
      dec = (parts.length > 2 || parts[parts.length - 1].length === 3) ? null : sepc;
    }
    const thou = dec === "," ? "." : dec === "." ? "," : null;
    if (thou) t = t.split(thou).join("");
    if (dec) { if (t.split(dec).length > 2) return null; t = t.replace(dec, "."); }
    else t = t.replace(/[.,]/g, "");
    const v = Number(t);
    return Number.isFinite(v) ? (neg ? -v : v) : null;
  }
  function iso(y, m, d) {
    if (y < 100) y += 2000;
    const dt = new Date(Date.UTC(y, m - 1, d));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== m - 1 || dt.getUTCDate() !== d) return null;
    return `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  }

  // Find a date anywhere in a line: 02.03.2026, 02-03-2026, 2. marts 2026, March 2, 2026, 2026-03-02
  function findDate(line) {
    const l = line.toLowerCase().replace(/[—–_]/g, "-");
    // every match in the line is tried, so an address number such as "Kongensgade 1, 5000" does not hide the date
    for (const m of l.matchAll(/(\d{4})-(\d{1,2})-(\d{1,2})/g)) { const d = iso(+m[1], +m[2], +m[3]); if (d) return d; }
    for (const m of l.matchAll(/(\d{1,2})\s?[.\-/]\s?(\d{1,2})\s?[.\-/]\s?(\d{4})/g)) { const d = iso(+m[3], +m[2], +m[1]); if (d) return d; }
    for (const m of l.matchAll(/(\d{1,2})\.?\s+([a-zæøå]+)\.?\s+(\d{4})/g)) if (MONTHS[m[2]]) { const d = iso(+m[3], MONTHS[m[2]], +m[1]); if (d) return d; }
    for (const m of l.matchAll(/([a-z]+)\s+(\d{1,2}),?\s+(\d{4})/g)) if (MONTHS[m[1]]) { const d = iso(+m[3], MONTHS[m[1]], +m[2]); if (d) return d; }
    return null;
  }

  const TOTAL_LABELS = [/beløb at betale/i, /total amount due/i, /amount due/i, /\bi alt\b/i, /total\s*dkk/i, /\btotal\b/i];
  const NOT_TOTAL = /sub\s*total|ekskl|excl|heraf|moms udg/i;
  const STOP = new Set(("couverts faktura fakturanr fakturadato forfaldsdato dato beløb betale betales moms subtotal total alt dkk kunde kr little lab aps kongensgade odense " +
    "bank reg konto cvr invoice number date bill description amount due vat reverse charge the recipient accounted for by denmark tak besøget betalt med kort " +
    "kvit heraf udgør antal faktureres til senest dage efter of to be no inkl ekskl " +
    "januar februar marts april maj juni january february march may june").split(" "));

  function fields(lines) {
    const clean = lines.map(l => l.replace(/\s+/g, " ").trim()).filter(Boolean);
    // Supplier: the first line with real words, without the document title
    const supLine = clean.find(l => /[a-zæøå]{3,}/i.test(l.replace(/\b(faktura|invoice|kvittering)\b/ig, "")));
    const supplier = supLine ? supLine.replace(/\b(FAKTURA|INVOICE)\b/g, "").trim() : "";
    // Total: the first label in priority order, then the last number on that line
    let total = null, totalLine = "";
    for (const re of TOTAL_LABELS) {
      const hit = clean.filter(l => re.test(l) && !NOT_TOTAL.test(l)).pop();
      if (hit) {
        const nums = hit.match(/-?\d[\d.,\s]*\d|\d/g) || [];
        for (let i = nums.length - 1; i >= 0 && total === null; i--) total = parseNumber(nums[i].replace(/\s/g, ""), "auto");
        if (total !== null) { totalLine = hit; break; }
      }
    }
    // Date: a line labelled as a date first, otherwise the first date anywhere
    const dateLine = clean.find(l => /(dato|date)/i.test(l) && findDate(l)) || clean.find(l => findDate(l));
    const date = dateLine ? findDate(dateLine) : null;
    // Words for the classifier: everything that is not a number, an address word or a label
    const words = [...new Set(clean.join(" ").toLowerCase().split(/[^a-zæøå]+/).filter(w => w.length >= 3 && !STOP.has(w)))];
    // Accounting check, as in my invoice case: Danish VAT is 25% of the net amount, i.e. 20% of the total.
    const vatLine = clean.find(l => /(moms|vat)/i.test(l) && !/reverse|0%|cvr|vat no/i.test(l));
    let vat = null;
    if (vatLine) { const nums = vatLine.match(/\d[\d.,]*\d/g) || []; if (nums.length) vat = parseNumber(nums[nums.length - 1], "auto"); }
    const reverse = clean.some(l => /reverse charge/i.test(l));
    const vatOk = reverse ? true : (total !== null && vat !== null) ? Math.abs(total * 0.2 - vat) <= 1 : null;
    // Only call the reading sure when the VAT check passes: an unreadable VAT line goes to a human too.
    const sure = total !== null && date !== null && vatOk === true;
    return { supplier, total, totalLine, date, vat, vatOk, sure, words, text: clean.join("\n") };
  }

  // Group pdf.js text items into lines by their vertical position.
  function linesFromItems(items) {
    const rows = [];
    items.filter(i => i.str.trim()).forEach(i => {
      const y = i.transform[5], x = i.transform[4];
      let row = rows.find(r => Math.abs(r.y - y) < 4);
      if (!row) rows.push(row = { y, parts: [] });
      row.parts.push([x, i.str]);
    });
    return rows.sort((a, b) => b.y - a.y).map(r => r.parts.sort((a, b) => a[0] - b[0]).map(p => p[1]).join(" "));
  }

  let worker = null;
  async function ocr(canvas) {
    if (!worker) worker = await Tesseract.createWorker("dan+eng");
    const { data } = await worker.recognize(canvas);
    return data.text.split("\n");
  }

  async function imageCanvas(src) {
    const img = new Image(); img.crossOrigin = "anonymous"; img.src = src;
    await img.decode();
    const c = document.createElement("canvas"); c.width = img.naturalWidth; c.height = img.naturalHeight;
    c.getContext("2d").drawImage(img, 0, 0); return c;
  }

  // Read one file (a URL or a File the user picked). Returns the fields, how it was read, and a canvas to show.
  async function read(src, name = "") {
    const t0 = performance.now();
    const isPdf = /\.pdf$/i.test(typeof src === "string" ? src : name) || (src.type === "application/pdf");
    let lines, method, canvas;
    if (isPdf) {
      const data = typeof src === "string" ? src : { data: new Uint8Array(await src.arrayBuffer()) };
      const doc = await pdfjsLib.getDocument(data).promise, page = await doc.getPage(1);
      const vp = page.getViewport({ scale: 2 });
      canvas = document.createElement("canvas"); canvas.width = vp.width; canvas.height = vp.height;
      await page.render({ canvasContext: canvas.getContext("2d"), viewport: vp }).promise;
      const tc = await page.getTextContent(), text = tc.items.map(i => i.str).join("");
      if (text.replace(/\s/g, "").length > 20) { lines = linesFromItems(tc.items); method = "text layer (pdf.js)"; }
      else { lines = await ocr(canvas); method = "OCR of a scanned PDF (Tesseract)"; }
    } else {
      canvas = await imageCanvas(typeof src === "string" ? src : URL.createObjectURL(src));
      lines = await ocr(canvas); method = "OCR of a photo (Tesseract)";
    }
    return { ...fields(lines), method, ms: Math.round(performance.now() - t0), canvas };
  }

  return { read, fields, parseNumber };
})();

const verseDialog = document.getElementById("verse-dialog");
const imageDialog = document.getElementById("image-dialog");
const imageControls = document.getElementById("image-controls");
const imageField = name => document.getElementById(`image-${name}`);
const preview = document.getElementById("verse-preview");
let selectedVerse;
let verseTrigger;

function openVerseActions(selection) {
  selectedVerse = selection;
  verseTrigger = document.activeElement;
  const reference = document.getElementById("verse-reference");
  reference.textContent = `${selection.citation} · ${selection.edition}`;
  reference.dir = "auto";
  const quote = document.getElementById("selected-verse");
  quote.textContent = selection.verse;
  quote.lang = selection.lang;
  document.getElementById("copy-status").textContent = "";
  document.getElementById("manual-copy").hidden = true;
  verseDialog.showModal();
}

async function copySelection(text, label) {
  const message = document.getElementById("copy-status");
  const field = document.getElementById("manual-copy");
  field.hidden = true;
  try {
    await navigator.clipboard.writeText(text);
    message.textContent = `${label} copied.`;
  } catch {
    field.value = text;
    field.hidden = false;
    field.focus();
    field.select();
    const copied = document.execCommand("copy");
    field.hidden = copied;
    message.textContent = copied ? `${label} copied.` : "Copy the selected text using your device’s copy command.";
  }
}

document.getElementById("copy-verse").onclick = () => copySelection(selectedVerse.verse, "Verse");
document.getElementById("copy-citation").onclick = () => copySelection(selectedVerse.citation, "Citation");
document.getElementById("create-image").onclick = () => {
  verseDialog.close();
  imageDialog.showModal();
  drawVerseImage();
};
imageDialog.addEventListener("close", () => verseTrigger?.focus({ preventScroll: true }));

function wrapCanvasText(context, text, maxWidth) {
  const graphemes = typeof Intl.Segmenter === "function"
    ? new Intl.Segmenter(undefined, { granularity: "grapheme" }) : null;
  const lines = [];
  for (const paragraph of text.split(/\r?\n/)) {
    let line = "";
    for (const word of paragraph.trim().split(/\s+/)) {
      const candidate = line ? `${line} ${word}` : word;
      if (context.measureText(candidate).width <= maxWidth) {
        line = candidate;
        continue;
      }
      if (line) lines.push(line);
      line = "";
      const units = graphemes ? Array.from(graphemes.segment(word), item => item.segment) : Array.from(word);
      for (const unit of units) {
        if (line && context.measureText(line + unit).width > maxWidth) {
          lines.push(line);
          line = "";
        }
        line += unit;
      }
    }
    lines.push(line);
  }
  return lines;
}

function drawVerseImage() {
  const preset = imageField("size").value;
  const custom = preset === "custom";
  const dimensions = document.getElementById("custom-dimensions");
  dimensions.hidden = !custom;
  imageField("width").disabled = !custom;
  imageField("height").disabled = !custom;
  const highlight = imageField("highlight").checked;
  imageField("highlight-color").disabled = !highlight;
  const [width, height] = custom
    ? [imageField("width").valueAsNumber, imageField("height").valueAsNumber]
    : preset.split("x").map(Number);
  const valid = [width, height].every(value => Number.isInteger(value) && value >= 256 && value <= 4096);
  document.getElementById("download-image").disabled = !valid;
  imageField("status").textContent = valid ? `${width} × ${height} px` : "Enter dimensions between 256 and 4096 pixels.";
  preview.hidden = !valid;
  if (!valid) return false;

  preview.width = width;
  preview.height = height;
  preview.lang = selectedVerse.lang;
  preview.setAttribute("aria-label", `${selectedVerse.citation} verse image preview`);
  const context = preview.getContext("2d");
  const transparent = imageField("transparent").checked;
  const gradient = imageField("gradient").checked;
  const showCitation = imageField("show-citation").checked;
  imageField("background").disabled = transparent;
  imageField("gradient").disabled = transparent;
  imageField("gradient-color").disabled = transparent || !gradient;
  for (const name of ["show-version", "citation-color", "citation-size", "citation-style", "reference-position", "gap"]) imageField(name).disabled = !showCitation;
  imageField("border-color").disabled = !imageField("border").checked;
  if (!transparent) {
    context.fillStyle = imageField("background").value;
    if (gradient) {
      const fill = context.createLinearGradient(0, 0, width, height);
      fill.addColorStop(0, imageField("background").value);
      fill.addColorStop(1, imageField("gradient-color").value);
      context.fillStyle = fill;
    }
    context.fillRect(0, 0, width, height);
  }
  const shortEdge = Math.min(width, height);
  const pad = shortEdge * Number(imageField("padding").value) / 100;
  if (imageField("border").checked) {
    const inset = pad * .35;
    context.strokeStyle = imageField("border-color").value;
    context.lineWidth = Math.max(1, shortEdge * .003);
    context.strokeRect(inset, inset, width - 2 * inset, height - 2 * inset);
  }
  const maxWidth = width - 2 * pad;
  const font = imageField("font").value;
  const foreground = imageField("foreground").value;
  const alignment = imageField("align").value;
  const rtl = selectedVerse.direction === "rtl";
  context.direction = selectedVerse.direction;
  context.textAlign = alignment;
  context.textBaseline = "middle";
  const x = alignment === "center" ? width / 2 : (alignment === "start") !== rtl ? pad : width - pad;
  const citation = imageField("show-version").checked && selectedVerse.edition
    ? `${selectedVerse.citation} · ${selectedVerse.edition}` : selectedVerse.citation;
  const verseStyle = imageField("verse-style").value;
  const citationStyle = imageField("citation-style").value;
  let fontSize = shortEdge * .072 * Number(imageField("text-size").value) / 100;
  let metrics;
  do {
    context.font = `${verseStyle} ${fontSize}px ${font}`;
    const lines = wrapCanvasText(context, selectedVerse.verse, maxWidth);
    const lineHeight = fontSize * Number(imageField("line-spacing").value) / 100;
    const citationSize = fontSize * Number(imageField("citation-size").value) / 100;
    context.font = `${citationStyle} ${citationSize}px ${font}`;
    const citationLines = showCitation ? wrapCanvasText(context, citation, maxWidth) : [];
    const citationHeight = citationSize * 1.35;
    const gap = showCitation ? fontSize * Number(imageField("gap").value) / 100 : 0;
    const blockHeight = lines.length * lineHeight + gap + citationHeight * citationLines.length;
    metrics = { lines, lineHeight, citationSize, citationLines, citationHeight, gap, blockHeight };
    if (blockHeight <= height - 2 * pad || fontSize <= 1) break;
    fontSize *= .9;
  } while (true);

  const { lines, lineHeight, citationSize, citationLines, citationHeight, gap, blockHeight } = metrics;
  const vertical = imageField("vertical").value;
  let y = vertical === "top" ? pad : vertical === "bottom" ? height - pad - blockHeight : (height - blockHeight) / 2;
  const drawCitation = () => {
    context.font = `${citationStyle} ${citationSize}px ${font}`;
    context.fillStyle = imageField("citation-color").value;
    for (const line of citationLines) {
      context.fillText(line, x, y + citationHeight / 2, maxWidth);
      y += citationHeight;
    }
  };
  const citationFirst = imageField("reference-position").value === "before";
  if (citationFirst) {
    drawCitation();
    y += gap;
  }
  context.font = `${verseStyle} ${fontSize}px ${font}`;
  for (const line of lines) {
    const center = y + lineHeight / 2;
    if (highlight && line) {
      const width = Math.min(context.measureText(line).width, maxWidth);
      const left = alignment === "center" ? x - width / 2 : x === pad ? x : x - width;
      const inset = fontSize * .12;
      context.fillStyle = imageField("highlight-color").value;
      context.fillRect(left - inset, center - fontSize * .55, width + 2 * inset, fontSize * 1.1);
    }
    context.fillStyle = foreground;
    context.fillText(line, x, center, maxWidth);
    y += lineHeight;
  }
  if (!citationFirst) {
    y += gap;
    drawCitation();
  }
  return true;
}

imageField("theme-colors")?.addEventListener("click", () => {
  const style = getComputedStyle(document.documentElement);
  const hex = name => {
    const color = style.getPropertyValue(name).trim();
    return /^#[0-9a-f]{6}$/i.test(color) ? color : null;
  };
  imageField("background").value = hex("--bg") || imageField("background").defaultValue;
  imageField("foreground").value = hex("--ink") || imageField("foreground").defaultValue;
  imageField("citation-color").value = hex("--ink") || imageField("citation-color").defaultValue;
  imageField("border-color").value = hex("--accent") || imageField("border-color").defaultValue;
  imageField("gradient-color").value = hex("--surface") || imageField("gradient-color").defaultValue;
  imageField("highlight-color").value = hex("--soft") || hex("--surface") || imageField("highlight-color").defaultValue;
  drawVerseImage();
});

imageField("reset").addEventListener("click", () => {
  imageControls.reset();
  drawVerseImage();
});
imageControls.addEventListener("input", drawVerseImage);
imageControls.addEventListener("submit", event => {
  event.preventDefault();
  if (!drawVerseImage()) return;
  const name = `${selectedVerse.citation.replace(/[\s:/]+/g, "-")}-${selectedVerse.edition}.png`;
  preview.toBlob(blob => {
    if (!blob) {
      imageField("status").textContent = "Could not export the image.";
      return;
    }
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }, "image/png");
});

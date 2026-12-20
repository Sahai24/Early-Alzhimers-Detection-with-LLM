import sys, pypdfium2 as pdfium
from PIL import Image
ims = [p.render(scale=float(sys.argv[3])).to_pil() for p in pdfium.PdfDocument(sys.argv[1])]
cols, rows = int(sys.argv[4]), int(sys.argv[5]); w, h = ims[0].size; n = cols * rows
for s in range(0, len(ims), n):
    chunk = ims[s:s + n]; sheet = Image.new("RGB", (w * cols, h * ((len(chunk) + cols - 1) // cols)), "#777")
    for i, im in enumerate(chunk): sheet.paste(im.resize((w - 6, h - 6)), ((i % cols) * w + 3, (i // cols) * h + 3))
    sheet.save(f"{sys.argv[2]}_{s // n}.png")
print("pages", len(ims))

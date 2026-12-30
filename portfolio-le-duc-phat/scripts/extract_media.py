import io
import os
import re
import zlib
from PIL import Image

ROOT = r"C:\Users\letho\.gemini\antigravity\scratch\portfolio-le-duc-phat"


def extract_pdf_xobject_images(pdf_path, out_dir, prefix):
    os.makedirs(out_dir, exist_ok=True)
    data = open(pdf_path, "rb").read()
    # Match PDF indirect objects containing /Subtype /Image
    obj_pattern = re.compile(rb"(\d+)\s+0\s+obj\s*<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream", re.S)
    extracted = []
    idx = 0
    for m in obj_pattern.finditer(data):
        obj_id = m.group(1).decode("ascii", errors="ignore")
        header = m.group(2)
        stream = m.group(3)
        if b"/Subtype /Image" not in header and b"/Subtype/Image" not in header:
            continue
        # Skip SMask alpha masks (DeviceGray 1-channel small/mask)
        if b"/ImageMask true" in header:
            continue
        w_m = re.search(rb"/Width\s+(\d+)", header)
        h_m = re.search(rb"/Height\s+(\d+)", header)
        if not w_m or not h_m:
            continue
        w, h = int(w_m.group(1)), int(h_m.group(1))
        if w < 150 or h < 100:
            continue

        cs = b"RGB"
        if b"/DeviceGray" in header:
            cs = b"L"
        elif b"/DeviceCMYK" in header:
            cs = b"CMYK"

        idx += 1
        out_path = os.path.join(out_dir, f"{prefix}_{idx:02d}_obj{obj_id}_{w}x{h}.png")

        if b"/DCTDecode" in header:
            try:
                img = Image.open(io.BytesIO(stream))
                img.save(out_path)
                extracted.append((out_path, img.size))
                continue
            except Exception as e:
                print(f"DCT failed obj {obj_id}: {e}")
                continue

        if b"/FlateDecode" in header:
            try:
                raw = zlib.decompress(stream)
            except Exception as e:
                print(f"Flate failed obj {obj_id}: {e}")
                continue

            mode = "RGB" if cs == b"RGB" else ("L" if cs == b"L" else "CMYK")
            bpp = 3 if mode == "RGB" else (1 if mode == "L" else 4)
            expected = w * h * bpp
            if len(raw) == expected:
                img = Image.frombytes(mode, (w, h), raw)
                img.save(out_path)
                extracted.append((out_path, img.size))
            else:
                # Check if PNG predictor (filter byte per row)
                if len(raw) == h * (w * bpp + 1):
                    # Apply PNG row unfiltering
                    stride = w * bpp
                    out = bytearray(h * stride)
                    prev = bytearray(stride)
                    pos = 0
                    for r in range(h):
                        ftype = raw[pos]
                        pos += 1
                        row = bytearray(raw[pos : pos + stride])
                        pos += stride
                        if ftype == 1:  # Sub
                            for i in range(bpp, stride):
                                row[i] = (row[i] + row[i - bpp]) & 0xFF
                        elif ftype == 2:  # Up
                            for i in range(stride):
                                row[i] = (row[i] + prev[i]) & 0xFF
                        elif ftype == 3:  # Average
                            for i in range(stride):
                                left = row[i - bpp] if i >= bpp else 0
                                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
                        elif ftype == 4:  # Paeth
                            for i in range(stride):
                                a = row[i - bpp] if i >= bpp else 0
                                b = prev[i]
                                c = prev[i - bpp] if i >= bpp else 0
                                p = a + b - c
                                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                                row[i] = (row[i] + pr) & 0xFF
                        out[r * stride : (r + 1) * stride] = row
                        prev = row
                    img = Image.frombytes(mode, (w, h), bytes(out))
                    img.save(out_path)
                    extracted.append((out_path, img.size))
                else:
                    print(f"Size mismatch obj {obj_id}: got {len(raw)}, expected {expected} ({w}x{h} {mode})")
    return extracted


if __name__ == "__main__":
    b4 = extract_pdf_xobject_images(
        os.path.join(ROOT, "assets", "docs", "B4_BaoCaoCaNhan_HopTacTrucTuyen_LeDucPhat.pdf"),
        os.path.join(ROOT, "assets", "images", "b4"),
        "trello",
    )
    print("B4 extracted:", b4)

    b3 = extract_pdf_xobject_images(
        os.path.join(ROOT, "assets", "docs", "B3_PhuLuc_MinhChung_Prompt.pdf"),
        os.path.join(ROOT, "assets", "images", "b3"),
        "prompt",
    )
    print("B3 extracted:", len(b3), b3[:6])

    b5 = extract_pdf_xobject_images(
        os.path.join(ROOT, "assets", "docs", "B5_Infographic_CaPheVietNam.pdf"),
        os.path.join(ROOT, "assets", "images", "b5"),
        "phin",
    )
    print("B5 extracted:", b5)

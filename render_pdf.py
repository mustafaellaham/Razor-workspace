import fitz
import sys

pdf_paths = [
    r"C:\VUMATEL drive\all planning Huawei Vumatel drive=====\Makeketela Zone 1\01 Revision Planning\03 LLD\02 Aggregation_Overview\VTL_HHS_MKK_Z01_(Makeketela)_AG04_Overview_Rev_0.01.pdf",
    r"C:\VUMATEL drive\all planning Huawei Vumatel drive=====\Megoring Zone 2\01 Revision Planning\03 LLD\02 Aggregation_Overview\VTC_HHS_MGR_Z02_Aggregation Overview_AG05_REV_0.01.pdf",
]

output_dir = r"C:\Users\qsp\.kimi_openclaw\workspace\chat-attachments"

for i, pdf_path in enumerate(pdf_paths):
    try:
        doc = fitz.open(pdf_path)
        page = doc[0]  # first page
        pix = page.get_pixmap(dpi=200)
        output_path = f"{output_dir}\\pdf_render_{i+1}.png"
        pix.save(output_path)
        print(f"Saved: {output_path} ({pix.width}x{pix.height})")
        doc.close()
    except Exception as e:
        print(f"Error with {pdf_path}: {e}")

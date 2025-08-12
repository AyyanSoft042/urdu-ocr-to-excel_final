import streamlit as st
import pytesseract
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
import pandas as pd
import io
import shutil, os

# Try to locate tesseract automatically
tesseract_path = shutil.which("tesseract")
if not tesseract_path:
    win_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(win_path):
        tesseract_path = win_path

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

st.set_page_config(page_title="Urdu Image to Excel OCR", layout="centered")
st.title("📄 Urdu Image to Excel OCR Tool")

if not tesseract_path:
    st.warning("""⚠ Tesseract OCR انسٹال نہیں ملا۔
براہ کرم:
- Windows: https://github.com/UB-Mannheim/tesseract/wiki سے انسٹال کریں، PATH میں شامل کریں۔
- Ubuntu/Debian: sudo apt-get install -y tesseract-ocr tesseract-ocr-urd
- Mac: brew install tesseract اور urd traineddata انسٹال کریں۔
""")

uploaded_file = st.file_uploader("📤 تصویر اپ لوڈ کریں (jpg, png)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    try:
        image = Image.open(uploaded_file).convert("RGB")
    except Exception as e:
        st.error("❌ فائل کھولنے میں مسئلہ: " + str(e))
        image = None

    if image is not None:
        st.image(image, caption="Uploaded Image", use_container_width=True)

        # Preprocessing for better OCR
        processed_img = image.convert("L")  # Grayscale
        processed_img = ImageOps.invert(processed_img)  # Invert for better contrast if needed
        enhancer = ImageEnhance.Contrast(processed_img)
        processed_img = enhancer.enhance(2.0)  # Increase contrast
        processed_img = processed_img.filter(ImageFilter.MedianFilter())  # Reduce noise

        st.subheader("🖼 Preprocessed Image (OCR Input)")
        st.image(processed_img, caption="Processed for OCR", use_container_width=True)

        try:
            with st.spinner("📖 اردو اور انگریزی متن پڑھا جا رہا ہے..."):
                extracted_text = pytesseract.image_to_string(processed_img, lang="urd+eng")
        except pytesseract.TesseractNotFoundError:
            st.error("❌ Tesseract executable نہیں ملا۔")
            extracted_text = ""
        except Exception as e:
            st.error("❌ OCR کے دوران خرابی: " + str(e))
            extracted_text = ""

        st.subheader("📜 Extracted Text")
        if extracted_text.strip():
            st.text(extracted_text)

            # Clean lines & remove empty
            lines = [ln.strip() for ln in extracted_text.splitlines() if ln.strip()]
            df = pd.DataFrame(lines, columns=["Extracted Text"])

            st.subheader("🔍 Preview (first 20 rows)")
            st.dataframe(df.head(20))

            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                df.to_excel(writer, index=False, sheet_name="OCR_Data")
            output.seek(0)

            st.download_button(
                label="📥 Download as Excel",
                data=output.getvalue(),
                file_name="ocr_output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("ℹ کوئی متن حاصل نہیں ہوا۔ یقینی بنائیں کہ urd traineddata انسٹال ہے اور تصویر واضح ہے۔")

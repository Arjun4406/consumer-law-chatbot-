import fitz

doc = fitz.open(r"C:\Users\ARJUN KUMAR\OneDrive\Desktop\LegalRagAssistant\The Consumer Protection Act, 2019\The Consumer Protection Act, 2019.pdf")

extracted_text = ""

for page in doc:
    extracted_text += page.get_text() + "\n"

# Save extracted text
with open("Raw_text.txt", "w", encoding="utf-8") as file:
    file.write(extracted_text)

doc.close()

print("Text extracted and saved successfully!")
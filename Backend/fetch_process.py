import os
import json
import random
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import string
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from reportlab.pdfgen import canvas
from openai import AzureOpenAI
 
load_dotenv()
 
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)
 
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
 
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text
 
def generate_random_lc_number(length=10):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
 
def call_azure_openai(prompt):
    response = client.chat.completions.create(
        model=DEPLOYMENT_NAME,
        messages=[
            {"role": "system", "content": "You are an expert document processor."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=1500
    )
    return response.choices[0].message.content
 
from reportlab.lib.pagesizes import A4
 
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
 
def generate_pdf(output_path, content):
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    margin = 40
    max_width = width - 2 * margin
    text_object = c.beginText(margin, height - margin)
 
    line_height = 14  # Space between lines
    max_lines_per_page = int((height - 2 * margin) / line_height)
    line_count = 0
    font_name = "Helvetica"
    font_size = 12
    c.setFont(font_name, font_size)
 
    for paragraph in content.split('\n'):
        words = paragraph.split(' ')
        current_line = ""
        for word in words:
            test_line = f"{current_line} {word}".strip()
            # Check width of test_line
            if c.stringWidth(test_line, font_name, font_size) <= max_width:
                current_line = test_line
            else:
                text_object.textLine(current_line)
                line_count += 1
                if line_count >= max_lines_per_page:
                    c.drawText(text_object)
                    c.showPage()
                    c.setFont(font_name, font_size)
                    text_object = c.beginText(margin, height - margin)
                    line_count = 0
                current_line = word
        # Add last part of the paragraph
        text_object.textLine(current_line)
        line_count += 1
        if line_count >= max_lines_per_page:
            c.drawText(text_object)
            c.showPage()
            c.setFont(font_name, font_size)
            text_object = c.beginText(margin, height - margin)
            line_count = 0
 
    c.drawText(text_object)
    c.save()
 
 
 
def process_document(form_data_json, contract_path, output_dir):
    form_data = json.loads(form_data_json)
    contract_text = extract_text_from_pdf(contract_path)
 
    # Generate random LC number
    lc_number = generate_random_lc_number()
 
    prompt = f""" LC Number: {lc_number}
Form Data: {json.dumps(form_data, indent=2)}
Contract Text: {contract_text}
 
Based on the above form data, contract text, and LC Number, generate a filled Letter of Credit in plain text format, extracting and combining necessary fields. Ensure the LC Number is included in the generated document.
Use the additional details section in the contract to summarise the terms and conditions , use the fields after the text NOW THEREFORE, the following terms and conditions are agreed upon by both parties as reference for the additional details and terms and condition as its very important so summarise those parts and show in the output."""
 
    lc_text = call_azure_openai(prompt)
    print("Generated LC Text:", lc_text)  # Debugging line
 
    # Save generated PDF
    output_pdf_path = os.path.join(output_dir, "Generated_LC.pdf")
    generate_pdf(output_pdf_path, lc_text)
 
    # Prepare the payload JSON that was sent
    payload_json = {
        # "lc_number": lc_number,
        # "form_data": form_data,
        # "contract_text": contract_text,
        # "prompt": prompt,
        "generated_lc_text": lc_text
    }
 
    return payload_json 

def summarize_contract(contract_path: str) -> str:
    contract_text = extract_text_from_pdf(contract_path)
 
    prompt = f"""
    You are an expert contract summarizer.
 
    Summarize the following contract document in a clean, readable format,
    focusing on key sections like parties, dates, obligations, terms, and signatures.
   
    Output should be plain text with proper line breaks and clear structure.
    Avoid markdown or escaped characters (like \\n).
 
    Example output format:
 
    International Exclusive Agency Agreement Summary
 
    Parties Involved:
    - HC Pvt, Ltd., California, USA
    - Shivkasi Computers Pvt, Ltd., Chennai, India
 
    Date and Location:
    - August 9, 2025, Chennai, India
 
    Key Terms:
    1. Appointment and Term: ...
    2. Obligations of the Parties: ...
    ...
 
    Summary:
    <clean readable plain text summary>
 
    Contract Content:
    {contract_text}
    """
 
    summary = call_azure_openai(prompt)
 
    return summary.strip() 
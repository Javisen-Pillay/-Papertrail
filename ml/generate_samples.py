from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont

Path("samples").mkdir(exist_ok=True)

invoice = """
INVOICE

Invoice Number: INV-2027-001

Bill To: Maple Consulting

Software development services

Total Amount Due: $1,250

Payment required within 30 days.
"""

document = pymupdf.open()
page = document.new_page()

page.insert_text(
    (50, 70),
    invoice,
    fontsize=14,
)

document.save("samples/invoice.pdf")
document.close()

image = Image.new(
    "RGB",
    (1200, 600),
    "white",
)

draw = ImageDraw.Draw(image)

font = ImageFont.load_default(size=30)

receipt = """
PAYMENT RECEIPT

Customer: Nova Technologies

Amount Paid: $450

Payment Method: Credit Card

Thank you for your purchase.
"""

draw.multiline_text(
    (50, 40),
    receipt,
    fill="black",
    font=font,
    spacing=15,
)

image.save("samples/receipt.png")

scanned = pymupdf.open()
page = scanned.new_page(
    width=600,
    height=300,
)

page.insert_image(
    page.rect,
    filename="samples/receipt.png",
)

scanned.save("samples/scanned_receipt.pdf")
scanned.close()

Path("samples/contract.txt").write_text(
    "SERVICE AGREEMENT\n"
    "Both parties agree to the terms and conditions.\n"
    "Termination requires written notice.",
    encoding="utf-8",
)

print("Sample documents generated successfully!")

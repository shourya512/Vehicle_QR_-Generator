from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import os
from qr_generator import generate_qr

# 1. SINGLE VEHICLE REPORT
def generate_pdf(vehicle):
    filename = f"report_{vehicle[0]}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    
    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "Vehicle Information Report")
    
    # Vehicle Details
    c.setFont("Helvetica", 12)
    c.drawString(100, 710, f"Vehicle ID: {vehicle[0]}")
    c.drawString(100, 690, f"Chassis: {vehicle[1]}")
    c.drawString(100, 670, f"Engine: {vehicle[2]}")
    c.drawString(100, 650, f"Registration: {vehicle[3]}")
    c.drawString(100, 630, f"Model: {vehicle[5]}")
    c.drawString(100, 610, f"File No: {vehicle[6]}")
    c.drawString(100, 590, f"Seizing Date: {vehicle[7]}")
    
    # Add QR Code to the report
    qr_path = generate_qr(vehicle[0])
    c.drawImage(qr_path, 400, 600, width=1.5*inch, height=1.5*inch)
    
    c.save()
    
    # Clean up the temporary QR image
    if os.path.exists(qr_path):
        os.remove(qr_path)
        
    return filename

# 2. BULK QR EXPORT
def generate_bulk_qr_pdf(vehicles, filename="bulk_qrs.pdf"):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    cols = 2
    rows = 3
    margin = 0.5 * inch
    qr_size = 2.5 * inch
    padding_x = 1.0 * inch
    padding_y = 0.8 * inch
    
    x_start = margin + 0.5 * inch
    y_start = height - margin - qr_size
    
    count = 0
    for vehicle in vehicles:
        if count > 0 and count % (cols * rows) == 0:
            c.showPage()
            y_start = height - margin - qr_size
            
        col = (count % (cols * rows)) % cols
        row = (count % (cols * rows)) // cols
        
        x_pos = x_start + (col * (qr_size + padding_x))
        y_pos = y_start - (row * (qr_size + padding_y))
        
        # This now works because filename is optional in generate_qr!
        qr_img_path = generate_qr(vehicle[0])
        
        c.drawImage(qr_img_path, x_pos, y_pos, width=qr_size, height=qr_size)
        
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(x_pos + (qr_size/2), y_pos - 0.2*inch, f"REG: {vehicle[3]}")
        c.setFont("Helvetica", 10)
        c.drawCentredString(x_pos + (qr_size/2), y_pos - 0.4*inch, f"Model: {vehicle[5]}")
        
        count += 1
        if os.path.exists(qr_img_path):
            os.remove(qr_img_path)

    c.save()
    return filename
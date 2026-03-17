import qrcode
import os

def generate_qr(data, filename=None):
    # If no filename is provided, create one based on the data
    if filename is None:
        filename = f"qr_{data}.png"
        
    qr = qrcode.make(data)
    qr.save(filename)
    return filename
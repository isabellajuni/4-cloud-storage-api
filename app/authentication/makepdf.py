from reportlab.pdfgen import canvas

for i in [1, 2]:
    c = canvas.Canvas(f"file{i}.pdf")
    c.drawString(100, 750, f"Hola, soy el PDF {i}")
    c.save()

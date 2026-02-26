import os
import io
import uuid
import qrcode
from datetime import datetime
from django.conf import settings
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import colors

from django.urls import reverse

def generate_verification_code():
    return uuid.uuid4().hex

def generate_qr_image(verification_code):
    verification_url = f"{settings.SITE_URL.rstrip('/')}{reverse('results:verify_certificate', kwargs={'code': verification_code})}"
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(verification_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf

def generate_certificate_pdf(result, signature_path=None, logo_path=None):
    cert_dir = os.path.join(settings.MEDIA_ROOT, "certificates")
    os.makedirs(cert_dir, exist_ok=True)
    username = result.student.get_username().replace(' ', '_')
    course_slug = result.course.title.replace(' ', '_')[:60]
    filename = f"{username}_{course_slug}_{result.id}.pdf"
    filepath = os.path.join(cert_dir, filename)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                            rightMargin=25, leftMargin=25, topMargin=25, bottomMargin=25)
    styles = getSampleStyleSheet()
    story = []

    if logo_path and os.path.exists(logo_path):
        img = Image(logo_path, width=100, height=40)
        img.hAlign = 'LEFT'
        story.append(img)
        story.append(Spacer(1, 10))

    title_style = ParagraphStyle(
        'title',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        fontSize=28,
        leading=32,
        textColor=colors.darkblue
    )
    story.append(Spacer(1, 10))
    story.append(Paragraph("CERTIFICATE OF COMPLETION", title_style))
    story.append(Spacer(1, 12))

    normal_center = ParagraphStyle('nc', parent=styles['Normal'], alignment=TA_CENTER, fontSize=14)
    left = ParagraphStyle('left', parent=styles['Normal'], alignment=TA_LEFT, fontSize=12)
    story.append(Spacer(1, 8))
    story.append(Paragraph(f"<b>This is to certify that</b>", normal_center))
    story.append(Spacer(1,6))
    story.append(Paragraph(f"<b style='font-size:18pt'>{result.student.get_full_name() or result.student.get_username()}</b>", normal_center))
    story.append(Spacer(1,8))
    story.append(Paragraph(f"has successfully completed the course", normal_center))
    story.append(Spacer(1,6))
    story.append(Paragraph(f"<b style='font-size:16pt'>{result.course.title}</b>", normal_center))
    story.append(Spacer(1,12))

    details = [
        ['Score', f"{result.total_score:.1f}%"],
        ['Grade', f"{result.grade or 'N/A'}"],
        ['Completed On', f"{result.date_completed or datetime.today().date()}"],
    ]
    t = Table(details, colWidths=[120*mm/3, 120*mm/3])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.whitesmoke),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('BOX', (0,0), (-1,-1), 0.5, colors.grey),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))

    sig_table_data = []
    if signature_path and os.path.exists(signature_path):
        sig_img = Image(signature_path, width=120, height=40)
        sig_table_data.append([sig_img, f"<b>{result.course.teacher.get_full_name() or result.course.teacher.username}</b><br/>Course Instructor"])
    else:
        sig_table_data.append(["", f"<b>{result.course.teacher.get_full_name() or result.course.teacher.username}</b><br/>Course Instructor"])

    sig_table = Table(sig_table_data, colWidths=[120*mm/2, 120*mm/2])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'CENTER'),
        ('LEFTPADDING',(0,0),(-1,-1),10),
        ('RIGHTPADDING',(0,0),(-1,-1),10),
    ]))
    story.append(sig_table)
    story.append(Spacer(1, 24))

    if getattr(result, 'verification_code', None):
        qr_buf = generate_qr_image(result.verification_code)
        qr_img = Image(qr_buf, width=80, height=80)
        qr_table = Table([[qr_img, Paragraph(f"Verify certificate at <br/>{settings.SITE_URL.rstrip('/')}/results/verify/{result.verification_code}", left)]],
                         colWidths=[80, 350])
        qr_table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        story.append(qr_table)

    footer_style = ParagraphStyle('footer', parent=styles['Normal'], alignment=TA_CENTER, fontSize=9, textColor=colors.grey)
    story.append(Spacer(1,12))
    story.append(Paragraph("This certificate is electronically generated and verifiable using the QR code above.", footer_style))

    doc.build(story)

    with open(filepath, 'wb') as f:
        f.write(buffer.getvalue())
    buffer.close()

    return f"certificates/{filename}"

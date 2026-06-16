from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO


def generate_ticket_pdf(booking_data: dict) -> BytesIO:
    """Generate a professional PDF ticket"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=30, bottomMargin=30,
                            leftMargin=40, rightMargin=40)

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Title'],
        fontSize=22, textColor=colors.HexColor('#1a237e'),
        spaceAfter=6, alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    subtitle_style = ParagraphStyle(
        'Subtitle', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#5c6bc0'),
        alignment=TA_CENTER, spaceAfter=20
    )

    section_style = ParagraphStyle(
        'Section', parent=styles['Heading2'],
        fontSize=13, textColor=colors.HexColor('#283593'),
        spaceBefore=15, spaceAfter=8,
        fontName='Helvetica-Bold'
    )

    normal_style = ParagraphStyle(
        'CustomNormal', parent=styles['Normal'],
        fontSize=10, leading=14
    )

    elements = []

    # ── HEADER ──
    elements.append(Paragraph("🚆 Railway Reservation System", title_style))
    elements.append(Paragraph("E-Ticket / Booking Confirmation", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1a237e')))
    elements.append(Spacer(1, 15))

    # ── BOOKING DETAILS ──
    elements.append(Paragraph("Booking Details", section_style))

    booking_info = [
        ["PNR Number:", booking_data.get("pnr", "N/A"),
         "Booking ID:", str(booking_data.get("id", "N/A"))],
        ["Booking Date:", booking_data.get("booking_date", "N/A"),
         "Status:", booking_data.get("status", "N/A")],
    ]

    t = Table(booking_info, colWidths=[100, 150, 100, 150])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#37474f')),
        ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#37474f')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    # ── TRAIN DETAILS ──
    elements.append(Paragraph("Train Details", section_style))

    train = booking_data.get("train", {})
    train_info = [
        ["Train:", f"{train.get('train_name', 'N/A')} ({train.get('train_number', 'N/A')})"],
        ["Route:", f"{train.get('source', 'N/A')} → {train.get('destination', 'N/A')}"],
        ["Travel Date:", booking_data.get("travel_date", "N/A")],
        ["Departure:", train.get("departure_time", "N/A")],
        ["Arrival:", train.get("arrival_time", "N/A")],
    ]

    t2 = Table(train_info, colWidths=[100, 400])
    t2.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#37474f')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(t2)
    elements.append(Spacer(1, 10))

    # ── PASSENGER DETAILS ──
    elements.append(Paragraph("Passenger Details", section_style))

    passenger_headers = ["S.No", "Name", "Age", "Seat Number", "Coach", "Status"]
    passenger_rows = [passenger_headers]

    for idx, p in enumerate(booking_data.get("passengers", []), 1):
        passenger_rows.append([
            str(idx),
            p.get("name", "N/A"),
            str(p.get("age", "N/A")),
            p.get("seat_number", "N/A"),
            p.get("coach", "N/A"),
            p.get("status", "N/A")
        ])

    t3 = Table(passenger_rows, colWidths=[40, 140, 50, 90, 70, 90])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdbdbd')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
    ]))
    elements.append(t3)
    elements.append(Spacer(1, 15))

    # ── FARE DETAILS ──
    elements.append(Paragraph("Fare Details", section_style))
    fare_info = [
        ["Total Fare:", f"₹ {booking_data.get('total_fare', 0)}"],
    ]
    t4 = Table(fare_info, colWidths=[100, 400])
    t4.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1b5e20')),
    ]))
    elements.append(t4)
    elements.append(Spacer(1, 20))

    # ── FOOTER ──
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdbdbd')))
    elements.append(Spacer(1, 10))

    footer_style = ParagraphStyle(
        'Footer', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#757575'),
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Thank you for booking with Railway Reservation System!", footer_style))
    elements.append(Paragraph("This is a computer-generated ticket and does not require a signature.", footer_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer

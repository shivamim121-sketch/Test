"""
Ojas HealthTech - NABH Compliant PDF Report Generator
Generates professional PDF reports for compliance and clinical review.
"""

import io
import logging
from datetime import datetime, timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas

logger = logging.getLogger(__name__)


def generate_nabh_report(patient_data: dict, generated_by: str = "System") -> io.BytesIO:
    """
    Generate NABH compliant PDF report for a patient.
    
    Args:
        patient_data: Patient information dict
        generated_by: Name/email of report generator
    
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#0f766e"),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    
    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#0f766e"),
        spaceAfter=10,
        spaceBefore=15,
        fontName="Helvetica-Bold",
    )
    
    subheading_style = ParagraphStyle(
        "CustomSubheading",
        parent=styles["Heading3"],
        fontSize=12,
        textColor=colors.HexColor("#374151"),
        spaceAfter=8,
        spaceBefore=10,
        fontName="Helvetica-Bold",
    )
    
    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )
    
    small_style = ParagraphStyle(
        "CustomSmall",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
    )
    
    elements = []
    
    # Header
    elements.append(Paragraph("Ojas HealthTech", title_style))
    elements.append(Paragraph("Post-Discharge Recovery Monitoring Report", normal_style))
    elements.append(Paragraph(f"NABH Compliant | Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", small_style))
    elements.append(Spacer(1, 0.5 * cm))
    
    # Horizontal line
    elements.append(Table([[""]], colWidths=[17 * cm], style=TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 2, colors.HexColor("#0f766e")),
    ])))
    elements.append(Spacer(1, 0.5 * cm))
    
    # Patient Information Section
    elements.append(Paragraph("Patient Information", heading_style))
    
    patient_info = [
        ["Full Name:", patient_data.get("full_name", "N/A")],
        ["Age:", str(patient_data.get("age", "N/A"))],
        ["Surgery Type:", patient_data.get("surgery_type", "N/A")],
        ["Discharge Date:", str(patient_data.get("discharge_date", "N/A"))[:10]],
        ["Doctor:", patient_data.get("doctor_name", "N/A")],
        ["Specialty:", patient_data.get("doctor_specialty", "N/A")],
        ["UHID:", patient_data.get("uhid", "N/A")],
        ["Current Status:", patient_data.get("status", "N/A")],
    ]
    
    patient_table = Table(patient_info, colWidths=[5 * cm, 12 * cm])
    patient_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f0fdfa")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    elements.append(patient_table)
    elements.append(Spacer(1, 0.5 * cm))
    
    # Risk Summary
    elements.append(Paragraph("Risk Summary", heading_style))
    
    risk_data = [
        ["Risk Level:", patient_data.get("risk_level", "N/A")],
        ["Readmission Risk:", patient_data.get("readmission_risk", "N/A")],
        ["Response Rate:", f"{patient_data.get('response_rate', 0):.1f}%"],
    ]
    
    # Color code risk level
    risk_level = patient_data.get("risk_level", "LOW")
    risk_color = {
        "LOW": colors.green,
        "MEDIUM": colors.orange,
        "HIGH": colors.red,
        "CRITICAL": colors.darkred,
    }.get(risk_level, colors.black)
    
    risk_table = Table(risk_data, colWidths=[5 * cm, 12 * cm])
    risk_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (1, 0), (1, 0), risk_color),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fef2f2") if risk_level in ("HIGH", "CRITICAL") else colors.HexColor("#f0fdf4")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#e5e7eb")),
    ]))
    elements.append(risk_table)
    elements.append(Spacer(1, 0.5 * cm))
    
    # Check-in History
    elements.append(Paragraph("Check-in History", heading_style))
    
    checkins = patient_data.get("checkins", [])
    if checkins:
        checkin_data = [["Day", "Status", "Risk", "Pain", "Details"]]
        for c in checkins:
            checkin_data.append([
                str(c.get("day", "")),
                c.get("status", ""),
                c.get("risk_level", ""),
                str(c.get("responses", {}).get("pain", "N/A")),
                str(c.get("responses", {}))[:50] + "..." if len(str(c.get("responses", {}))) > 50 else str(c.get("responses", {})),
            ])
        
        checkin_table = Table(checkin_data, colWidths=[2 * cm, 3 * cm, 2.5 * cm, 2 * cm, 7.5 * cm])
        checkin_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            # Alternate row colors
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#f9fafb")),
        ]))
        elements.append(checkin_table)
    else:
        elements.append(Paragraph("No check-in data available.", normal_style))
    
    elements.append(Spacer(1, 0.5 * cm))
    
    # Escalations
    elements.append(Paragraph("Escalation History", heading_style))
    
    escalations = patient_data.get("escalations", [])
    if escalations:
        esc_data = [["Level", "Status", "Trigger", "Date"]]
        for e in escalations:
            esc_data.append([
                e.get("level", ""),
                e.get("status", ""),
                e.get("trigger_type", ""),
                str(e.get("created_at", ""))[:10] if e.get("created_at") else "",
            ])
        
        esc_table = Table(esc_data, colWidths=[3 * cm, 3 * cm, 5 * cm, 6 * cm])
        esc_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(esc_table)
    else:
        elements.append(Paragraph("No escalations recorded.", normal_style))
    
    elements.append(Spacer(1, 1 * cm))
    
    # Footer
    elements.append(Table([[""]], colWidths=[17 * cm], style=TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 1, colors.HexColor("#e5e7eb")),
    ])))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(Paragraph(
        f"Report generated by: {generated_by} | Ojas HealthTech - NABH Compliant Post-Discharge Monitoring",
        small_style,
    ))
    elements.append(Paragraph(
        "This report is confidential and intended for authorized healthcare professionals only.",
        small_style,
    ))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer

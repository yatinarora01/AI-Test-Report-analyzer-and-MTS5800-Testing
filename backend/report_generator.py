from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import matplotlib.pyplot as plt
import os

def generate_pdf(filepath, report_data, extra_data=None):
    """
    Generates a PDF report.
    :param filepath: Full path where PDF should be saved
    :param report_data: Dictionary containing main report fields (filename, status, fault, recommendation)
    :param extra_data: Dictionary of extra fields / numeric metrics
    :return: Path to saved PDF
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    styles = getSampleStyleSheet()
    story = []

    # -------------------
    # Title
    # -------------------
    title = Paragraph("<b><font size=16>AI-Based Test Result Analyzer Report</font></b>", styles["Title"])
    story.append(title)
    story.append(Spacer(1, 20))

    # -------------------
    # Basic Info Table
    # -------------------
    info = [
        ["Report ID", report_data.get("report_id", "")],
        ["File Name", report_data.get("filename", "")],
        ["Status", report_data.get("status", "")],
        ["Fault Type", report_data.get("fault", "")],
        ["Recommendation", report_data.get("recommendation", "")],
        ["Generated On", datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    ]

    if extra_data:
        for k, v in extra_data.items():
            info.append([k, str(v)])

    table = Table(info, colWidths=[150, 330])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke)
    ]))
    story.append(table)
    story.append(Spacer(1, 25))

    # -------------------
    # Numeric Metrics Bar Graph
    # -------------------
    if extra_data:
        numeric_fields = {k:v for k,v in extra_data.items() if isinstance(v, (int,float))}
        if numeric_fields:
            plt.figure(figsize=(6,4))
            plt.bar(numeric_fields.keys(), numeric_fields.values(), color='skyblue')
            plt.xticks(rotation=30)
            plt.tight_layout()
            graph_path = os.path.join(os.path.dirname(filepath), f"temp_graph_{report_data.get('report_id','')}.png")
            plt.savefig(graph_path)
            plt.close()
            story.append(Image(graph_path, width=400, height=200))
            story.append(Spacer(1,20))

    # -------------------
    # AI Summary
    # -------------------
    summary_text = (
        f"<b>AI Diagnosis Summary:</b><br/>"
        f"{report_data.get('fault', 'No faults detected')} detected.<br/>"
        f"Recommended corrective action: {report_data.get('recommendation', 'N/A')}"
    )
    summary = Paragraph(summary_text, styles["BodyText"])
    story.append(summary)

    # -------------------
    # Build PDF
    # -------------------
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    doc.build(story)

    # Remove temporary graph image if exists
    if extra_data and numeric_fields:
        if os.path.exists(graph_path):
            os.remove(graph_path)

    return filepath

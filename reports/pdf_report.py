# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 PDF 报告输出模块。
"""

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from config.settings import PDF_DIR
from core.utils import ensure_dir
from core.logger import setup_logger

logger = setup_logger()


class PDFReportGenerator:
    def __init__(self):
        ensure_dir(PDF_DIR)
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            name="TitleCenter",
            parent=self.styles["Title"],
            alignment=TA_CENTER,
            fontSize=22,
            leading=26,
            spaceAfter=20
        )
        self.heading_style = self.styles["Heading2"]
        self.normal_style = self.styles["BodyText"]

    def _dict_to_table(self, title, data_dict):
        rows = [["Item", "Value"]]
        for k, v in data_dict.items():
            rows.append([str(k), str(v)])

        table = Table(rows, colWidths=[55 * mm, 110 * mm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return [
            Paragraph(title, self.heading_style),
            Spacer(1, 4 * mm),
            table,
            Spacer(1, 6 * mm),
        ]

    def generate_report(self, report_data, logo_path=None):
        pdf_file = os.path.join(PDF_DIR, f"{report_data.test_name}_{report_data.timestamp}.pdf")
        doc = SimpleDocTemplate(
            pdf_file,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm
        )

        story = []

        if logo_path and os.path.exists(logo_path):
            story.append(Image(logo_path, width=40 * mm, height=20 * mm))
            story.append(Spacer(1, 10 * mm))

        story.append(Paragraph(report_data.company_name, self.title_style))
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph("Automatic Test Report", self.title_style))
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph(f"Test Name: {report_data.test_name}", self.styles["Heading2"]))
        story.append(Spacer(1, 3 * mm))
        story.append(Paragraph(f"Timestamp: {report_data.timestamp}", self.normal_style))
        story.append(Spacer(1, 3 * mm))
        story.append(Paragraph(f"Overall Status: <b>{report_data.overall_status}</b>", self.normal_style))
        story.append(Spacer(1, 10 * mm))
        story.append(Paragraph(
            f"This report contains {len(report_data.result_items)} result item(s).",
            self.normal_style
        ))
        story.append(PageBreak())

        for idx, item in enumerate(report_data.result_items, start=1):
            story.append(Paragraph(f"Result {idx}: {item.title}", self.styles["Heading1"]))
            story.append(Spacer(1, 2 * mm))
            story.append(Paragraph(f"Status: <b>{item.status}</b>", self.normal_style))
            story.append(Spacer(1, 3 * mm))

            if item.summary:
                story.append(Paragraph(f"<b>Summary:</b> {item.summary}", self.normal_style))
                story.append(Spacer(1, 4 * mm))

            if item.config_info:
                story.extend(self._dict_to_table("Configuration", item.config_info))

            if item.system_info:
                story.extend(self._dict_to_table("System Information", item.system_info))

            if item.extra_info:
                story.extend(self._dict_to_table("Additional Information", item.extra_info))

            if item.image_paths:
                story.append(Paragraph("Trace Images", self.heading_style))
                story.append(Spacer(1, 4 * mm))
                for image_path in item.image_paths:
                    if os.path.exists(image_path):
                        story.append(Image(image_path, width=165 * mm, height=82 * mm))
                        story.append(Spacer(1, 5 * mm))

            if idx < len(report_data.result_items):
                story.append(PageBreak())

        doc.build(story)
        logger.info(f"PDF报告生成成功: {pdf_file}")
        return pdf_file
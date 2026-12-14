"""
Compile PROJECT_PROGRESS_AND_TECHNICAL_DOCUMENTATION.md into a high-quality PDF
using ReportLab.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

PDF_OUTPUT = "PROJECT_PROGRESS_AND_TECHNICAL_DOCUMENTATION.pdf"

def generate_pdf():
    doc = SimpleDocTemplate(
        PDF_OUTPUT,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#102C57'),
        alignment=1, # Center
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#0070C0'),
        alignment=1,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#102C57'),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor('#0070C0'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#282828'),
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#282828'),
        leftIndent=15,
        spaceAfter=3
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor('#282828')
    )

    table_cell_center = ParagraphStyle(
        'TableCellCenter',
        parent=table_cell_style,
        alignment=1
    )

    story = []

    # Title Banner
    story.append(Paragraph("FOODGUARD AI — PROJECT PROGRESS & TECHNICAL DOCUMENTATION", title_style))
    story.append(Paragraph("Automated Food Adulteration, Regulatory Compliance & Chemical Hazard Screening System", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0070C0'), spaceAfter=10))

    # Meta Table
    meta_data = [
        [Paragraph("<b>Institution:</b> Techno Main Salt Lake, Kolkata", table_cell_style), Paragraph("<b>Department:</b> Information Technology", table_cell_style)],
        [Paragraph("<b>Capstone Group:</b> <b>GROUP 9</b>", table_cell_style), Paragraph("<b>Project Mentor:</b> <b>Dr. Biswajit Ghosh</b>", table_cell_style)],
        [Paragraph("<b>Team Lead:</b> Aakash Satyam Jha (13000223001)", table_cell_style), Paragraph("<b>Members:</b> Anubhav (021), Anupam (022), Arghadip (028), Arpita (032), Arya (033)", table_cell_style)],
        [Paragraph("<b>Repository:</b> github.com/aakashsatyamjha/FINALYEARPROJECT", table_cell_style), Paragraph("<b>Status:</b> Fully Functional & Local Dev Servers Running", table_cell_style)]
    ]
    meta_table = Table(meta_data, colWidths=[260, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F5F8FC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#0070C0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D0E0F0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary: What Has Been Done Till Now", h1_style))
    story.append(Paragraph("FoodGuard AI solves the critical public health crisis of food adulteration, deceptive food labeling, unpermitted chemical additives, and international regulatory inconsistencies in packaged FMCG foods. The system is completely developed and tested locally.", body_style))
    story.append(Paragraph("<b>• Multimodal Ingestion Pipeline:</b> Supports 1D/2D Barcode camera scanning (UPC-A, EAN-13), label photo snapshot capture, and manual ingredient text input.", bullet_style))
    story.append(Paragraph("<b>• Deep Learning Computer Vision & OCR:</b> Implemented PaddleOCR deep learning architecture with direction angle classification and an OpenCV CLAHE contrast enhancement pipeline.", bullet_style))
    story.append(Paragraph("<b>• 4-Jurisdiction Global Regulatory Engine:</b> Automated cross-matching across India (FSSAI), USA (FDA 21 CFR), European Union (EFSA EC 1333/2008), and Australia (FSANZ).", bullet_style))
    story.append(Paragraph("<b>• Machine Learning Risk Ensemble:</b> 4 Supervised classifiers trained on 3,500 food products. Gradient Boosting achieved <b>99.86% Accuracy</b> and <b>0.9986 F1-Score</b> on 700 unseen test samples.", bullet_style))
    story.append(Paragraph("<b>• Chemical Hazard Screening:</b> Curated database of 40+ toxic additives (Titanium Dioxide E171, Potassium Bromate E924a, Azodicarbonamide) with target organ toxicity and safer alternative recommendations.", bullet_style))
    story.append(Paragraph("<b>• Consumer Health Profiling:</b> Automated detection of 8 major allergens and clinical excess sugar/sodium thresholds for diabetics and hypertensives.", bullet_style))
    story.append(Paragraph("<b>• Full-Stack Web Application:</b> High-throughput FastAPI asynchronous backend + responsive React 19 / TailwindCSS v4 frontend + client-side PDF audit report generator.", bullet_style))

    # 2. Tech Stack & Languages
    story.append(Paragraph("2. Complete Technology Stack & Programming Languages", h1_style))
    tech_data = [
        [Paragraph("Category", table_header_style), Paragraph("Technologies & Frameworks", table_header_style), Paragraph("Role in FoodGuard AI Project", table_header_style)],
        [Paragraph("Languages", table_cell_style), Paragraph("Python 3.14, JavaScript (ES6+ / React 19), HTML5, CSS3, SQL", table_cell_style), Paragraph("Backend computing, computer vision, reactive UI, database queries.", table_cell_style)],
        [Paragraph("Backend", table_cell_style), Paragraph("FastAPI, Uvicorn (ASGI), Pydantic v2, SQLAlchemy", table_cell_style), Paragraph("High-speed asynchronous REST API routing, schema validation, persistence.", table_cell_style)],
        [Paragraph("Computer Vision & OCR", table_cell_style), Paragraph("OpenCV (cv2), PaddleOCR Architecture, Tesseract OCR", table_cell_style), Paragraph("CLAHE contrast equalization, bilateral smoothing, angle-classified OCR.", table_cell_style)],
        [Paragraph("Machine Learning", table_cell_style), Paragraph("Scikit-Learn, NumPy, Pandas", table_cell_style), Paragraph("Gradient Boosting, Random Forest, Decision Tree, feature extraction.", table_cell_style)],
        [Paragraph("Frontend UI", table_cell_style), Paragraph("React 19, Vite v8, TailwindCSS v4, Lucide React", table_cell_style), Paragraph("Single-page reactive web application, dynamic radar charts, theme toggles.", table_cell_style)],
        [Paragraph("Barcode & Reports", table_cell_style), Paragraph("HTML5-QRCode, jsPDF, jsPDF-AutoTable", table_cell_style), Paragraph("Browser-based webcam barcode scanning and downloadable PDF audit reports.", table_cell_style)],
        [Paragraph("Databases", table_cell_style), Paragraph("SQLite (Local), PostgreSQL / MongoDB Support", table_cell_style), Paragraph("Relational product storage, scan logs, offline ingredient dictionary.", table_cell_style)]
    ]
    t_tech = Table(tech_data, colWidths=[100, 200, 230])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#102C57')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D0D0D0')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#102C57')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_tech)

    # 3. Core Techniques & Algorithms
    story.append(Paragraph("3. Core Techniques & Algorithmic Process Pipeline", h1_style))
    story.append(Paragraph("<b>1. Computer Vision & Label Enhancement:</b><br/>• Decoding matrix into single-channel grayscale and bicubic upscaling.<br/>• Contrast Limited Adaptive Histogram Equalization (CLAHE) on 8x8 tiles with clipLimit=2.5 to restore faint text.<br/>• Bilateral filter (d=9, sigma=75) eliminates wrapper reflections while keeping character edges crisp.<br/>• PaddleOCR DBNet locates text lines and CRNN classifies rotation angles for accurate decoding.", body_style))
    story.append(Paragraph("<b>2. Codex INS & E-Number Regex Entity Extraction:</b><br/>• Isolates ingredients block via regex: <code>(?:ingredients|composition|contains)[:\\-](.*)</code><br/>• Standardizes Codex INS and E-numbers: <code>(?:ins|e|e-)\\s*(\\d{2,4}(?:\\([a-z0-9]+\\)|[a-z]{1,2})?)</code>", body_style))
    story.append(Paragraph("<b>3. Machine Learning 15-Feature Engineering:</b><br/>• Base metrics: energy, sugar, sodium, saturated fat, trans fat, protein, fiber.<br/>• Additive metrics: additives count, artificial colors count, sweeteners count, preservatives count, suspected adulterant flag.<br/>• Engineered ratios: Sugar-to-Fiber ratio, Additive Density (additives / energy), and Bad Fat Index (saturated + 2*trans fat).", body_style))
    story.append(Paragraph("<b>4. 4-Pillar Multi-Criteria Decision Engine:</b><br/>• Pillar 1: Adulterant Chemical Dye Screening (Regex and chemical cross-matching).<br/>• Pillar 2: ML Risk Classification (Gradient Boosting probability distribution).<br/>• Pillar 3: 4-Country Regulatory Audit (FSSAI, FDA, EU EFSA, FSANZ legal status).<br/>• Pillar 4: Consumer Health Profiling (8 major allergens, chronic disease warnings).", body_style))

    # 4. Datasets & Global/Local Mapping
    story.append(Paragraph("4. Datasets & How Data is Mapped Locally & Globally", h1_style))
    story.append(Paragraph("The system maintains 3 dedicated CSV datasets in the <code>dataset/</code> directory:", body_style))
    story.append(Paragraph("• <b>300_packaged_food_dataset.csv (300 records):</b> Ground truth regulatory catalog across Confectionery, Bakery, Beverages, Dairy, and Snacks with Codex INS, E-numbers, FSSAI, FDA, EU EFSA, and FSANZ status.", bullet_style))
    story.append(Paragraph("• <b>restricted_substances_hazards_dataset.csv (40+ hazards):</b> Banned industrial chemicals with target human organs, toxicological mechanisms, legal citations, and safer permitted substitutes.", bullet_style))
    story.append(Paragraph("• <b>food_products_dataset.csv (3,500 records):</b> Supervised ML training corpus with 15 nutritional features and risk tiers.", bullet_style))
    
    story.append(Paragraph("How the Mapping Engine Connects Local Products to Global Regulations:", h2_style))
    story.append(Paragraph("1. <b>Local Ingestion:</b> Reads local Indian or foreign FMCG packaging (e.g. 'Contains Permitted Synthetic Food Colour (INS 102)' or Indian barcode 890...).", body_style))
    story.append(Paragraph("2. <b>Codex Normalization:</b> Converts all regional names into the universal <b>Codex Alimentarius International Numbering System (INS)</b> standard (CXG 36-1989) maintained by FAO/WHO (e.g. Tartrazine -> INS 102 -> E102 -> FD&C Yellow 5).", body_style))
    story.append(Paragraph("3. <b>Multi-Jurisdiction Cross-Matching:</b> Queries the normalized INS code across Indian FSSAI Schedule VI, US FDA 21 CFR, EU EFSA EC 1333/2008, and Australian FSANZ Schedule 8 in constant O(1) time.", body_style))
    story.append(Paragraph("4. <b>Asymmetry & Hazard Detection:</b> If an additive is permitted in India/US but banned in Europe (e.g., Titanium Dioxide E171 banned in EU 2022 due to DNA genotoxicity), the engine raises an immediate regulatory warning, cites the exact gazette, and suggests safer alternatives (Calcium Carbonate INS 170i).", body_style))

    # 5. ML Benchmark Results
    story.append(Paragraph("5. Experimental Results & Model Benchmark (700 Test Samples)", h1_style))
    ml_data = [
        [Paragraph("Model", table_header_style), Paragraph("Accuracy", table_header_style), Paragraph("Precision", table_header_style), Paragraph("Recall", table_header_style), Paragraph("Macro F1-Score", table_header_style)],
        [Paragraph("<b>Gradient Boosting (Best)</b>", table_cell_style), Paragraph("<b>99.86%</b>", table_cell_center), Paragraph("<b>99.86%</b>", table_cell_center), Paragraph("<b>99.86%</b>", table_cell_center), Paragraph("<b>0.9986</b>", table_cell_center)],
        [Paragraph("Random Forest", table_cell_style), Paragraph("99.71%", table_cell_center), Paragraph("99.72%", table_cell_center), Paragraph("99.71%", table_cell_center), Paragraph("0.9971", table_cell_center)],
        [Paragraph("Decision Tree", table_cell_style), Paragraph("99.43%", table_cell_center), Paragraph("99.43%", table_cell_center), Paragraph("99.43%", table_cell_center), Paragraph("0.9943", table_cell_center)],
        [Paragraph("Logistic Regression", table_cell_style), Paragraph("98.57%", table_cell_center), Paragraph("98.59%", table_cell_center), Paragraph("98.57%", table_cell_center), Paragraph("0.9857", table_cell_center)]
    ]
    t_ml = Table(ml_data, colWidths=[170, 90, 90, 90, 90])
    t_ml.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#102C57')),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#EBF5EB')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D0D0D0')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#102C57')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_ml)
    story.append(Paragraph("• <b>Zero False Negatives on Toxic Items:</b> Gradient Boosting correctly identified 200 out of 201 High Risk samples with 0 misclassified as Low Risk.<br/>• <b>Top Predictors:</b> is_suspected_adulterant (46.87%), additive_density (28.72%), preservatives_count (9.03%), sugar_g (3.90%).<br/>• <b>System Latency:</b> OCR character extraction = 94.2% accuracy; end-to-end pipeline latency = under 450 ms.", body_style))

    # 6. Current Operational Status
    story.append(Paragraph("6. Current Operational Status & Source Code Verification", h1_style))
    story.append(Paragraph("• <b>Live Local Servers:</b> FastAPI backend running on port 8000; React frontend running on port 3000.<br/>• <b>One-Click Execution:</b> Executable batch script <code>start_project.bat</code> launches both servers concurrently.<br/>• <b>GitHub Repository:</b> All 160+ files, datasets, and presentation committed to <code>github.com/aakashsatyamjha/FINALYEARPROJECT</code>.<br/>• <b>Department Presentation:</b> Formatted 6-slide and 10-slide PowerPoint presentations (<code>IT_A_Group_9.pptx</code>) prepared with the college emblem, mentor details, and workflow diagram.", body_style))

    doc.build(story)
    print(f"[Done] Generated PDF documentation: {PDF_OUTPUT}")

if __name__ == "__main__":
    generate_pdf()

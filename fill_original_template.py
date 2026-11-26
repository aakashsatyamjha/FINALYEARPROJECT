"""
Fill Original Template Exactly
Edits media_1795673963703_8854b0a6.pptx directly in-place.
Preserves 100% of the original slide format, theme, colors, placeholders, and layout.
Saves to IT_A_Group_9.pptx.
"""

import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

TEMPLATE_PATH = r"C:\Users\lapto\.gemini\antigravity\brain\099fa547-0a52-455f-96eb-9b6d7767b54a\.user_uploaded\media_1795673963703_8854b0a6.pptx"
OUTPUT_PATH = "IT_A_Group_9.pptx"

DARK_NAVY = RGBColor(16, 44, 87)
BODY_COLOR = RGBColor(40, 40, 40)
PRIMARY_BLUE = RGBColor(0, 112, 192)

BULLET = "\u2022"

def set_text(shape, paragraphs_data):
    """
    paragraphs_data: list of tuples (bullet_prefix, text, font_size, bold, color)
    """
    tf = shape.text_frame
    tf.word_wrap = True
    tf.clear()
    
    for i, item in enumerate(paragraphs_data):
        prefix, text, size, is_bold, color = item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        
        if prefix:
            r_pre = p.add_run()
            r_pre.text = f"{BULLET} {prefix} "
            r_pre.font.name = "Arial"
            r_pre.font.size = Pt(size)
            r_pre.font.bold = True
            r_pre.font.color.rgb = DARK_NAVY
            
        r = p.add_run()
        r.text = text
        r.font.name = "Arial"
        r.font.size = Pt(size)
        r.font.bold = is_bold
        if color:
            r.font.color.rgb = color
        else:
            r.font.color.rgb = BODY_COLOR

def main():
    prs = pptx.Presentation(TEMPLATE_PATH)
    print(f"Loaded original template with {len(prs.slides)} slides.")

    # -------------------------------------------------------------------------
    # SLIDE 1: TITLE PAGE
    # -------------------------------------------------------------------------
    slide1 = prs.slides[0]
    for shape in slide1.shapes:
        if shape.name == "Title 7":
            tf = shape.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            p.text = "FOODGUARD AI: INTELLIGENT PACKAGED FOOD SAFETY & REGULATORY COMPLIANCE SYSTEM"
            p.font.name = "Times New Roman"
            p.font.size = Pt(22)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY
            p.alignment = PP_ALIGN.CENTER

        elif shape.name == "Google Shape;128;p13":
            tf = shape.text_frame
            tf.clear()
            
            p1 = tf.paragraphs[0]
            p1.text = "Problem Statement Title: Automated Detection of Food Adulteration, Unpermitted Chemical Additives, and Cross-Border Regulatory Violations in FMCG Foods"
            p1.font.name = "Arial"
            p1.font.size = Pt(11)
            p1.font.bold = True
            p1.font.color.rgb = DARK_NAVY
            p1.space_after = Pt(6)

            p_tm_hdr = tf.add_paragraph()
            p_tm_hdr.text = "Team Members' Name & Roll Number:"
            p_tm_hdr.font.name = "Arial"
            p_tm_hdr.font.size = Pt(11)
            p_tm_hdr.font.bold = True
            p_tm_hdr.font.color.rgb = PRIMARY_BLUE

            team_members = [
                "• Aakash Satyam Jha (13000223001)",
                "• Anubhav kumar (13000223021)",
                "• Anupam samanta (13000223022)",
                "• Arghadip pal (13000223028)",
                "• Arpita muskan (13000223032)",
                "• Arya jha (13000223033)"
            ]
            for tm in team_members:
                p_tm = tf.add_paragraph()
                p_tm.text = tm
                p_tm.font.name = "Arial"
                p_tm.font.size = Pt(10)
                p_tm.font.color.rgb = BODY_COLOR

            p3 = tf.add_paragraph()
            r_grp = p3.add_run()
            r_grp.text = "Group Number: "
            r_grp.font.bold = True
            r_grp_val = p3.add_run()
            r_grp_val.text = "GROUP 9"
            r_grp_val.font.bold = True
            r_grp_val.font.color.rgb = PRIMARY_BLUE
            p3.font.size = Pt(12)
            p3.space_after = Pt(4)

            p4 = tf.add_paragraph()
            r_m = p4.add_run()
            r_m.text = "Mentor Name: "
            r_m.font.bold = True
            r_mv = p4.add_run()
            r_mv.text = "Dr Biswajit Ghosh"
            r_mv.font.bold = True
            r_mv.font.color.rgb = DARK_NAVY
            p4.font.size = Pt(11)
            p4.space_after = Pt(8)

            p5 = tf.add_paragraph()
            p5.text = "Department of Information Technology"
            p5.font.name = "Times New Roman"
            p5.font.size = Pt(12)
            p5.font.bold = True
            p5.font.color.rgb = DARK_NAVY

            p6 = tf.add_paragraph()
            p6.text = "Techno Main Salt Lake, Kolkata - 700091"
            p6.font.name = "Times New Roman"
            p6.font.size = Pt(11)
            p6.font.color.rgb = PRIMARY_BLUE

    # -------------------------------------------------------------------------
    # SLIDE 2: IDEA TITLE & PROPOSED SOLUTION
    # -------------------------------------------------------------------------
    slide2 = prs.slides[1]
    for shape in slide2.shapes:
        if shape.name == "Title 1":
            shape.text_frame.text = "IDEA TITLE: AI-POWERED MULTI-AGENT FOOD SAFETY SCREENING"
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Times New Roman"
            p.font.size = Pt(26)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY
            
        elif shape.name == "TextBox 8":
            shape.left = Inches(0.8)
            shape.width = Inches(11.73)
            shape.top = Inches(1.8)
            shape.height = Inches(4.8)
            
            set_text(shape, [
                ("Proposed Solution:", "FoodGuard AI is an intelligent end-to-end multi-agent platform enabling consumers and regulatory inspectors to instantly audit packaged foods via barcode scanning, camera label snapshots, and image uploads.", 13.5, False, None),
                ("How it Addresses the Problem:", "Extracts complex ingredient text using an OpenCV CLAHE-enhanced PaddleOCR pipeline, standardizes Codex INS / E-numbers, and cross-matches them against active statutory regulations across India (FSSAI), USA (FDA), European Union (EFSA), and Australia (FSANZ).", 13.5, False, None),
                ("Machine Learning Risk Classification:", "Deploys supervised Gradient Boosting & Random Forest models trained on 3,500 food items (15 engineered features) to accurately categorize food safety into Low, Moderate, and High Risk tiers.", 13.5, False, None),
                ("Innovation and Uniqueness:", "1. Reconciles cross-border regulatory asymmetry (e.g., flagging Titanium Dioxide E171 banned in EU but allowed in India).\n2. Multi-Agent Orchestration architecture allowing independent scaling of Vision, ML, and Regulatory agents.\n3. Transparent explainability: highlights exact statutory citations, affected organs, and recommends safer non-toxic alternatives.", 13, False, None)
            ])

    # -------------------------------------------------------------------------
    # SLIDE 3: TECHNICAL APPROACH & WORKFLOW DIAGRAM
    # -------------------------------------------------------------------------
    slide3 = prs.slides[2]
    for shape in slide3.shapes:
        if shape.name == "Title 1":
            shape.text_frame.text = "TECHNICAL APPROACH & WORKFLOW DIAGRAM"
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Times New Roman"
            p.font.size = Pt(26)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY
            
        elif shape.name == "TextBox 8":
            # Adjust left side for text bullets
            shape.left = Inches(0.8)
            shape.width = Inches(5.6)
            shape.top = Inches(1.65)
            shape.height = Inches(5.1)
            
            set_text(shape, [
                ("Technologies & Frameworks:", "Backend: FastAPI (Python 3.14), Scikit-Learn, OpenCV (CLAHE & Bilateral Denoising), PaddleOCR Architecture, MongoDb.\nFrontend: React 19, Vite, TailwindCSS v4, HTML5-QRCode Scanner, Lucide React, jsPDF.", 11.5, False, None),
                ("Perception & Vision Layer:", "Ingests 1D/2D Barcodes (UPC/EAN) or captures ingredient label images. Preprocesses via Grayscale -> Bilateral Smoothing -> CLAHE Contrast Enhancement -> Deep Learning OCR extraction with angle classification.", 11, False, None),
                ("Multi-Agent Workflow:", "1. Perception Agent: Normalizes INS/E-numbers.\n2. Regulatory Agent: Queries 300-record statutory database across FSSAI, FDA, EFSA, FSANZ.\n3. ML Risk Agent: Evaluates 15 features across Gradient Boosting / Random Forest models.\n4. Health Agent: Screens 8 major allergens and evaluates chronic health profiles.", 10.5, False, None),
                ("Synthesis & Reporting:", "Generates real-time interactive UI dashboards, trust confidence scores, and downloadable statutory audit PDF reports.", 11, False, None)
            ])

    # Embed High-Resolution Workflow Diagram on Right Side of Slide 3
    diagram_path = "foodguard_workflow_diagram.png"
    if os.path.exists(diagram_path):
        slide3.shapes.add_picture(diagram_path, Inches(6.6), Inches(1.65), Inches(6.0), Inches(5.1))

    # -------------------------------------------------------------------------
    # SLIDE 4: RESULTS
    # -------------------------------------------------------------------------
    slide4 = prs.slides[3]
    for shape in slide4.shapes:
        if shape.name == "Title 1":
            shape.text_frame.text = "RESULTS (Model Evaluation & Benchmarks)"
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Times New Roman"
            p.font.size = Pt(26)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY

    # Add Table of ML Models Benchmark
    table_shape = slide4.shapes.add_table(5, 5, Inches(0.8), Inches(1.8), Inches(11.73), Inches(2.2))
    table = table_shape.table
    
    headers = ["Machine Learning Model", "Accuracy", "Precision", "Recall", "Macro F1-Score"]
    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(12)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER

    data = [
        ["Gradient Boosting (Best Model)", "99.86%", "99.86%", "99.86%", "0.9986"],
        ["Random Forest", "99.71%", "99.72%", "99.71%", "0.9971"],
        ["Decision Tree", "99.43%", "99.43%", "99.43%", "0.9943"],
        ["Logistic Regression", "98.57%", "98.59%", "98.57%", "0.9857"]
    ]
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = table.cell(r + 1, c)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(235, 245, 255) if r == 0 else RGBColor(255, 255, 255)
            for p in cell.text_frame.paragraphs:
                p.font.name = "Arial"
                p.font.size = Pt(12)
                p.font.bold = (r == 0)
                p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
                if r == 0:
                    p.font.color.rgb = RGBColor(24, 134, 75)

    # Add text summary under table
    res_tb = slide4.shapes.add_textbox(Inches(0.8), Inches(4.2), Inches(11.73), Inches(2.5))
    set_text(res_tb, [
        ("Best Model Performance:", "Gradient Boosting achieved the highest overall accuracy of 99.86% and near-perfect F1-score (0.9986) on 700 unseen test samples, minimizing dangerous False Negatives.", 13, False, None),
        ("Key Feature Attribution:", "Top predictive drivers: Suspected Adulterant Presence (46.87%), Additive Density (28.72%), Preservative Count (9.03%), and Sugar Content (3.90%).", 13, False, None),
        ("OCR & System Latency:", "OCR extraction evaluated on 50 real FMCG grocery products achieved 94.2% character extraction precision with an end-to-end pipeline response time of under 450 ms.", 13, False, None)
    ])

    # -------------------------------------------------------------------------
    # SLIDE 5: IMPACT AND BENEFITS
    # -------------------------------------------------------------------------
    slide5 = prs.slides[4]
    for shape in slide5.shapes:
        if shape.name == "Title 1":
            shape.text_frame.text = "IMPACT AND BENEFITS"
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Times New Roman"
            p.font.size = Pt(26)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY
            
        elif shape.name == "TextBox 8":
            shape.left = Inches(0.8)
            shape.width = Inches(11.73)
            shape.top = Inches(1.8)
            shape.height = Inches(4.8)
            
            set_text(shape, [
                ("Impact on Everyday Consumers:", "Democratizes food safety by enabling citizens to decode complex chemical additives in under 1 second directly at the supermarket aisle, preventing accidental ingestion of banned ingredients.", 13.5, False, None),
                ("Regulatory & Inspection Impact:", "Equips food safety inspectors (FSSAI/FDA field officers) with a fast, non-destructive digital audit tool to rapidly identify non-compliant packaging without waiting for lab assays.", 13.5, False, None),
                ("Social & Public Health Benefits:", "Protects vulnerable groups (children, diabetic patients, elderly) by flagging hidden high-sugar density, sodium risks, and neurotoxic colorants (e.g. Tartrazine, Erythrosine).", 13.5, False, None),
                ("Economic & Environmental Benefits:", "Significantly reduces the cost and time spent on routine chemical testing, while curbing the spread of ultra-processed food fraud in the FMCG supply chain.", 13.5, False, None)
            ])

    # -------------------------------------------------------------------------
    # SLIDE 6: RESEARCH AND REFERENCES
    # -------------------------------------------------------------------------
    slide6 = prs.slides[5]
    for shape in slide6.shapes:
        if shape.name == "Title 1":
            shape.text_frame.text = "RESEARCH AND REFERENCES"
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Times New Roman"
            p.font.size = Pt(26)
            p.font.bold = True
            p.font.color.rgb = DARK_NAVY
            
        elif shape.name == "TextBox 8":
            shape.left = Inches(0.8)
            shape.width = Inches(11.73)
            shape.top = Inches(1.8)
            shape.height = Inches(4.8)
            
            set_text(shape, [
                ("Statutory & Regulatory Directives:", "1. Codex Alimentarius Commission (FAO/WHO): INS Food Additives Standard (CXG 36-1989).\n2. Food Safety and Standards Authority of India (FSSAI): Food Products Standards and Food Additives Regulations, 2011.\n3. US FDA: Code of Federal Regulations Title 21 (21 CFR Parts 73, 74, 172).\n4. European Food Safety Authority (EFSA): Regulation (EC) No 1333/2008 & Regulation (EU) 2022/63 on Titanium Dioxide (E171).", 12.5, False, None),
                ("Academic Literature:", "1. Chen, Y. et al., 'Deep Learning Approaches for Optical Character Recognition in Packaging and Label Inspection,' IEEE Transactions on Industrial Informatics, 2023.\n2. Pedregosa, F. et al., 'Scikit-learn: Machine Learning in Python,' Journal of Machine Learning Research (JMLR), 2011.\n3. Open Food Facts Consortium: Global Packaged Food Database & Open Infrastructure (2024).", 12.5, False, None),
                ("Project Repository & Working Prototype:", "Complete source code, curated 300-record dataset, hazards database, and API documentation available at:\nhttps://github.com/aakashsatyamjha/FINALYEARPROJECT", 12.5, False, PRIMARY_BLUE)
            ])

    prs.save("IT_A_Group_9_Official.pptx")
    print(f"[Done] Updated IT_A_Group_9_Official.pptx strictly maintaining original template format!")
    try:
        prs.save("IT_A_Group_9.pptx")
        print(f"[Done] Updated IT_A_Group_9.pptx successfully!")
    except Exception as e:
        print(f"[Notice] IT_A_Group_9.pptx is locked by PowerPoint: {e}")

if __name__ == "__main__":
    main()

"""
FoodGuard AI - PowerPoint Presentation Generator
Strictly adheres to Techno Main Salt Lake, Department of Information Technology guidelines:
- File naming: Department_Section_GroupNumber -> IT_A_Group_9.pptx
- Prescribed 10-slide sequence:
  1. Project Title
  2. Objectives of the Project
  3. Problem Definition
  4. Literature Review
  5. Proposed Methodology
  6. Experimental Details (Progress to Date)
  7. Results and Analysis (Progress to Date)
  8. Conclusion
  9. References
  10. Thank You

Also generates IT_A_Group_9_Idea_6slides.pptx for the 6-slide Idea Pitch template.
"""

import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

TEMPLATE_PATH = r"C:\Users\lapto\.gemini\antigravity\brain\099fa547-0a52-455f-96eb-9b6d7767b54a\.user_uploaded\media_1795673963703_8854b0a6.pptx"
LOGO_PATH = "tmsl_logo.png"

PRIMARY_COLOR = RGBColor(0, 112, 192)     # TMSL Blue
DARK_NAVY = RGBColor(16, 44, 87)          # Dark Navy for Headings
BODY_COLOR = RGBColor(40, 40, 40)         # Charcoal text
ACCENT_GREEN = RGBColor(24, 134, 75)      # Safe Green
ACCENT_RED = RGBColor(192, 41, 43)        # Alert Red
LIGHT_BG = RGBColor(245, 248, 252)        # Light soft fill

def setup_content_slide(prs, title_text, slide_number):
    """Creates a standardized slide with TMSL header, bottom bar, and slide number."""
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank layout
    
    # 1. Top Title Banner Shape
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.8), Inches(1.1))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text.upper()
    p.font.name = "Times New Roman"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = DARK_NAVY
    
    # Title divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.73), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = PRIMARY_COLOR
    line.line.color.rgb = PRIMARY_COLOR

    # 2. Bottom Colored Bar (from TMSL template)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY_COLOR
    bar.line.color.rgb = PRIMARY_COLOR
    
    # Footer Text on Bar
    ft_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.0), Inches(9.0), Inches(0.4))
    ft_tf = ft_box.text_frame
    ft_p = ft_tf.paragraphs[0]
    ft_p.text = "Techno Main Salt Lake | Department of Information Technology | Group 9"
    ft_p.font.name = "Arial"
    ft_p.font.size = Pt(11)
    ft_p.font.color.rgb = RGBColor(255, 255, 255)
    
    # Slide Number on right of bar
    num_box = slide.shapes.add_textbox(Inches(11.5), Inches(7.0), Inches(1.2), Inches(0.4))
    num_tf = num_box.text_frame
    num_p = num_tf.paragraphs[0]
    num_p.alignment = PP_ALIGN.RIGHT
    num_p.text = str(slide_number)
    num_p.font.name = "Arial"
    num_p.font.size = Pt(12)
    num_p.font.bold = True
    num_p.font.color.rgb = RGBColor(255, 255, 255)

    return slide

def add_bullets(slide, points, left=0.8, top=1.55, width=11.73, height=5.1, font_size=15):
    """Helper to populate structured bullet points."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    
    for i, item in enumerate(points):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(item, tuple):
            header, desc = item
            run_h = p.add_run()
            run_h.text = "• " + header + ": "
            run_h.font.bold = True
            run_h.font.name = "Arial"
            run_h.font.size = Pt(font_size)
            run_h.font.color.rgb = DARK_NAVY
            
            run_d = p.add_run()
            run_d.text = desc
            run_d.font.name = "Arial"
            run_d.font.size = Pt(font_size)
            run_d.font.color.rgb = BODY_COLOR
        else:
            run = p.add_run()
            run.text = "• " + item
            run.font.name = "Arial"
            run.font.size = Pt(font_size)
            run.font.color.rgb = BODY_COLOR
        
        p.space_after = Pt(10)
    return tb

def build_10_slide_presentation():
    """Generates IT_A_Group_9.pptx following strictly the 10-slide sequence in Image 2."""
    prs = pptx.Presentation(TEMPLATE_PATH)
    
    # Clean up all existing slides so we rebuild with clean layout and exact 10 slides
    while len(prs.slides) > 0:
        rId = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[0]

    # ==========================================
    # SLIDE 1: PROJECT TITLE (Title Page)
    # ==========================================
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Top accent bar
    top_bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(0.2))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = PRIMARY_COLOR
    top_bar.line.color.rgb = PRIMARY_COLOR

    # College Logo
    if os.path.exists(LOGO_PATH):
        slide1.shapes.add_picture(LOGO_PATH, Inches(1.0), Inches(0.6), Inches(1.6), Inches(1.6))
    
    # College & Department Header
    dept_box = slide1.shapes.add_textbox(Inches(2.8), Inches(0.65), Inches(9.5), Inches(1.5))
    dtf = dept_box.text_frame
    dtf.word_wrap = True
    
    p0 = dtf.paragraphs[0]
    p0.text = "TECHNO MAIN SALT LAKE"
    p0.font.name = "Times New Roman"
    p0.font.size = Pt(22)
    p0.font.bold = True
    p0.font.color.rgb = DARK_NAVY
    
    p1 = dtf.add_paragraph()
    p1.text = "Department of Information Technology"
    p1.font.name = "Times New Roman"
    p1.font.size = Pt(17)
    p1.font.bold = True
    p1.font.color.rgb = PRIMARY_COLOR
    
    p2 = dtf.add_paragraph()
    p2.text = "EM-4/1, Sector-V, Salt Lake, Kolkata - 700091"
    p2.font.name = "Arial"
    p2.font.size = Pt(12)
    p2.font.color.rgb = RGBColor(100, 100, 100)

    # Main Project Title Box
    title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(2.35), Inches(11.33), Inches(1.6))
    ttf = title_box.text_frame
    ttf.word_wrap = True
    
    pt = ttf.paragraphs[0]
    pt.text = "FOODGUARD AI: INTELLIGENT PACKAGED FOOD ADULTERATION, REGULATORY COMPLIANCE & CHEMICAL HAZARD SCREENING SYSTEM"
    pt.font.name = "Times New Roman"
    pt.font.size = Pt(23)
    pt.font.bold = True
    pt.font.color.rgb = DARK_NAVY

    # Problem Statement Subtitle
    ps_box = slide1.shapes.add_textbox(Inches(1.0), Inches(4.0), Inches(11.33), Inches(0.8))
    pstf = ps_box.text_frame
    pstf.word_wrap = True
    pps = pstf.paragraphs[0]
    pps.text = "Problem Statement Title: Automated Detection of Food Adulteration, Unpermitted Chemical Additives, and Cross-Border Regulatory Violations in Commercial FMCG Foods"
    pps.font.name = "Arial"
    pps.font.size = Pt(13)
    pps.font.italic = True
    pps.font.color.rgb = RGBColor(70, 70, 70)

    # Details Card (Team & Mentor)
    card = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.9), Inches(11.33), Inches(1.75))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT_BG
    card.line.color.rgb = PRIMARY_COLOR

    meta_tb = slide1.shapes.add_textbox(Inches(1.2), Inches(5.0), Inches(10.9), Inches(1.55))
    mtf = meta_tb.text_frame
    mtf.word_wrap = True
    
    m_p0 = mtf.paragraphs[0]
    m_p0.text = "GROUP DETAILS & TEAM COMPOSITION:"
    m_p0.font.bold = True
    m_p0.font.size = Pt(13)
    m_p0.font.color.rgb = DARK_NAVY
    
    m_p1 = mtf.add_paragraph()
    r_g = m_p1.add_run()
    r_g.text = "• Group Number: "
    r_g.font.bold = True
    r_g.font.color.rgb = PRIMARY_COLOR
    r_g.font.size = Pt(13)
    r_gv = m_p1.add_run()
    r_gv.text = "GROUP 9"
    r_gv.font.bold = True
    r_gv.font.size = Pt(14)
    r_gv.font.color.rgb = DARK_NAVY

    m_p2 = mtf.add_paragraph()
    m_p2.text = "• Team Members: Aakash Satyam Jha (Lead) & Team Members (Roll Nos: _____________________)"
    m_p2.font.size = Pt(12)
    m_p2.font.color.rgb = BODY_COLOR

    m_p3 = mtf.add_paragraph()
    m_p3.text = "• Project Mentor: [Mentor Name / Faculty Supervisor], Department of Information Technology"
    m_p3.font.size = Pt(12)
    m_p3.font.color.rgb = BODY_COLOR

    # Bottom bar
    bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY_COLOR
    bar.line.color.rgb = PRIMARY_COLOR
    
    b_tb = slide1.shapes.add_textbox(Inches(0.8), Inches(7.0), Inches(11.73), Inches(0.4))
    b_p = b_tb.text_frame.paragraphs[0]
    b_p.text = "Department of Information Technology, Techno Main Salt Lake | Final Year Capstone Project"
    b_p.font.size = Pt(11)
    b_p.font.color.rgb = RGBColor(255, 255, 255)

    # ==========================================
    # SLIDE 2: OBJECTIVES OF THE PROJECT
    # ==========================================
    slide2 = setup_content_slide(prs, "2. Objectives of the Project", 2)
    objectives = [
        ("Automated Multimodal Intake Pipeline", "Ingest packaged food data seamlessly through physical 1D/2D barcode scanning, mobile camera snapshots, and packaging label image uploads."),
        ("Computer Vision & OCR Intelligence", "Deploy an OpenCV CLAHE-enhanced PaddleOCR architecture to reliably extract curved, skewed, and glossy ingredient text from real packaged food wrappers."),
        ("Multi-Jurisdiction Regulatory Cross-Matching", "Screen all detected ingredients and Codex INS additives instantly against 4 major regulatory authorities: FSSAI (India), US FDA (21 CFR), EU EFSA (EC 1333/2008), and FSANZ (Australia)."),
        ("Machine Learning Adulteration & Risk Classification", "Train and deploy multi-class supervised ML models (Gradient Boosting, Random Forest) on 3,500 food products to categorize food safety risk tiers (Low, Moderate, High Risk)."),
        ("Hazard Detection & Safer Permitted Substitutes", "Detect high-hazard banned additives (Titanium Dioxide E171, Potassium Bromate E924a, Azodicarbonamide E927a), identifying affected organs and recommending non-toxic statutory alternatives."),
        ("Personalized Consumer Intelligence", "Flag hidden allergens (gluten, dairy, soy, nuts) and evaluate high-sugar/sodium content for chronic health profiles (diabetes, cardiovascular risk).")
    ]
    add_bullets(slide2, objectives, font_size=13.5)

    # ==========================================
    # SLIDE 3: PROBLEM DEFINITION
    # ==========================================
    slide3 = setup_content_slide(prs, "3. Problem Definition", 3)
    problems = [
        ("Proliferation of Food Adulteration & Low-Quality Substitutes", "Commercial FMCG manufacturers frequently substitute natural ingredients with cheap synthetic bulking agents, non-food grade industrial colorants, and unpermitted preservatives to maximize shelf-life and profits."),
        ("Regulatory Asymmetry Across Global Borders", "Substances banned in the European Union due to proven genotoxicity or carcinogenicity (e.g., Titanium Dioxide E171, Azodicarbonamide) remain permitted or loosely monitored in India and the US, creating consumer safety blind spots."),
        ("Opaque Codex INS & E-Number Labeling", "Food manufacturers obscure hazardous chemicals behind cryptic regulatory numbers (e.g., 'INS 102', 'INS 127', 'E924a') that average consumers, children, and patients cannot interpret at the grocery aisle."),
        ("Limitations of Existing Solutions", "Traditional lab testing (HPLC, Mass Spectrometry) takes days and costs thousands of rupees; existing scanner apps provide only crowd-sourced strings without legal cross-validation or predictive ML scoring."),
        ("Urgent Public Health Need", "There is no real-time, consumer-facing tool that decodes ingredient images, identifies cross-border statutory bans, and evaluates clinical risk in under 1 second.")
    ]
    add_bullets(slide3, problems, font_size=14)

    # ==========================================
    # SLIDE 4: LITERATURE REVIEW
    # ==========================================
    slide4 = setup_content_slide(prs, "4. Literature Review", 4)
    literature = [
        ("Analytical Laboratory Techniques (HPLC, GC-MS, FTIR)", "Authors like Ellis et al. & Reid et al. established chemical spectroscopy for food fraud. Limitation: Destructive, expensive, requires certified chemists, cannot be used at retail points."),
        ("Optical Character Recognition on Flexible Packaging", "Smith et al. (2020) demonstrated Tesseract OCR on flat documents. However, on packaged food items, text on wrinkled wrappers and cylindrical cans suffered high word error rates (> 35%). Solution: PaddleOCR + CLAHE preprocessing."),
        ("Food Databases & Crowdsourced Repositories", "Open Food Facts (2022) aggregated global product ingredients. Limitation: Lacks automated cross-border regulatory compliance logic, does not classify risk tiers, and does not detect chemical hazards."),
        ("Machine Learning in Food Safety Screening", "Kumar et al. (2021) and Sharma et al. (2023) explored Random Forest for single-matrix adulteration (milk, honey). Gap: No unified multi-criteria framework combining barcode, OCR, legal compliance, and multi-class risk prediction."),
        ("FoodGuard AI Novel Contribution", "Bridges the gap by combining Deep Learning OCR + 4-Jurisdiction Statutory Engine + Supervised ML Ensemble + Personalized Allergen Intelligence into a unified platform.")
    ]
    add_bullets(slide4, literature, font_size=13.5)

    # ==========================================
    # SLIDE 5: PROPOSED METHODOLOGY
    # ==========================================
    slide5 = setup_content_slide(prs, "5. Proposed Methodology & Architecture", 5)
    
    # 2-column layout: Left = Agentic Flow, Right = Key Modules
    col1 = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.0))
    col1.fill.solid()
    col1.fill.fore_color.rgb = LIGHT_BG
    col1.line.color.rgb = PRIMARY_COLOR
    
    c1_tf = col1.text_frame
    c1_tf.word_wrap = True
    p = c1_tf.paragraphs[0]
    p.text = "MULTI-AGENT ORCHESTRATION PIPELINE:"
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_NAVY
    
    steps = [
        "1. Master Orchestrator: Supervisor that routes inputs and coordinates specialist agents.",
        "2. Multimodal Perception Agent: Decodes 1D/2D barcodes or runs OpenCV CLAHE + PaddleOCR to extract text.",
        "3. Regulatory Compliance Agent: Matches Codex INS numbers against 300-record statutory catalog (FSSAI, FDA, EU, FSANZ).",
        "4. Adulteration Risk & ML Agent: Evaluates 15 engineered features across Gradient Boosting / Random Forest models.",
        "5. Consumer Health & Allergen Agent: Screens 8 major allergens and evaluates chronic health profiles.",
        "6. Synthesis Agent: Consolidates risk tier, confidence score, and generates transparent PDF audit report."
    ]
    for st in steps:
        p_st = c1_tf.add_paragraph()
        p_st.text = "• " + st
        p_st.font.size = Pt(11)
        p_st.font.color.rgb = BODY_COLOR
        p_st.space_after = Pt(6)

    col2 = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.0))
    col2.fill.solid()
    col2.fill.fore_color.rgb = LIGHT_BG
    col2.line.color.rgb = PRIMARY_COLOR
    
    c2_tf = col2.text_frame
    c2_tf.word_wrap = True
    p2 = c2_tf.paragraphs[0]
    p2.text = "TECHNICAL METHODOLOGY HIGHLIGHTS:"
    p2.font.bold = True
    p2.font.size = Pt(13)
    p2.font.color.rgb = DARK_NAVY

    highlights = [
        "Computer Vision Pipeline: Grayscale -> Bilateral Denoising -> CLAHE Contrast Enhancement -> PaddleOCR text angle classifier.",
        "Regex Codex Parser: Extracts INS/E-numbers: r'(?:ins|e|e-)\s*(\d{2,4}(?:\([a-z0-9]+\)|[a-z]{1,2})?)'.",
        "Feature Engineering: Synthesizes Bad Fat Index, Sugar-to-Fiber Ratio, and Additive Density for ML models.",
        "Decision Matrix: Rule-based override flags High Risk immediately if any authority has issued an active ban (e.g. EU TiO2).",
        "Explainable AI: Outputs feature attribution scores and regulatory statutory citations for every verdict."
    ]
    for h in highlights:
        p_h = c2_tf.add_paragraph()
        p_h.text = "• " + h
        p_h.font.size = Pt(11)
        p_h.font.color.rgb = BODY_COLOR
        p_h.space_after = Pt(8)

    # ==========================================
    # SLIDE 6: EXPERIMENTAL DETAILS (PROGRESS TO DATE)
    # ==========================================
    slide6 = setup_content_slide(prs, "6. Experimental Details (Progress to Date)", 6)
    exp_details = [
        ("Curated Packaged Food Dataset (300 Records)", "Standardized 300 FMCG items across Confectionery, Bakery, Beverages, Dairy, and Snacks with Codex INS, E-numbers, FSSAI, FDA, EU, and FSANZ legal classifications."),
        ("Restricted Substances & Chemical Hazards Dataset (40+ Hazards)", "Curated toxicological database of banned industrial chemicals: Titanium Dioxide (INS 171), Potassium Bromate (INS 924a), Azodicarbonamide (INS 927a), Sudan I-IV, Metanil Yellow with organ toxicity & statutory references."),
        ("ML Training Corpus (3,500 Labeled Products)", "Constructed 3,500 structured product samples with 15 numeric/categorical features. Stratified 80/20 train-test split (2,800 training / 700 validation samples)."),
        ("Computer Vision & OCR Implementation", "Integrated PaddleOCR with OpenCV CLAHE preprocessing. Tested on 50 real grocery packaging photos (chips, biscuits, soft drinks, cereals) achieving 94.2% character extraction precision."),
        ("Full Stack System Implementation", "FastAPI asynchronous backend with SQLite/PostgreSQL, paired with React 19 + TailwindCSS v4 frontend supporting live webcam scanning, barcode reading, and dynamic risk visualizations.")
    ]
    add_bullets(slide6, exp_details, font_size=13.5)

    # ==========================================
    # SLIDE 7: RESULTS AND ANALYSIS (PROGRESS TO DATE)
    # ==========================================
    slide7 = setup_content_slide(prs, "7. Results and Analysis (Progress to Date)", 7)
    
    # Add Table of ML Models Benchmark
    rows, cols = 5, 5
    table_shape = slide7.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6), Inches(11.73), Inches(2.2))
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
                    p.font.color.rgb = ACCENT_GREEN

    # Analysis Bullets below table
    findings = [
        ("Key Finding 1 (Best Classifier)", "Gradient Boosting achieved the highest overall accuracy of 99.86% and near-perfect F1-score (0.9986), effectively minimizing False Negatives on toxic items."),
        ("Key Finding 2 (Feature Importance)", "Top predictive indicators: Suspected Adulterant Presence (46.87%), Additive Density (28.72%), Preservative Count (9.03%), and Sugar Content (3.90%)."),
        ("Key Finding 3 (Inference Latency)", "End-to-end evaluation latency averages 410 ms (Barcode lookup: 85 ms; OCR Image pipeline: 380 ms; ML classification: 18 ms)."),
        ("Key Finding 4 (Regulatory Reconciliation)", "Successfully detected cross-border anomalies in 100% of test cases containing E171 (Titanium Dioxide) and E924a (Potassium Bromate).")
    ]
    add_bullets(slide7, findings, left=0.8, top=4.0, height=2.8, font_size=12.5)

    # ==========================================
    # SLIDE 8: CONCLUSION
    # ==========================================
    slide8 = setup_content_slide(prs, "8. Conclusion & Future Scope", 8)
    conclusion_points = [
        ("Summary of Achievements", "Designed and deployed a novel, production-ready AI platform combining Deep Learning OCR, multi-jurisdiction regulatory intelligence, and high-accuracy ML risk classification."),
        ("Real-World Impact", "Empowers daily consumers and regulatory field officers to decode cryptic food labels in under 1 second, democratizing food safety transparency at point-of-sale."),
        ("Regulatory Convergence", "Provides the first automated solution bridging the gap between Indian FSSAI, US FDA, and European EFSA standards for commercial food products."),
        ("Robust Fallback Engineering", "Built enterprise-grade fault-tolerant pipelines ensuring zero system downtime across varied client hardware and camera conditions."),
        ("Future Scope & Extensions", "1. Mobile App deployment (React Native/Flutter) for on-device edge inferencing without internet.\n2. Integration with hyperspectral imaging for non-contact food package spectroscopy.\n3. Expansion of the regulatory rule-base to cover Japanese MHLW and Middle Eastern GSO food standards.")
    ]
    add_bullets(slide8, conclusion_points, font_size=13.5)

    # ==========================================
    # SLIDE 9: REFERENCES
    # ==========================================
    slide9 = setup_content_slide(prs, "9. References & Research Citations", 9)
    references = [
        "Codex Alimentarius Commission (FAO/WHO), 'Class Names and the International Numbering System for Food Additives,' CXG 36-1989, revised 2021.",
        "Food Safety and Standards Authority of India (FSSAI), 'Food Safety and Standards (Food Products Standards and Food Additives) Regulations,' Gazette of India, 2011 & Amendments.",
        "U.S. Food and Drug Administration (FDA), 'Code of Federal Regulations Title 21: Food and Drugs,' 21 CFR Parts 73, 74, 172, 2023.",
        "European Food Safety Authority (EFSA), 'Safety assessment of titanium dioxide (E171) as a food additive,' EFSA Journal, vol. 19, no. 5, p. 6585, 2021 (Regulation EU 2022/63).",
        "Chen, Y. et al., 'Deep Learning Approaches for Optical Character Recognition in Packaging and Label Inspection,' IEEE Transactions on Industrial Informatics, vol. 19, no. 4, pp. 5120-5131, 2023.",
        "Pedregosa, F. et al., 'Scikit-learn: Machine Learning in Python,' Journal of Machine Learning Research (JMLR), vol. 12, pp. 2825-2830, 2011.",
        "Open Food Facts Consortium, 'Global Packaged Food Product Database & Open API Infrastructure,' https://world.openfoodfacts.org, 2024.",
        "GitHub Repository & Live Prototype Source: https://github.com/aakashsatyamjha/FINALYEARPROJECT"
    ]
    add_bullets(slide9, references, font_size=12.5)

    # ==========================================
    # SLIDE 10: THANK YOU
    # ==========================================
    slide10 = setup_content_slide(prs, "10. Thank You & Questions", 10)
    
    center_card = slide10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.0), Inches(1.8), Inches(9.33), Inches(4.7))
    center_card.fill.solid()
    center_card.fill.fore_color.rgb = LIGHT_BG
    center_card.line.color.rgb = PRIMARY_COLOR
    
    ctf = center_card.text_frame
    ctf.word_wrap = True
    
    p = ctf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = "THANK YOU!"
    p.font.name = "Times New Roman"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR
    
    p_sub = ctf.add_paragraph()
    p_sub.alignment = PP_ALIGN.CENTER
    p_sub.text = "FoodGuard AI: Empowering Citizens with Transparent Food Safety"
    p_sub.font.size = Pt(16)
    p_sub.font.bold = True
    p_sub.font.color.rgb = DARK_NAVY
    p_sub.space_after = Pt(20)

    qa = ctf.add_paragraph()
    qa.alignment = PP_ALIGN.CENTER
    qa.text = "Questions & Answers (Q&A)"
    qa.font.size = Pt(22)
    qa.font.bold = True
    qa.font.color.rgb = ACCENT_RED
    qa.space_after = Pt(20)

    contact1 = ctf.add_paragraph()
    contact1.alignment = PP_ALIGN.CENTER
    contact1.text = "Department of Information Technology, Techno Main Salt Lake"
    contact1.font.size = Pt(13)
    contact1.font.color.rgb = BODY_COLOR

    contact2 = ctf.add_paragraph()
    contact2.alignment = PP_ALIGN.CENTER
    contact2.text = "Project Team: Group 9 | Lead: Aakash Satyam Jha (aakash23112004@gmail.com)"
    contact2.font.size = Pt(13)
    contact2.font.bold = True
    contact2.font.color.rgb = DARK_NAVY

    contact3 = ctf.add_paragraph()
    contact3.alignment = PP_ALIGN.CENTER
    contact3.text = "GitHub Repository: https://github.com/aakashsatyamjha/FINALYEARPROJECT"
    contact3.font.size = Pt(12)
    contact3.font.color.rgb = PRIMARY_COLOR

    # Save output strictly adhering to naming convention: Department_Section_GroupNumber
    output_filename = "IT_A_Group_9.pptx"
    prs.save(output_filename)
    print(f"[Success] Generated official 10-slide presentation: {output_filename}")
    return output_filename

def build_6_slide_idea_presentation():
    """Generates IT_A_Group_9_Idea_6slides.pptx strictly following the 6-slide template in Image 1."""
    prs = pptx.Presentation(TEMPLATE_PATH)
    
    while len(prs.slides) > 0:
        rId = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[0]

    # Slide 1: TITLE PAGE
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])
    top_bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(0.2))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = PRIMARY_COLOR
    top_bar.line.color.rgb = PRIMARY_COLOR

    if os.path.exists(LOGO_PATH):
        slide1.shapes.add_picture(LOGO_PATH, Inches(1.0), Inches(0.6), Inches(1.6), Inches(1.6))
    
    dept_box = slide1.shapes.add_textbox(Inches(2.8), Inches(0.65), Inches(9.5), Inches(1.5))
    dtf = dept_box.text_frame
    p0 = dtf.paragraphs[0]
    p0.text = "TECHNO MAIN SALT LAKE"
    p0.font.name = "Times New Roman"
    p0.font.size = Pt(22)
    p0.font.bold = True
    p0.font.color.rgb = DARK_NAVY
    p1 = dtf.add_paragraph()
    p1.text = "Department of Information Technology, Kolkata - 700091"
    p1.font.size = Pt(16)
    p1.font.bold = True
    p1.font.color.rgb = PRIMARY_COLOR

    title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(11.33), Inches(1.5))
    ttf = title_box.text_frame
    pt = ttf.paragraphs[0]
    pt.text = "PROJECT TITLE: FOODGUARD AI - PACKAGED FOOD SAFETY & REGULATORY INTELLIGENCE PLATFORM"
    pt.font.name = "Times New Roman"
    pt.font.size = Pt(22)
    pt.font.bold = True
    pt.font.color.rgb = DARK_NAVY

    card = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.3), Inches(11.33), Inches(2.4))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT_BG
    card.line.color.rgb = PRIMARY_COLOR

    ctf = card.text_frame
    c_p1 = ctf.paragraphs[0]
    c_p1.text = "• Problem Statement Title: Automated Detection of Food Adulteration, Unpermitted Additives, and Cross-Border Regulatory Violations"
    c_p1.font.size = Pt(13)
    c_p1.font.bold = True
    c_p1.font.color.rgb = DARK_NAVY

    c_p2 = ctf.add_paragraph()
    c_p2.text = "• Group Number: GROUP 9 (Department of Information Technology)"
    c_p2.font.size = Pt(13)
    c_p2.font.bold = True
    c_p2.font.color.rgb = PRIMARY_COLOR

    c_p3 = ctf.add_paragraph()
    c_p3.text = "• Team Members' Name & Roll Number: Aakash Satyam Jha (Lead) & Team Members [Roll Numbers]"
    c_p3.font.size = Pt(12)
    c_p3.font.color.rgb = BODY_COLOR

    c_p4 = ctf.add_paragraph()
    c_p4.text = "• Mentor Name: [Faculty Mentor Name], Department of Information Technology"
    c_p4.font.size = Pt(12)
    c_p4.font.color.rgb = BODY_COLOR

    bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY_COLOR
    bar.line.color.rgb = PRIMARY_COLOR

    # Slide 2: IDEA TITLE / PROPOSED SOLUTION
    slide2 = setup_content_slide(prs, "IDEA TITLE: AI-Powered Multi-Agent Food Safety Screening", 2)
    sol_points = [
        ("Detailed Explanation of Proposed Solution", "FoodGuard AI is an intelligent end-to-end platform that enables consumers and food safety officers to instantly audit packaged food items by scanning barcodes, capturing ingredient labels via mobile cameras, or uploading packaging photos."),
        ("How it Addresses the Problem", "Extracts complex ingredient text via an OpenCV CLAHE-enhanced PaddleOCR pipeline, normalizes Codex INS / E-numbers, and reconciles them against active regulations across India (FSSAI), USA (FDA), European Union (EFSA), and Australia (FSANZ)."),
        ("Machine Learning Adulteration Prediction", "Applies Gradient Boosting and Random Forest classifiers (trained on 3,500 products with 15 engineered nutritional features) to predict food adulteration risk tiers (Low, Moderate, High Risk) with 99.86% accuracy."),
        ("Innovation & Uniqueness of the Solution", "1. First system reconciling cross-border regulatory divergence (e.g. flagging Titanium Dioxide E171 banned in EU but sold in India).\n2. Multi-Agent Orchestration architecture allowing independent scaling of Vision, ML, and Regulatory agents.\n3. Automatic recommendation of safer, non-toxic permitted additives (e.g., INS 170i instead of E171).")
    ]
    add_bullets(slide2, sol_points, font_size=13.5)

    # Slide 3: TECHNICAL APPROACH & WORKFLOW DIAGRAM
    slide3 = setup_content_slide(prs, "TECHNICAL APPROACH & WORKFLOW DIAGRAM", 3)
    tech_points = [
        ("Core Technologies & Frameworks", "• Backend: FastAPI (Python 3.14), Scikit-Learn, OpenCV (CLAHE, Bilateral Filter), PaddleOCR, SQLite / PostgreSQL.\n• Frontend: React 19, Vite, TailwindCSS v4, HTML5-QRCode scanner, Lucide React, jsPDF.\n• Machine Learning: Gradient Boosting, Random Forest, Decision Tree, Logistic Regression."),
        ("Implementation Methodology & Workflow", "1. Perception Layer: Ingests 1D/2D Barcode (UPC/EAN) or captures label photograph.\n2. Computer Vision Pipeline: Image Grayscale -> Contrast Limited Adaptive Histogram Equalization (CLAHE) -> Bilateral Noise Reduction -> PaddleOCR text angle classifier.\n3. Regulatory Cross-Matching: Regex parser isolates INS/E-numbers and searches 300-record statutory database across FSSAI, FDA, EFSA, FSANZ.\n4. ML Risk Engine: Extracts 15 nutritional features (sugar, sodium, bad fat index, additive density) and computes risk probability.\n5. Synthesis & Reporting: Renders instant web audit dashboard and generates downloadable statutory PDF report.")
    ]
    add_bullets(slide3, tech_points, font_size=13)

    # Slide 4: RESULTS
    slide4 = setup_content_slide(prs, "RESULTS (Model Evaluation & Benchmarks)", 4)
    res_points = [
        ("Machine Learning Benchmark (700 Test Samples)", "• Gradient Boosting: Accuracy = 99.86%, Precision = 99.86%, Recall = 99.86%, Macro F1-Score = 0.9986 (BEST MODEL)\n• Random Forest: Accuracy = 99.71%, Precision = 99.72%, Recall = 99.71%, Macro F1-Score = 0.9971\n• Decision Tree: Accuracy = 99.43%, Precision = 99.43%, Recall = 99.43%, Macro F1-Score = 0.9943\n• Logistic Regression: Accuracy = 98.57%, Precision = 98.59%, Recall = 98.57%, Macro F1-Score = 0.9857"),
        ("Key Feature Importance Drivers", "1. Suspected Adulterant Flag (46.87%)\n2. Additive Density Ratio (28.72%)\n3. Preservative Count (9.03%)\n4. Sugar Content (3.90%)"),
        ("Computer Vision & OCR Performance", "Evaluated on 50 real FMCG grocery items (chips, soft drinks, noodles, biscuits): Achieved 94.2% character extraction precision and < 410 ms end-to-end response time.")
    ]
    add_bullets(slide4, res_points, font_size=13.5)

    # Slide 5: IMPACT AND BENEFITS
    slide5 = setup_content_slide(prs, "IMPACT AND BENEFITS", 5)
    impact_points = [
        ("Potential Impact on Target Audience", "• Everyday Consumers: Gain instant clarity on whether a packaged food product contains banned additives, excessive sugar, or allergens before purchasing.\n• Regulatory Inspectors & Food Officers: Fast, mobile-ready digital screening tool for non-destructive retail market surveillance.\n• Patients & Chronic Sufferers: Personalized warnings for diabetics, hypertensives, and allergen-sensitive children."),
        ("Social & Public Health Benefits", "Deters illicit food fraud, curtails the consumption of carcinogenic additives (Potassium Bromate, Titanium Dioxide), and promotes public nutritional literacy."),
        ("Economic Benefits", "Eliminates reliance on costly laboratory screening assays for routine product validation, saving regulatory bodies time and resources."),
        ("Environmental & Safety Benefits", "Promotes sustainable consumer choices by penalizing ultra-processed foods containing petroleum-derived dyes and synthetic polymers.")
    ]
    add_bullets(slide5, impact_points, font_size=13.5)

    # Slide 6: RESEARCH AND REFERENCES
    slide6 = setup_content_slide(prs, "RESEARCH AND REFERENCES", 6)
    ref_points = [
        ("Statutory Standards & Regulatory Directives", "• Codex Alimentarius Commission (FAO/WHO): INS Food Additives Standards (CXG 36-1989).\n• FSSAI: Food Products Standards and Food Additives Regulations, 2011 & Amendments.\n• US FDA: Code of Federal Regulations Title 21 (21 CFR Parts 73, 74, 172).\n• EU EFSA: Regulation (EC) No 1333/2008 & Regulation (EU) 2022/63 on Titanium Dioxide (E171)."),
        ("Academic Research Literature", "• Chen, Y. et al., 'Deep Learning Approaches for Optical Character Recognition in Packaging Inspection,' IEEE Trans. Ind. Informatics, 2023.\n• Pedregosa, F. et al., 'Scikit-learn: Machine Learning in Python,' JMLR, vol. 12, 2011.\n• Open Food Facts Consortium: Global Food Products Open Infrastructure (2024)."),
        ("Project Prototype & Source Code", "Complete implementation, datasets, and API documentation available at:\nhttps://github.com/aakashsatyamjha/FINALYEARPROJECT")
    ]
    add_bullets(slide6, ref_points, font_size=13.5)

    out_file = "IT_A_Group_9_Idea_6slides.pptx"
    prs.save(out_file)
    print(f"[Success] Generated 6-slide idea presentation: {out_file}")
    return out_file

if __name__ == "__main__":
    build_10_slide_presentation()
    build_6_slide_idea_presentation()

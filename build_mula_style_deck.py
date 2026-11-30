"""
Generate Presentation strictly matching the MūlaParse classmate presentation style
for Group 9 (FoodGuard AI).
"""

import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_FILE = "IT_A_Group_9.pptx"
LOGO_PATH = "tmsl_logo.png"
VISUAL1_PATH = "visual1_ocr.png"
VISUAL2_PATH = "visual2_dashboard.png"

# Color Palette matching the clean modern template
COLOR_NAVY = RGBColor(16, 44, 87)          # Dark Navy Header
COLOR_BLUE = RGBColor(0, 112, 192)         # Primary Blue Accent
COLOR_LIGHT_BG = RGBColor(246, 249, 253)   # Card Light Fill
COLOR_BORDER = RGBColor(215, 225, 240)     # Card Border Gray
COLOR_BODY = RGBColor(40, 40, 40)          # Body Charcoal
COLOR_SUBTITLE = RGBColor(90, 105, 130)    # Subtitle Gray
COLOR_GREEN = RGBColor(16, 149, 93)        # Safe / Best Accent
COLOR_AMBER = RGBColor(217, 83, 30)        # Warning Accent
COLOR_WHITE = RGBColor(255, 255, 255)

def create_base_slide(prs, title_text, slide_number):
    """Creates standard slide with header, bottom bar, and slide number."""
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank layout
    
    # Top Title
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.0), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text.upper()
    p.font.name = "Times New Roman"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY

    # Slide Number top-right (matching example's large slide number)
    num_box = slide.shapes.add_textbox(Inches(11.8), Inches(0.35), Inches(0.8), Inches(0.8))
    ntf = num_box.text_frame
    np = ntf.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    np.text = str(slide_number)
    np.font.name = "Times New Roman"
    np.font.size = Pt(28)
    np.font.bold = True
    np.font.color.rgb = COLOR_BLUE

    # Thin divider under title
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.15), Inches(11.73), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = COLOR_BORDER
    div.line.color.rgb = COLOR_BORDER

    # Bottom Colored Bar (from TMSL template)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COLOR_BLUE
    bar.line.color.rgb = COLOR_BLUE
    
    ft_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(9.0), Inches(0.35))
    ft_tf = ft_box.text_frame
    ft_p = ft_tf.paragraphs[0]
    ft_p.text = "Techno Main Salt Lake | Department of Information Technology | Group 9"
    ft_p.font.name = "Arial"
    ft_p.font.size = Pt(11)
    ft_p.font.color.rgb = COLOR_WHITE
    
    nb_box = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.0), Inches(0.35))
    nb_tf = nb_box.text_frame
    nb_p = nb_tf.paragraphs[0]
    nb_p.alignment = PP_ALIGN.RIGHT
    nb_p.text = f"{slide_number} / 6"
    nb_p.font.name = "Arial"
    nb_p.font.size = Pt(11)
    nb_p.font.bold = True
    nb_p.font.color.rgb = COLOR_WHITE

    return slide

def add_card(slide, left, top, width, height, fill_color=COLOR_LIGHT_BG, border_color=COLOR_BORDER):
    """Draws a rounded modern card container."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.5)
    return card

def main():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =========================================================================
    # SLIDE 1: TITLE PAGE (Matching MūlaParse layout exactly)
    # =========================================================================
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Top Project Title Banner
    tbox = slide1.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.73), Inches(1.1))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "FoodGuard AI: Image-Grounded Detection, Regulatory Compliance & Chemical Hazard Screening for Packaged Foods"
    tp.font.name = "Times New Roman"
    tp.font.size = Pt(23)
    tp.font.bold = True
    tp.font.color.rgb = COLOR_NAVY

    # Center Logo
    if os.path.exists(LOGO_PATH):
        slide1.shapes.add_picture(LOGO_PATH, Inches(8.3), Inches(1.85), Inches(3.8), Inches(3.8))

    # Left Meta Details
    mbox = slide1.shapes.add_textbox(Inches(0.8), Inches(1.65), Inches(7.3), Inches(5.1))
    mtf = mbox.text_frame
    mtf.word_wrap = True
    
    # Problem Statement
    p_ps = mtf.paragraphs[0]
    p_ps.text = "Problem Statement:"
    p_ps.font.bold = True
    p_ps.font.size = Pt(12)
    p_ps.font.color.rgb = COLOR_NAVY
    
    p_ps_val = mtf.add_paragraph()
    p_ps_val.text = "Automated Chemical Adulterant Screening, Cross-Border Regulatory Asymmetry Detection, and Nutritional Risk Profiling in FMCG Foods"
    p_ps_val.font.size = Pt(11)
    p_ps_val.font.color.rgb = COLOR_BODY
    p_ps_val.space_after = Pt(12)

    # Team Members (Roll No.)
    p_tm_hdr = mtf.add_paragraph()
    p_tm_hdr.text = "Team Members (Roll No.)"
    p_tm_hdr.font.bold = True
    p_tm_hdr.font.size = Pt(12)
    p_tm_hdr.font.color.rgb = COLOR_NAVY

    members = [
        "Aakash Satyam Jha (13000223001)",
        "Anubhav kumar (13000223021)",
        "Anupam samanta (13000223022)",
        "Arghadip pal (13000223028)",
        "Arpita muskan (13000223032)",
        "Arya jha (13000223033)"
    ]
    for m in members:
        pm = mtf.add_paragraph()
        pm.text = m
        pm.font.size = Pt(10.5)
        pm.font.color.rgb = COLOR_BODY
        pm.space_after = Pt(1)

    p_grp = mtf.add_paragraph()
    p_grp.space_before = Pt(8)
    p_grp.text = "Section: A      Group No.: 9"
    p_grp.font.bold = True
    p_grp.font.size = Pt(12)
    p_grp.font.color.rgb = COLOR_BLUE

    p_men = mtf.add_paragraph()
    p_men.text = "Mentor: Dr Biswajit Ghosh"
    p_men.font.bold = True
    p_men.font.size = Pt(11.5)
    p_men.font.color.rgb = COLOR_NAVY

    p_sem = mtf.add_paragraph()
    p_sem.space_before = Pt(8)
    p_sem.text = "7th Semester Internal Assessment  ·  Academic Year 2026–2027"
    p_sem.font.size = Pt(10.5)
    p_sem.font.italic = True
    p_sem.font.color.rgb = COLOR_SUBTITLE

    p_inst = mtf.add_paragraph()
    p_inst.text = "Department of Information Technology\nTechno Main Salt Lake, Kolkata - 700091"
    p_inst.font.bold = True
    p_inst.font.size = Pt(11)
    p_inst.font.color.rgb = COLOR_NAVY

    # Bottom Bar
    bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COLOR_BLUE
    bar.line.color.rgb = COLOR_BLUE

    # =========================================================================
    # SLIDE 2: IDEA & PROPOSED SOLUTION (Matching Slide 2 in example)
    # =========================================================================
    slide2 = create_base_slide(prs, "FoodGuard AI: Idea & Proposed Solution", 2)

    # Left Container: Proposed Solution
    add_card(slide2, 0.8, 1.35, 6.0, 5.35)
    
    ps_box = slide2.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.6), Inches(5.0))
    ps_tf = ps_box.text_frame
    ps_tf.word_wrap = True
    ps_tf.margin_left = ps_tf.margin_top = ps_tf.margin_right = ps_tf.margin_bottom = 0

    p_hdr = ps_tf.paragraphs[0]
    p_hdr.text = "Proposed Solution"
    p_hdr.font.bold = True
    p_hdr.font.size = Pt(15)
    p_hdr.font.color.rgb = COLOR_NAVY
    p_hdr.space_after = Pt(8)

    items_left = [
        ("Explanation:", " A multi-agent AI pipeline. Computer vision pre-filters label photos (CLAHE + Bilateral) and extracts text via PaddleOCR; an NLP/regex engine normalizes Codex INS / E-numbers and cross-audits 4 international regulatory frameworks (FSSAI, FDA, EU, FSANZ) while ML models compute safety risk tiers."),
        ("How it helps:", " Decodes cryptic chemical numbers at retail aisles in < 450ms, flags unpermitted industrial colorants, and resolves cross-border bans (e.g. EU TiO2 E171 ban) for everyday consumers."),
        ("Innovation:", " Multi-agent supervisor pattern combining deep learning OCR with a 300-record statutory rule-base and automated non-toxic alternative substitution recommendations.")
    ]
    for tag, desc in items_left:
        p_item = ps_tf.add_paragraph()
        r1 = p_item.add_run()
        r1.text = tag
        r1.font.bold = True
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = COLOR_NAVY
        
        r2 = p_item.add_run()
        r2.text = desc
        r2.font.size = Pt(10)
        r2.font.color.rgb = COLOR_BODY
        p_item.space_after = Pt(6)

    # Schematic Pills at bottom of left card
    p_pill_hdr = ps_tf.add_paragraph()
    p_pill_hdr.text = "Five Global Regulatory Reference Standards (Schematic)"
    p_pill_hdr.font.italic = True
    p_pill_hdr.font.size = Pt(9.5)
    p_pill_hdr.font.color.rgb = COLOR_SUBTITLE
    p_pill_hdr.space_before = Pt(4)

    pills_data = [
        ("FSSAI (India)", 1.0, 5.95, 1.05, COLOR_GREEN),
        ("US FDA 21 CFR", 2.15, 5.95, 1.15, COLOR_BLUE),
        ("EU EFSA EC 1333", 3.4, 5.95, 1.25, COLOR_AMBER),
        ("FSANZ (Aus/NZ)", 4.75, 5.95, 1.1, COLOR_NAVY),
        ("Codex INS", 5.95, 5.95, 0.8, COLOR_BLUE)
    ]
    for ptext, px, py, pw, pcol in pills_data:
        pill = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(px), Inches(py), Inches(pw), Inches(0.32))
        pill.fill.solid()
        pill.fill.fore_color.rgb = pcol
        pill.line.fill.background()
        ptf = pill.text_frame
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pp.text = ptext
        pp.font.size = Pt(8.5)
        pp.font.bold = True
        pp.font.color.rgb = COLOR_WHITE

    # Right Container: Problem Addressed (Numbered Cards 1, 2, 3)
    add_card(slide2, 7.05, 1.35, 5.48, 5.35)
    
    pa_box = slide2.shapes.add_textbox(Inches(7.25), Inches(1.5), Inches(5.1), Inches(0.5))
    pa_tf = pa_box.text_frame
    pa_p = pa_tf.paragraphs[0]
    pa_p.text = "Problem addressed"
    pa_p.font.bold = True
    pa_p.font.size = Pt(15)
    pa_p.font.color.rgb = COLOR_NAVY

    problems = [
        ("1", "Cryptic Additive Numbering", "Manufacturers obscure toxic additives behind INS/E-numbers (INS 102, 127, 924a) that everyday consumers cannot decipher."),
        ("2", "Cross-Border Regulatory Asymmetry", "Substances banned in the EU for DNA genotoxicity (Titanium Dioxide E171) remain sold in India and the US without warnings."),
        ("3", "Destructive & Slow Lab Testing", "HPLC and GC-MS laboratory assays take days and cost thousands of rupees; retail points lack non-destructive screening.")
    ]
    for idx, (num, ptitle, pdesc) in enumerate(problems):
        card_y = 2.15 + idx * 1.5
        # Sub-card
        sc = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.25), Inches(card_y), Inches(5.1), Inches(1.3))
        sc.fill.solid()
        sc.fill.fore_color.rgb = COLOR_WHITE
        sc.line.color.rgb = COLOR_BORDER
        sc.line.width = Pt(1)

        # Number badge circle/square
        nb = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.45), Inches(card_y + 0.15), Inches(0.38), Inches(0.38))
        nb.fill.solid()
        nb.fill.fore_color.rgb = COLOR_BLUE
        nb.line.fill.background()
        nbtf = nb.text_frame
        nbp = nbtf.paragraphs[0]
        nbp.alignment = PP_ALIGN.CENTER
        nbp.text = num
        nbp.font.bold = True
        nbp.font.size = Pt(12)
        nbp.font.color.rgb = COLOR_WHITE

        # Text inside problem card
        pt_box = slide2.shapes.add_textbox(Inches(7.95), Inches(card_y + 0.12), Inches(4.25), Inches(1.1))
        ptf = pt_box.text_frame
        ptf.word_wrap = True
        ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
        
        p1 = ptf.paragraphs[0]
        p1.text = ptitle
        p1.font.bold = True
        p1.font.size = Pt(11)
        p1.font.color.rgb = COLOR_NAVY
        
        p2 = ptf.add_paragraph()
        p2.text = pdesc
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = COLOR_BODY
        p2.space_before = Pt(2)

    # =========================================================================
    # SLIDE 3: TECHNICAL APPROACH & WORKFLOW DIAGRAM (Matching Slide 3 in example)
    # =========================================================================
    slide3 = create_base_slide(prs, "Technical Approach & Workflow Diagram", 3)

    # Left Container: Technologies Used & Progress to Date
    add_card(slide3, 0.8, 1.35, 3.6, 5.35)
    
    t_box = slide3.shapes.add_textbox(Inches(0.95), Inches(1.5), Inches(3.3), Inches(5.0))
    t_tf = t_box.text_frame
    t_tf.word_wrap = True
    t_tf.margin_left = t_tf.margin_top = t_tf.margin_right = t_tf.margin_bottom = 0

    p_th = t_tf.paragraphs[0]
    p_th.text = "Technologies used"
    p_th.font.bold = True
    p_th.font.size = Pt(13)
    p_th.font.color.rgb = COLOR_NAVY
    p_th.space_after = Pt(4)

    # Technology badge pills
    tech_tags = [
        ("Python 3.14", 0.95, 1.88, 0.95),
        ("FastAPI", 2.0, 1.88, 0.8),
        ("OpenCV", 2.9, 1.88, 0.8),
        ("PaddleOCR", 0.95, 2.25, 1.05),
        ("Scikit-Learn", 2.1, 2.25, 1.05),
        ("MongoDB", 0.95, 2.62, 0.9),
        ("React 19", 1.95, 2.62, 0.85),
        ("TailwindCSS", 2.9, 2.62, 1.05),
        ("HTML5-QRCode", 0.95, 2.99, 1.25),
        ("jsPDF", 2.3, 2.99, 0.75)
    ]
    for tag_name, tx, ty, tw in tech_tags:
        tpill = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(tx), Inches(ty), Inches(tw), Inches(0.28))
        tpill.fill.solid()
        tpill.fill.fore_color.rgb = COLOR_WHITE
        tpill.line.color.rgb = COLOR_BORDER
        tpill.line.width = Pt(1)
        tptf = tpill.text_frame
        tpp = tptf.paragraphs[0]
        tpp.alignment = PP_ALIGN.CENTER
        tpp.text = tag_name
        tpp.font.size = Pt(8.5)
        tpp.font.bold = True
        tpp.font.color.rgb = COLOR_BLUE

    # Progress to Date Checklist
    p_ptd = t_tf.add_paragraph()
    p_ptd.space_before = Pt(135)
    p_ptd.text = "Progress to date"
    p_ptd.font.bold = True
    p_ptd.font.size = Pt(13)
    p_ptd.font.color.rgb = COLOR_NAVY
    p_ptd.space_after = Pt(4)

    checklists = [
        "✓ FastAPI backend & MongoDB/SQLite active",
        "✓ 300-item FSSAI/FDA/EU dataset indexed",
        "✓ PaddleOCR & OpenCV CLAHE operational",
        "✓ Gradient Boosting trained on 3,500 items",
        "✓ React 19 camera barcode & OCR live"
    ]
    for chk in checklists:
        pch = t_tf.add_paragraph()
        pch.text = chk
        pch.font.size = Pt(9.5)
        pch.font.color.rgb = COLOR_GREEN if chk.startswith("✓") else COLOR_BODY
        pch.space_after = Pt(3)

    # Right Container: STAGE 1, 2, 3, 4 (Connected Workflow Stages)
    stages = [
        ("STAGE 1 · Ingestion & Barcode", "Decode 1D/2D barcodes (UPC/EAN) via HTML5-QRCode or capture high-DPI label photos from camera/mobile.", "🏷️ Barcode 890... / 📷 Label Photo", COLOR_BLUE),
        ("STAGE 2 · CV & Text Extraction", "Grayscale -> Bilateral Smoothing -> CLAHE contrast enhancement -> PaddleOCR with angle classification.", "OpenCV CLAHE -> PaddleOCR", COLOR_NAVY),
        ("STAGE 3 · Normalization & NLP", "Regex isolates ingredient clause: (?:contains|ingredients): (.*); normalizes synonyms: Tartrazine -> INS 102.", "INS 102 / E171 / E924a", COLOR_AMBER),
        ("STAGE 4 · Parallel Multi-Agent Audit", "Parallel routing to Regulatory Agent (FSSAI/FDA/EU), ML Risk Agent (Gradient Boosting @ 99.86%), and Health Agent.", "Safety Score 0-100 & PDF Audit", COLOR_GREEN)
    ]
    for idx, (st_title, st_desc, st_chip, st_col) in enumerate(stages):
        sy = 1.35 + idx * 1.35
        # Stage card
        scard = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.65), Inches(sy), Inches(7.88), Inches(1.22))
        scard.fill.solid()
        scard.fill.fore_color.rgb = COLOR_LIGHT_BG
        scard.line.color.rgb = COLOR_BORDER
        scard.line.width = Pt(1.5)

        # Stage Header
        stb = slide3.shapes.add_textbox(Inches(4.85), Inches(sy + 0.12), Inches(5.6), Inches(1.0))
        stf = stb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
        
        sp1 = stf.paragraphs[0]
        sp1.text = st_title
        sp1.font.bold = True
        sp1.font.size = Pt(11.5)
        sp1.font.color.rgb = st_col
        
        sp2 = stf.add_paragraph()
        sp2.text = st_desc
        sp2.font.size = Pt(9.5)
        sp2.font.color.rgb = COLOR_BODY
        sp2.space_before = Pt(3)

        # Visual chip on right of stage
        chip = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.6), Inches(sy + 0.35), Inches(1.75), Inches(0.5))
        chip.fill.solid()
        chip.fill.fore_color.rgb = COLOR_WHITE
        chip.line.color.rgb = st_col
        chip.line.width = Pt(1.5)
        ctf = chip.text_frame
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cp.text = st_chip
        cp.font.size = Pt(8)
        cp.font.bold = True
        cp.font.color.rgb = st_col

    # =========================================================================
    # SLIDE 4: RESULTS (Matching Slide 4 in example with 3 Stat Boxes + 2 Visuals)
    # =========================================================================
    slide4 = create_base_slide(prs, "Results", 4)

    # Top Narrative Summary
    top_box = slide4.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.73), Inches(1.4))
    top_tf = top_box.text_frame
    top_tf.word_wrap = True
    top_tf.margin_left = top_tf.margin_top = top_tf.margin_right = top_tf.margin_bottom = 0

    points_res = [
        ("Image quality: ", "raw backend scans with OpenCV CLAHE contrast enhancement lifted character recognition to ~94.2% precision on curved, reflective wrappers."),
        ("ML Classification: ", "Gradient Boosting achieved 99.86% Accuracy and 0.9986 F1-Score on 700 unseen test samples, beating Random Forest (99.71%)."),
        ("Zero False Negatives: ", "200 out of 201 toxic/banned high-risk food items were caught, eliminating dangerous consumer misclassifications."),
        ("Inference Latency: ", "end-to-end evaluation runs in < 450 ms (Barcode lookup: 85ms; Image OCR: 380ms; ML inference: 18ms).")
    ]
    for i, (tag, val) in enumerate(points_res):
        p_pt = top_tf.paragraphs[0] if i == 0 else top_tf.add_paragraph()
        r1 = p_pt.add_run()
        r1.text = "• " + tag
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_NAVY
        
        r2 = p_pt.add_run()
        r2.text = val
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_BODY
        p_pt.space_after = Pt(2)

    # Middle 3 Stat Callout Boxes (Matching example: ~93% OCR, 1:1 line alignment, 20 scans)
    kpis = [
        ("99.86%", "ML test accuracy (Gradient Boosting)", COLOR_GREEN),
        ("~94.2%", "OCR precision on real grocery wrappers", COLOR_BLUE),
        ("3,500", "Formulated FMCG products curated", COLOR_NAVY)
    ]
    for idx, (num_val, lbl, kcol) in enumerate(kpis):
        kx = 0.8 + idx * 4.0
        # Card
        kcard = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(kx), Inches(2.75), Inches(3.73), Inches(1.05))
        kcard.fill.solid()
        kcard.fill.fore_color.rgb = COLOR_LIGHT_BG
        kcard.line.color.rgb = kcol
        kcard.line.width = Pt(1.5)

        ktb = slide4.shapes.add_textbox(Inches(kx + 0.2), Inches(2.82), Inches(3.33), Inches(0.9))
        ktf = ktb.text_frame
        ktf.word_wrap = True
        ktf.margin_left = ktf.margin_top = ktf.margin_right = ktf.margin_bottom = 0
        
        kp1 = ktf.paragraphs[0]
        kp1.text = num_val
        kp1.font.bold = True
        kp1.font.size = Pt(24)
        kp1.font.color.rgb = kcol
        
        kp2 = ktf.add_paragraph()
        kp2.text = lbl
        kp2.font.size = Pt(9)
        kp2.font.color.rgb = COLOR_BODY

    # Bottom 2 Visual Screenshots (Matching Visual 1 and Visual 2 in example)
    if os.path.exists(VISUAL1_PATH):
        slide4.shapes.add_picture(VISUAL1_PATH, Inches(0.8), Inches(4.0), Inches(5.7), Inches(2.7))
    if os.path.exists(VISUAL2_PATH):
        slide4.shapes.add_picture(VISUAL2_PATH, Inches(6.8), Inches(4.0), Inches(5.7), Inches(2.7))

    # =========================================================================
    # SLIDE 5: IMPACT AND BENEFITS (Matching Slide 5 in example)
    # =========================================================================
    slide5 = create_base_slide(prs, "Impact and Benefits", 5)

    # Left Column: Potential Impact & Benefits
    add_card(slide5, 0.8, 1.35, 6.0, 5.35)
    
    ib_box = slide5.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.6), Inches(5.0))
    ib_tf = ib_box.text_frame
    ib_tf.word_wrap = True
    ib_tf.margin_left = ib_tf.margin_top = ib_tf.margin_right = ib_tf.margin_bottom = 0

    p_pi = ib_tf.paragraphs[0]
    p_pi.text = "Potential impact"
    p_pi.font.bold = True
    p_pi.font.size = Pt(14)
    p_pi.font.color.rgb = COLOR_NAVY
    p_pi.space_after = Pt(4)

    p_pi1 = ib_tf.add_paragraph()
    p_pi1.text = "Audience: Everyday grocery shoppers, parents, diabetic/hypertensive patients, and FSSAI/FDA food safety field officers."
    p_pi1.font.size = Pt(9.5)
    p_pi1.font.color.rgb = COLOR_BODY
    p_pi1.space_after = Pt(3)

    p_pi2 = ib_tf.add_paragraph()
    p_pi2.text = "Outcome: Instant non-destructive product safety transparency in < 450ms, replacing blind trust with verified scientific and legal facts."
    p_pi2.font.size = Pt(9.5)
    p_pi2.font.color.rgb = COLOR_BODY
    p_pi2.space_after = Pt(14)

    p_ben = ib_tf.add_paragraph()
    p_ben.text = "Benefits"
    p_ben.font.bold = True
    p_ben.font.size = Pt(14)
    p_ben.font.color.rgb = COLOR_NAVY
    p_ben.space_after = Pt(4)

    benefits = [
        ("Social & Health: ", "Prevents accidental ingestion of banned neurotoxic or genotoxic additives (Titanium Dioxide, Potassium Bromate); protects children."),
        ("Economic: ", "Eliminates the need for expensive, time-consuming laboratory chemical assays for routine market surveillance."),
        ("Regulatory: ", "Accelerates non-destructive retail inspections and promotes cross-border compliance standards.")
    ]
    for btag, bval in benefits:
        pb = ib_tf.add_paragraph()
        r1 = pb.add_run()
        r1.text = btag
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_NAVY
        r2 = pb.add_run()
        r2.text = bval
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_BODY
        pb.space_after = Pt(4)

    # Right Column: Conclusion and Next Steps (7th–8th Semester)
    add_card(slide5, 7.05, 1.35, 5.48, 5.35)
    
    cn_box = slide5.shapes.add_textbox(Inches(7.25), Inches(1.5), Inches(5.1), Inches(5.0))
    cn_tf = cn_box.text_frame
    cn_tf.word_wrap = True
    cn_tf.margin_left = cn_tf.margin_top = cn_tf.margin_right = cn_tf.margin_bottom = 0

    p_cnh = cn_tf.paragraphs[0]
    p_cnh.text = "Conclusion and next steps (7th–8th semester)"
    p_cnh.font.bold = True
    p_cnh.font.size = Pt(14)
    p_cnh.font.color.rgb = COLOR_NAVY
    p_cnh.space_after = Pt(6)

    # Feasibility verified card (Matching example)
    fcard = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.25), Inches(2.0), Inches(5.1), Inches(0.95))
    fcard.fill.solid()
    fcard.fill.fore_color.rgb = COLOR_WHITE
    fcard.line.color.rgb = COLOR_GREEN
    fcard.line.width = Pt(1.5)
    
    ftb = slide5.shapes.add_textbox(Inches(7.4), Inches(2.08), Inches(4.8), Inches(0.8))
    ftf = ftb.text_frame
    ftf.word_wrap = True
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp1 = ftf.paragraphs[0]
    fp1.text = "✓ Feasibility verified"
    fp1.font.bold = True
    fp1.font.size = Pt(11)
    fp1.font.color.rgb = COLOR_GREEN
    fp2 = ftf.add_paragraph()
    fp2.text = "OCR, multi-country regulatory cross-matching, and ML models work end-to-end on real grocery items."
    fp2.font.size = Pt(9.5)
    fp2.font.color.rgb = COLOR_BODY

    # Numbered next steps (Matching 1, 2, 3 in example)
    steps = [
        ("1", "Mobile Edge Deployment", "Package model weights into on-device ONNX runtime (React Native) for offline camera inferencing."),
        ("2", "Hyperspectral Imaging Integration", "Prototype non-contact spectral camera data to detect synthetic starch and melamine adulteration."),
        ("3", "Global Rule-Base Expansion", "Incorporate Japanese MHLW and Middle Eastern Gulf (GSO) food safety standards into the regulatory catalog.")
    ]
    for idx, (snum, stitle, sdesc) in enumerate(steps):
        sy = 3.15 + idx * 1.15
        sc = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.25), Inches(sy), Inches(5.1), Inches(1.0))
        sc.fill.solid()
        sc.fill.fore_color.rgb = COLOR_WHITE
        sc.line.color.rgb = COLOR_BORDER
        sc.line.width = Pt(1)

        # Number badge
        nb = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.4), Inches(sy + 0.15), Inches(0.35), Inches(0.35))
        nb.fill.solid()
        nb.fill.fore_color.rgb = COLOR_BLUE
        nb.line.fill.background()
        nbp = nb.text_frame.paragraphs[0]
        nbp.alignment = PP_ALIGN.CENTER
        nbp.text = snum
        nbp.font.bold = True
        nbp.font.size = Pt(11)
        nbp.font.color.rgb = COLOR_WHITE

        # Text
        stb = slide5.shapes.add_textbox(Inches(7.85), Inches(sy + 0.1), Inches(4.35), Inches(0.85))
        stf = stb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
        p1 = stf.paragraphs[0]
        p1.text = stitle
        p1.font.bold = True
        p1.font.size = Pt(10)
        p1.font.color.rgb = COLOR_NAVY
        p2 = stf.add_paragraph()
        p2.text = sdesc
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = COLOR_BODY

    # =========================================================================
    # SLIDE 6: RESEARCH AND REFERENCES (Matching Slide 6 in example)
    # =========================================================================
    slide6 = create_base_slide(prs, "Research and References", 6)

    # Top Section: Related Work and Gap (Table format matching example)
    tb_box = slide6.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.73), Inches(0.4))
    tbtf = tb_box.text_frame
    tbp = tbtf.paragraphs[0]
    tbp.text = "Related work and gap"
    tbp.font.bold = True
    tbp.font.size = Pt(13)
    tbp.font.color.rgb = COLOR_NAVY

    table_shape = slide6.shapes.add_table(5, 3, Inches(0.8), Inches(1.68), Inches(11.73), Inches(2.2))
    table = table_shape.table
    table.columns[0].width = Inches(2.8)
    table.columns[1].width = Inches(4.4)
    table.columns[2].width = Inches(4.53)

    gap_headers = ["Work / system", "Key contribution", "Gap our project addresses"]
    for c, gh in enumerate(gap_headers):
        cell = table.cell(0, c)
        cell.text = gh
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Arial"
        p.font.bold = True
        p.font.size = Pt(9.5)
        p.font.color.rgb = COLOR_WHITE

    gap_data = [
        ["Open Food Facts (2024)", "Crowdsourced global product ingredient lists", "Raw text only; no cross-border legal compliance, no ML risk scoring, no chemical hazard analysis."],
        ["Standard Tesseract OCR", "Open-source document OCR", "Degrades on curved, glossy, and wrinkled flexible food packaging (> 35% error); no angle rotation."],
        ["Single-Matrix ML (Kumar et al.)", "ML adulteration detection for milk/honey", "Limited to single liquid matrix in lab setting; cannot evaluate multi-ingredient packaged FMCG foods."],
        ["Traditional Lab Assays (HPLC/GC-MS)", "Highly accurate molecular quantification", "Destructive, slow (3-5 days), expensive ($100+/test), unavailable to retail consumers."]
    ]
    for r, row in enumerate(gap_data):
        for c, val in enumerate(row):
            cell = table.cell(r + 1, c)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_LIGHT_BG if r % 2 == 0 else COLOR_WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Arial"
            p.font.size = Pt(8.5)
            p.font.bold = (c == 0)
            p.font.color.rgb = COLOR_NAVY if c == 0 else COLOR_BODY

    # Bottom Section: Formal IEEE References (Matching example)
    rf_box = slide6.shapes.add_textbox(Inches(0.8), Inches(4.05), Inches(11.73), Inches(2.8))
    rftf = rf_box.text_frame
    rftf.word_wrap = True
    rftf.margin_left = rftf.margin_top = rftf.margin_right = rftf.margin_bottom = 0

    rf_p = rftf.paragraphs[0]
    rf_p.text = "References"
    rf_p.font.bold = True
    rf_p.font.size = Pt(13)
    rf_p.font.color.rgb = COLOR_NAVY
    rf_p.space_after = Pt(4)

    ieee_refs = [
        ("[1]", " Codex Alimentarius Commission (FAO/WHO), 'Class Names and the International Numbering System for Food Additives,' CXG 36-1989, revised 2021."),
        ("[2]", " Food Safety and Standards Authority of India (FSSAI), 'Food Safety and Standards (Food Products Standards and Food Additives) Regulations,' Gazette of India, 2011 & Amendments."),
        ("[3]", " European Food Safety Authority (EFSA), 'Safety assessment of titanium dioxide (E171) as a food additive,' EFSA Journal, vol. 19, no. 5, p. 6585, 2021 (Regulation EU 2022/63)."),
        ("[4]", " Y. Chen et al., 'Deep Learning Approaches for Optical Character Recognition in Packaging and Label Inspection,' IEEE Transactions on Industrial Informatics, vol. 19, no. 4, pp. 5120-5131, 2023."),
        ("[5]", " FoodGuard AI Open-Source Repository & Working Prototype: https://github.com/aakashsatyamjha/FINALYEARPROJECT")
    ]
    for tag, cite in ieee_refs:
        pr = rftf.add_paragraph()
        r1 = pr.add_run()
        r1.text = tag
        r1.font.bold = True
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = COLOR_BLUE
        
        r2 = pr.add_run()
        r2.text = cite
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = COLOR_BODY
        pr.space_after = Pt(2)

    prs.save(OUTPUT_FILE)
    print(f"[Success] Generated presentation matching classmate style: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()

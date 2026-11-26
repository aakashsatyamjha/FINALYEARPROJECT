"""
Generate High-Resolution Professional Workflow Diagram for FoodGuard AI
"""

from PIL import Image, ImageDraw, ImageFont
import os

WIDTH = 1800
HEIGHT = 1350
BG_COLOR = (248, 250, 253)

font_path_regular = r"C:\Windows\Fonts\segoeui.ttf"
font_path_bold = r"C:\Windows\Fonts\segoeuib.ttf"

font_title = ImageFont.truetype(font_path_bold, 36)
font_subtitle = ImageFont.truetype(font_path_regular, 22)
font_sec_hdr = ImageFont.truetype(font_path_bold, 24)
font_box_title = ImageFont.truetype(font_path_bold, 20)
font_box_text = ImageFont.truetype(font_path_regular, 16)
font_badge = ImageFont.truetype(font_path_bold, 14)

img = Image.new("RGB", (WIDTH, HEIGHT), color=BG_COLOR)
draw = ImageDraw.Draw(img)

def draw_rounded_rect(d, xy, fill, outline=None, width=1, radius=12):
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def draw_arrow_down(d, start_x, start_y, end_x, end_y, color=(0, 112, 192), width=4):
    d.line([(start_x, start_y), (end_x, end_y)], fill=color, width=width)
    arrow_size = 10
    d.polygon([
        (end_x, end_y),
        (end_x - arrow_size, end_y - arrow_size),
        (end_x + arrow_size, end_y - arrow_size)
    ], fill=color)

# 1. Header Banner
draw_rounded_rect(draw, (40, 25, WIDTH - 40, 105), fill=(16, 44, 87), radius=16)
draw.text((WIDTH // 2, 48), "FOODGUARD AI — MULTI-AGENT ARCHITECTURE & WORKFLOW", fill=(255, 255, 255), font=font_title, anchor="mm")
draw.text((WIDTH // 2, 85), "End-to-End Multimodal Ingestion, Deep Learning OCR, Statutory Reconciler & ML Risk Engine", fill=(176, 212, 255), font=font_subtitle, anchor="mm")

# 2. Layer 1: Modality Intake (Top)
y1_top = 135
y1_bot = 240
box_w = 520
gap = 35

inputs = [
    ("📷 CAMERA SNAPSHOT", "High-Resolution Packaging Photo\nFront/Back Label Capture", (230, 242, 255), (0, 102, 204)),
    ("🏷️ BARCODE SCANNER", "1D/2D Barcode (UPC / EAN)\nHTML5-QRCode Live Video Stream", (230, 250, 240), (16, 149, 93)),
    ("⌨️ TEXT / CATALOG INGESTION", "OpenFoodFacts API / Manual Input\nBatch FMCG Ingredient Ingestion", (254, 243, 235), (217, 83, 30))
]

for idx, (title, desc, bg, border) in enumerate(inputs):
    x_left = 60 + idx * (box_w + gap)
    x_right = x_left + box_w
    draw_rounded_rect(draw, (x_left, y1_top, x_right, y1_bot), fill=bg, outline=border, width=3, radius=14)
    draw.text((x_left + box_w // 2, y1_top + 28), title, fill=border, font=font_box_title, anchor="mm")
    draw.multiline_text((x_left + box_w // 2, y1_top + 52), desc, fill=(50, 50, 50), font=font_box_text, align="center", spacing=4)
    # Down arrow to Orchestrator
    draw_arrow_down(draw, x_left + box_w // 2, y1_bot, x_left + box_w // 2, 280, color=(0, 112, 192), width=3)

# 3. Layer 2: Perception & Master Orchestrator
y2_top = 285
y2_bot = 450
draw_rounded_rect(draw, (60, y2_top, WIDTH - 60, y2_bot), fill=(240, 246, 255), outline=(0, 112, 192), width=3, radius=16)

# Badge
draw_rounded_rect(draw, (90, y2_top + 18, 380, y2_top + 52), fill=(0, 112, 192), radius=8)
draw.text((235, y2_top + 35), "MASTER ORCHESTRATOR & PERCEPTION", fill=(255, 255, 255), font=font_badge, anchor="mm")

draw.text((410, y2_top + 35), "• Task Dispatcher & Computer Vision Subsystem", fill=(16, 44, 87), font=font_sec_hdr, anchor="lm")

# Sub-boxes inside Layer 2
step_boxes = [
    ("1. OpenCV Enhancement", "Grayscale Conversion\nCLAHE Contrast Balancing\nBilateral Noise Filtering"),
    ("2. Deep Learning OCR", "PaddleOCR Detection Model\nText Direction Angle Classifier\nBounding Box Extraction"),
    ("3. Regex Isolator", "INS / E-Number Parser\nAllergen Keyword Matching\nNutritional Factor Parser")
]

sb_w = 480
sb_gap = 40
sb_y_top = y2_top + 65
sb_y_bot = y2_bot - 18

for idx, (stitle, sdesc) in enumerate(step_boxes):
    sx_left = 90 + idx * (sb_w + sb_gap)
    sx_right = sx_left + sb_w
    draw_rounded_rect(draw, (sx_left, sb_y_top, sx_right, sb_y_bot), fill=(255, 255, 255), outline=(180, 210, 245), width=2, radius=10)
    draw.text((sx_left + 20, sb_y_top + 22), stitle, fill=(0, 102, 204), font=font_box_title)
    draw.multiline_text((sx_left + 20, sb_y_top + 45), sdesc, fill=(70, 70, 70), font=font_box_text, spacing=4)

# Arrows from Orchestrator down to 3 Specialist Agents
for cx in [WIDTH // 6, WIDTH // 2, 5 * WIDTH // 6]:
    draw_arrow_down(draw, cx, y2_bot, cx, 500, color=(16, 44, 87), width=3)

# 4. Layer 3: Parallel Multi-Agent Swarm (Middle)
y3_top = 505
y3_bot = 910
agent_w = 520
agent_gap = 35

agents = [
    {
        "badge": "AGENT 1: REGULATORY",
        "title": "Regulatory Compliance Agent",
        "color": (16, 44, 87),
        "bg": (245, 247, 252),
        "border": (54, 98, 173),
        "items": [
            ("Core Engine", "Cross-Matching against 300 Curated Products"),
            ("India (FSSAI)", "Schedule VI Max Permitted Limits Validation"),
            ("USA (US FDA)", "21 CFR Standards & Delaney Clause Phase-Outs"),
            ("European Union", "EFSA EC 1333/2008 & Banned Additive Directives"),
            ("Australia (FSANZ)", "Food Standards Code Schedule 8 Cross-Check"),
            ("Hazard Flags", "Instant Alert on E171 (TiO2), E924a, E927a")
        ]
    },
    {
        "badge": "AGENT 2: MACHINE LEARNING",
        "title": "Adulteration & Risk ML Agent",
        "color": (16, 149, 93),
        "bg": (245, 253, 248),
        "border": (16, 149, 93),
        "items": [
            ("Training Base", "3,500 Formulated Products (2,800 Train / 700 Test)"),
            ("Best Model", "Gradient Boosting Classifier (99.86% Accuracy)"),
            ("Ensemble Benchmark", "Random Forest (99.71%) | Decision Tree (99.43%)"),
            ("Feature Extraction", "Additive Density, Bad Fat Index, Sugar/Fiber"),
            ("Adulterant Scoring", "Sudan Dyes, Metanil Yellow, Non-food Starch"),
            ("Risk Probability", "Low Risk (99.8%) | Moderate (1.0) | High (99.5%)")
        ]
    },
    {
        "badge": "AGENT 3: CONSUMER HEALTH",
        "title": "Consumer Health & Allergen Agent",
        "color": (217, 83, 30),
        "bg": (255, 248, 244),
        "border": (217, 83, 30),
        "items": [
            ("Allergen Detection", "Automated Flagging of 8 Major Global Allergens"),
            ("Clinical Warnings", "Excess Sugar Density Alert for Diabetics"),
            ("Cardiovascular", "High Sodium & Trans-Fat Threshold Screening"),
            ("Pediatric Alerts", "Neurobehavioral Additive Flags (Tartrazine, Red 3)"),
            ("Safer Alternatives", "Automated Non-Toxic Substitute Recommendation"),
            ("Custom Profiles", "Vegan, Halal, Kosher & Low-Sodium Personalization")
        ]
    }
]

for idx, a in enumerate(agents):
    ax_left = 60 + idx * (agent_w + agent_gap)
    ax_right = ax_left + agent_w
    draw_rounded_rect(draw, (ax_left, y3_top, ax_right, y3_bot), fill=a["bg"], outline=a["border"], width=3, radius=16)
    
    # Badge
    draw_rounded_rect(draw, (ax_left + 20, y3_top + 16, ax_left + 240, y3_top + 46), fill=a["color"], radius=8)
    draw.text((ax_left + 130, y3_top + 31), a["badge"], fill=(255, 255, 255), font=font_badge, anchor="mm")
    
    draw.text((ax_left + 20, y3_top + 70), a["title"], fill=a["color"], font=font_box_title, anchor="lm")
    
    # Divider
    draw.line([(ax_left + 20, y3_top + 92), (ax_right - 20, y3_top + 92)], fill=a["border"], width=1)
    
    # Items
    it_y = y3_top + 115
    for tag, desc in a["items"]:
        draw.text((ax_left + 20, it_y), f"• {tag}:", fill=a["color"], font=ImageFont.truetype(font_path_bold, 15), anchor="lm")
        draw.text((ax_left + 35, it_y + 24), desc, fill=(50, 50, 50), font=ImageFont.truetype(font_path_regular, 14), anchor="lm")
        it_y += 48
        
    # Down arrow to Synthesis
    draw_arrow_down(draw, ax_left + agent_w // 2, y3_bot, ax_left + agent_w // 2, 960, color=(16, 44, 87), width=3)

# 5. Layer 4: Synthesis & Output (Bottom)
y4_top = 965
y4_bot = 1300
draw_rounded_rect(draw, (60, y4_top, WIDTH - 60, y4_bot), fill=(16, 44, 87), radius=16)

draw.text((WIDTH // 2, y4_top + 35), "SYNTHESIS AGENT & EXPLAINABLE DECISION INTERFACE", fill=(255, 255, 255), font=font_sec_hdr, anchor="mm")
draw.text((WIDTH // 2, y4_top + 65), "Consolidates findings from all agents into a unified, transparent safety verdict with legal evidence", fill=(176, 212, 255), font=font_box_text, anchor="mm")

out_boxes = [
    ("🛡️ RISK TIER CLASSIFICATION", "• Low Risk (Clean Formulation)\n• Moderate Risk (Caution / Advisory)\n• High Risk (Banned Adulterant Flag)", (255, 255, 255)),
    ("📊 MULTI-PILLAR TRUST SCORE", "• Adulteration Confidence (%)\n• Regulatory Compliance Score\n• Nutritional Safety Grade (0-100)", (255, 255, 255)),
    ("📑 STATUTORY PDF AUDIT REPORT", "• Official Statutory Citations\n• Non-Toxic Permitted Alternatives\n• Real-Time Interactive Web Dashboard", (255, 255, 255))
]

ob_w = 520
ob_gap = 35
ob_top = y4_top + 95
ob_bot = y4_bot - 25

for idx, (otitle, odesc, otcolor) in enumerate(out_boxes):
    ox_left = 90 + idx * (ob_w + ob_gap)
    ox_right = ox_left + ob_w
    draw_rounded_rect(draw, (ox_left, ob_top, ox_right, ob_bot), fill=(25, 58, 110), outline=(54, 98, 173), width=2, radius=12)
    draw.text((ox_left + ob_w // 2, ob_top + 32), otitle, fill=(255, 215, 0), font=font_box_title, anchor="mm")
    draw.multiline_text((ox_left + 25, ob_top + 55), odesc, fill=(230, 240, 255), font=font_box_text, spacing=4)

# Save diagram
DIAGRAM_PATH = "foodguard_workflow_diagram.png"
img.save(DIAGRAM_PATH, quality=95)
print(f"[Success] Generated high-res workflow diagram: {DIAGRAM_PATH}")

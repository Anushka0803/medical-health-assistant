import os
import re
import time
from io import BytesIO
from datetime import datetime

import pymupdf
import pytesseract
from PIL import Image, UnidentifiedImageError
from dotenv import load_dotenv
from google import genai

from flask import Blueprint, render_template_string, request, send_file, session, redirect, url_for
from werkzeug.utils import secure_filename

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from xml.sax.saxutils import escape



# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

load_dotenv()

# Blueprint for the main Flask application
report_bp = Blueprint("report", __name__)

# Upload folder inside the main project directory
UPLOAD_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
)

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Tesseract OCR configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"D:\Tesseract-OCR\tesseract.exe"
)

# Gemini AI configuration
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

MODEL_NAME = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. FILE VALIDATION
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# 3. TEXT EXTRACTION
# --------------------------------------------------

def extract_text(file_path, extension):

    extracted_text = ""

    if extension == "pdf":

        with pymupdf.open(file_path) as document:

            if len(document) == 0:
                raise ValueError("The uploaded PDF contains no pages.")

            for page in document:

                page_text = page.get_text().strip()

                if not page_text:
                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2)
                    )

                    image = Image.open(
                        BytesIO(pix.tobytes("png"))
                    )

                    page_text = pytesseract.image_to_string(image)

                extracted_text += page_text + "\n"

    else:

        with Image.open(file_path) as image:
            image.verify()

        with Image.open(file_path) as image:
            extracted_text = pytesseract.image_to_string(image)

    if not extracted_text.strip():
        raise ValueError(
            "No readable text was found. Please upload a clearer report."
        )

    return extracted_text


# --------------------------------------------------
# 4. PARAMETER AND REFERENCE RANGE EXTRACTION
# --------------------------------------------------


def extract_parameters(text):

    medical_data = {}
    reference_ranges = {}

    parameters = ["Hemoglobin", "WBC", "Platelets"]

    number_pattern = r"[\d,]+(?:\.\d+)?"

    # Find all supported parameter names
    matches = list(re.finditer(
        r"\b(Hemoglobin|WBC|Platelets)\b",
        text,
        re.IGNORECASE
    ))

    for i, match in enumerate(matches):

        parameter = match.group(1).capitalize()

        # Keep the text belonging to this parameter
        start = match.end()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        section = text[start:end]

        # Extract the first numeric value
        value_match = re.search(number_pattern, section)

        if value_match:
            medical_data[parameter] = float(
                value_match.group().replace(",", "")
            )
        else:
            medical_data[parameter] = None

        # Extract reference range
        range_match = re.search(
            r"(?:Reference\s*Range\s*[:\-]?\s*)?"
            + rf"({number_pattern})\s*[-–]\s*({number_pattern})",
            section,
            re.IGNORECASE
        )

        if range_match:

            lower = float(
                range_match.group(1).replace(",", "")
            )

            upper = float(
                range_match.group(2).replace(",", "")
            )

            if lower <= upper:
                reference_ranges[parameter] = (lower, upper)
            else:
                reference_ranges[parameter] = None

        else:
            reference_ranges[parameter] = None

    # Ensure all parameters are present
    for parameter in parameters:
        medical_data.setdefault(parameter, None)
        reference_ranges.setdefault(parameter, None)

    return medical_data, reference_ranges


# --------------------------------------------------
# 5. VALUE COMPARISON
# --------------------------------------------------

def analyze_value(parameter, value, reference_ranges):

    if value is None:
        return "Not Available"

    reference = reference_ranges.get(parameter)

    if reference is None:
        return "Reference Range Not Available"

    lower, upper = reference

    if value < lower:
        return "Below Reference Range"

    elif value > upper:
        return "Above Reference Range"

    return "Within Reference Range"


# --------------------------------------------------
# 6. GEMINI EXPLANATIONS
# --------------------------------------------------

def explain_medical_parameter(
    parameter, value, reference, status
):

    if value is None:
        return "The parameter could not be extracted from the report."

    if reference is None:
        return (
            "The reference range was not found in the uploaded report. "
            "Please check the original report."
        )

    if client is None:
        return (
            "AI explanation is unavailable because the Gemini API key "
            "is not configured."
        )

    prompt = f"""
    You are explaining a medical laboratory report for an educational
    Medical Report Analyzer project.

    Parameter: {parameter}
    Extracted value: {value}
    Reference range printed on the report: {reference}
    Comparison status: {status}

    Explain in simple language:
    1. What this parameter generally measures.
    2. What the comparison status means.

    Important instructions:
    - Do not diagnose any disease.
    - Do not recommend medicines or treatment.
    - Do not claim that this result confirms a health condition.
    - Do not use the words "normal", "healthy" or "unhealthy"
      to describe the person's overall health.
    - Use the exact status wording: "{status}".
    - If within range, say "Within Reference Range".
    - Mention that results need interpretation by a qualified
      healthcare professional in the person's clinical context.
    - Keep the explanation short and easy to understand.
    """

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if response.text:
                return response.text.strip()

            return "No explanation was generated."

        except Exception as error:

            print("Gemini error:", error)

            if attempt < 2:
                time.sleep(3)
            else:
                return (
                    "AI explanation is temporarily unavailable. "
                    "Please try again later."
                )


# --------------------------------------------------
# 7. PDF TEXT FORMATTING
# --------------------------------------------------

def format_explanation(text):

    safe_text = escape(text)

    # Convert basic Markdown bold markers to PDF bold formatting.
    safe_text = re.sub(
        r"\*\*(.*?)\*\*",
        r"<b>\1</b>",
        safe_text
    )

    safe_text = safe_text.replace("\n", "<br/>")

    return safe_text


# --------------------------------------------------
# 8. GENERATE PDF REPORT
# --------------------------------------------------

def generate_pdf_report(
    table_data,
    filename,
    generated_at
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#243b64"),
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#243b64"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        leading=15,
        spaceAfter=8
    )

    elements = []

    # Report title
    elements.append(
        Paragraph("Medical Report Analysis", title_style)
    )

    elements.append(
        Paragraph(
            "Extracted Medical Parameters and Reference Range Comparison",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 15))

    # Report information
    elements.append(
        Paragraph(
            f"<b>Uploaded File:</b> {escape(filename)}",
            body_style
        )
    )

    elements.append(
        Paragraph(
            f"<b>Report Generated:</b> {escape(generated_at)}",
            body_style
        )
    )

    elements.append(Spacer(1, 15))

    # Results table
    table_rows = [
        [
            "Parameter",
            "Value",
            "Reference Range",
            "Status"
        ]
    ]

    for item in table_data:

        table_rows.append([
            Paragraph(escape(str(item["Parameter"])), body_style),
            Paragraph(escape(str(item["Value"])), body_style),
            Paragraph(
                escape(str(item["Reference Range"])),
                body_style
            ),
            Paragraph(escape(str(item["Status"])), body_style)
        ])

    table = Table(
        table_rows,
        colWidths=[35 * mm, 25 * mm, 40 * mm, 65 * mm],
        repeatRows=1
    )

    table_style = [
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#243b64")),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

        ("PADDING", (0, 0), (-1, -1), 7),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("FONTSIZE", (0, 0), (-1, -1), 8)
    ]

    for row_index, item in enumerate(table_data, start=1):

        if item["Status"] == "Below Reference Range":

            table_style.append((
                "BACKGROUND",
                (3, row_index),
                (3, row_index),
                colors.HexColor("#ffe0e0")
            ))

        elif item["Status"] == "Above Reference Range":

            table_style.append((
                "BACKGROUND",
                (3, row_index),
                (3, row_index),
                colors.HexColor("#fff0d0")
            ))

        elif item["Status"] == "Within Reference Range":

            table_style.append((
                "BACKGROUND",
                (3, row_index),
                (3, row_index),
                colors.HexColor("#ddf5df")
            ))

    table.setStyle(TableStyle(table_style))

    elements.append(table)

    # AI explanations
    elements.append(
        Paragraph("AI Explanations", heading_style)
    )

    for item in table_data:

        elements.append(
            Paragraph(
                escape(item["Parameter"]),
                styles["Heading3"]
            )
        )

        elements.append(
            Paragraph(
                format_explanation(item["Explanation"]),
                body_style
            )
        )

    # Disclaimer
    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Disclaimer", heading_style)
    )

    elements.append(
        Paragraph(
            "This application is an educational prototype. It extracts "
            "and compares values with reference ranges printed on the "
            "uploaded report. It does not provide medical diagnoses or "
            "treatment recommendations. Please consult a qualified "
            "healthcare professional for interpretation.",
            body_style
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer
    # --------------------------------------------------
# 9. HTML PAGE
# --------------------------------------------------

HTML_PAGE = """
<!DOCTYPE html>
<html>

<head>

    <title>Medical Report Analyzer</title>

<style>
    * {
        box-sizing: border-box;
    }

    body {
        font-family: "Segoe UI", Arial, sans-serif;
        background: #f3f7fb;
        padding: 30px;
        color: #263445;
        margin: 0;
    }

    .container {
        max-width: 1100px;
        margin: 25px auto;
        background: #ffffff;
        padding: 35px;
        border-radius: 16px;
        box-shadow: 0 5px 25px rgba(31, 65, 100, 0.08);
    }

    h1 {
        color: #173b63;
        font-size: 30px;
        margin-bottom: 10px;
    }

    h2 {
        color: #173b63;
        font-size: 22px;
        margin-top: 30px;
        padding-bottom: 10px;
        border-bottom: 1px solid #e7edf3;
    }

    h3 {
        color: #245879;
    }

    p {
        line-height: 1.6;
    }

    input[type=file] {
        display: block;
        width: 100%;
        padding: 13px;
        margin: 18px 0;
        border: 1px dashed #9bb6ca;
        border-radius: 8px;
        background: #f7fafc;
    }

    button, .download {
        background: #176b87;
        color: white;
        padding: 12px 22px;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        text-decoration: none;
        display: inline-block;
        margin-top: 10px;
        font-size: 14px;
        font-weight: 600;
        transition: background 0.2s ease;
    }

    button:hover, .download:hover {
        background: #10536b;
    }

    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 20px;
        overflow: hidden;
        border-radius: 8px;
    }

    th, td {
        border: 1px solid #e1e8ef;
        padding: 14px;
        text-align: left;
    }

    th {
        background: #173b63;
        color: white;
        font-weight: 600;
    }

    tr:nth-child(even) {
        background: #f7fafc;
    }

    tr:hover {
        background: #edf5f8;
    }

    .below {
        background-color: #fff0f0;
        color: #a52a2a;
        font-weight: bold;
    }

    .above {
        background-color: #fff5e5;
        color: #925400;
        font-weight: bold;
    }

    .within {
        background-color: #eaf7ef;
        color: #206b3a;
        font-weight: bold;
    }

    .unavailable {
        background-color: #eef1f5;
        color: #526174;
        font-weight: bold;
    }

    .error {
        background: #fff0f0;
        color: #a52a2a;
        padding: 14px;
        border-left: 4px solid #d9534f;
        border-radius: 7px;
        margin: 18px 0;
    }

    .success {
        background: #eaf7ef;
        color: #206b3a;
        padding: 14px;
        border-left: 4px solid #36a269;
        border-radius: 7px;
        margin: 18px 0;
    }

    .explanation {
        background: #f5f9fc;
        padding: 18px;
        border: 1px solid #e1ebf2;
        border-radius: 9px;
        margin: 14px 0;
        line-height: 1.7;
    }

    .disclaimer {
        margin-top: 28px;
        padding: 16px;
        background: #fff8e8;
        border: 1px solid #f2e3bd;
        border-radius: 8px;
        font-size: 13px;
        line-height: 1.6;
        color: #715b2e;
    }

    /* Dashboard cards */

    .dashboard {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
        gap: 16px;
        margin: 22px 0 28px;
    }

    .stat-card {
        padding: 22px;
        border-radius: 12px;
        background: #ffffff;
        border: 1px solid #e3ebf1;
        box-shadow: 0 3px 12px rgba(31, 65, 100, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 18px rgba(31, 65, 100, 0.10);
    }

    .stat-card h3 {
        margin: 0 0 12px;
        color: #63758a;
        font-size: 13px;
        font-weight: 600;
        line-height: 1.4;
    }

    .stat-number {
        font-size: 32px;
        font-weight: 700;
        color: #176b87;
    }

    .dashboard-summary {
        background: #edf6fa;
        border-left: 4px solid #176b87;
        padding: 16px 18px;
        border-radius: 7px;
        line-height: 1.7;
        margin-bottom: 25px;
    }

    /* Responsive layout */

    @media (max-width: 650px) {
        body {
            padding: 12px;
        }

        .container {
            padding: 20px;
            margin: 10px auto;
        }

        h1 {
            font-size: 24px;
        }

        h2 {
            font-size: 19px;
        }

        table {
            display: block;
            overflow-x: auto;
            white-space: nowrap;
        }

        .dashboard {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .stat-card {
            padding: 15px;
        }

        .stat-number {
            font-size: 26px;
        }
    }

/* Medical project header */

.project-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
    margin-bottom: 25px;
    background: linear-gradient(120deg, #173b63, #176b87);
    border-radius: 12px;
    color: white;
}

.project-icon {
    font-size: 38px;
    background: rgba(255, 255, 255, 0.15);
    padding: 12px;
    border-radius: 10px;
}

.project-header h1 {
    color: white;
    margin: 0 0 7px;
    font-size: 25px;
}

.project-header p {
    color: #e1f3f8;
    margin: 0;
    font-size: 14px;
}

.project-tag {
    display: inline-block;
    margin-top: 8px;
    padding: 5px 10px;
    background: rgba(255, 255, 255, 0.15);
    border-radius: 20px;
    font-size: 11px;
}

.upload-section {
    background: #f7fafc;
    border: 1px solid #e1ebf2;
    border-radius: 12px;
    padding: 22px;
    margin: 20px 0;
}

.upload-section h2 {
    margin-top: 0;
    border-bottom: none;
}

.upload-info {
    background: #edf6fa;
    padding: 12px;
    border-radius: 7px;
    color: #315b70;
    font-size: 13px;
    margin: 12px 0;
}

/* Medical parameter status labels */

.status-label {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
}

.status-label.below {
    background: #fff0f0;
    color: #a52a2a;
}

.status-label.above {
    background: #fff5e5;
    color: #925400;
}

.status-label.within {
    background: #eaf7ef;
    color: #206b3a;
}

.status-label.unavailable {
    background: #eef1f5;
    color: #526174;
}


/* AI explanation cards */

.explanation {
    background: #ffffff;
    border: 1px solid #e1ebf2;
    border-left: 4px solid #176b87;
    padding: 20px;
    border-radius: 10px;
    margin: 16px 0;
    box-shadow: 0 3px 12px rgba(31, 65, 100, 0.05);
    line-height: 1.7;
}

.explanation h3 {
    color: #176b87;
    margin-top: 0;
    margin-bottom: 10px;
    font-size: 17px;
}

.explanation p {
    color: #46576a;
    margin-bottom: 0;
    line-height: 1.8;
}

.download {
    margin-top: 20px;
    padding: 13px 22px;
    font-size: 14px;
}

/* Project footer */

.project-footer {
    text-align: center;
    margin-top: 30px;
    padding: 22px 15px;
    border-top: 1px solid #e1ebf2;
    color: #63758a;
}

.project-footer h3 {
    color: #173b63;
    margin-bottom: 8px;
}

.project-footer p {
    font-size: 13px;
    margin: 6px 0;
}

.project-footer .copyright {
    color: #8997a5;
    font-size: 12px;
    margin-top: 15px;
}

</style>

</head>

<body>

<div class="container">

  
<div class="project-header">

    <div class="project-icon">🩺</div>

    <div>
        <h1>Medical Health Assistant</h1>

        <p>AI-Powered Medical Report Analysis</p>

        <span class="project-tag">
            Medical Report Analyzer
        </span>
    </div>

</div>

<p>Upload a medical report in PDF or image format.</p>

    {% if error %}
        <div class="error">{{ error }}</div>
    {% endif %}

   
<div class="upload-section">

    <h2>Upload Your Medical Report</h2>

    <p>Select your laboratory report to extract and analyze medical parameters.</p>

    <div class="upload-info">
        <strong>Supported formats:</strong> PDF, PNG, JPG and JPEG
    </div>

    <form method="POST" enctype="multipart/form-data">

        <input
            type="file"
            name="report"
            accept=".pdf,.png,.jpg,.jpeg"
            required
        >

        <button type="submit">Upload and Analyze</button>

    </form>

</div>

    {% if success %}
        <div class="success">{{ success }}</div>
    {% endif %}

    {% if extracted_text %}

        <h2>Extracted Report Text</h2>

        <pre style="white-space: pre-wrap;">{{ extracted_text }}</pre>

    {% endif %}

    {% if table_data %}

        <h2>Report Dashboard</h2>

        <div class="dashboard">

            <div class="stat-card">
                <h3>Total Parameters Extracted</h3>
                <div class="stat-number">{{ dashboard_stats.total }}</div>
            </div>

            <div class="stat-card">
                <h3>Below Reference Range</h3>
                <div class="stat-number">{{ dashboard_stats.below }}</div>
            </div>

            <div class="stat-card">
                <h3>Above Reference Range</h3>
                <div class="stat-number">{{ dashboard_stats.above }}</div>
            </div>

            <div class="stat-card">
                <h3>Within Reference Range</h3>
                <div class="stat-number">{{ dashboard_stats.within }}</div>
            </div>

            <div class="stat-card">
                <h3>Reference Range Unavailable</h3>
                <div class="stat-number">{{ dashboard_stats.range_unavailable }}</div>
            </div>

        </div>

        <div class="dashboard-summary">
            <b>Comparison summary:</b>
            {{ dashboard_stats.outside }} parameter(s) are outside the
            reference ranges printed on this report,
            {{ dashboard_stats.within }} are within those ranges, and
            {{ dashboard_stats.range_unavailable }} do not have an available
            reference range for comparison.
            This is a report comparison summary, not a medical diagnosis.
        </div>

      
<h2>Medical Parameter Analysis</h2>

<table>

    <tr>
        <th>Parameter</th>
        <th>Value</th>
        <th>Reference Range</th>
        <th>Status</th>
    </tr>

    {% for item in table_data %}

    <tr>

        <td>{{ item["Parameter"] }}</td>

        <td>{{ item["Value"] }}</td>

        <td>{{ item["Reference Range"] }}</td>

        <td>
            {% if item['Status'] == 'Below Reference Range' %}
                <span class="status-label below">
                    {{ item["Status"] }}
                </span>
            {% elif item['Status'] == 'Above Reference Range' %}
                <span class="status-label above">
                    {{ item["Status"] }}
                </span>
            {% elif item['Status'] == 'Within Reference Range' %}
                <span class="status-label within">
                    {{ item["Status"] }}
                </span>
            {% else %}
                <span class="status-label unavailable">
                    {{ item["Status"] }}
                </span>
            {% endif %}
        </td>

    </tr>

    {% endfor %}

</table>

        <h2>AI Explanations</h2>

        {% for item in table_data %}

            <div class="explanation">

                <h3>{{ item["Parameter"] }}</h3>

                <p>{{ item["Explanation"] }}</p>

            </div>

        {% endfor %}

        <a href="{{ url_for('report.download_report') }}" class="download">
            Download PDF Report
        </a>

    {% endif %}

   
<div class="disclaimer">

    <b>Medical Disclaimer:</b>
    This is an educational prototype, not a medical diagnostic tool.
    Results should be reviewed by a qualified healthcare professional.

</div>

<footer class="project-footer">

    <h3>Medical Health Assistant</h3>

    <p>AI-Powered Medical Report Analysis</p>

    <p>
        Developed using Python, Flask, HTML, CSS and Gemini AI.
    </p>

    <p class="copyright">
        © 2026 Medical Health Assistant | Academic Project
    </p>

</footer>

</div>

</body>
</html>
"""
# --------------------------------------------------
# 10. HOME PAGE AND UPLOAD VALIDATION
# --------------------------------------------------

@report_bp.route("/", methods=["GET", "POST"])
def home():

    error = None
    success = None
    extracted_text = None
    table_data = None
    dashboard_stats = None

    if request.method == "POST":

        uploaded_file = request.files.get("report")

        if uploaded_file is None or uploaded_file.filename == "":

            error = "Please select a file before uploading."

        elif not allowed_file(uploaded_file.filename):

            error = (
                "Unsupported file format. Please upload PDF, PNG, "
                "JPG or JPEG files only."
            )

        else:

            filename = secure_filename(uploaded_file.filename)

            if not filename:

                error = "Invalid filename. Please choose another file."

            else:

                extension = filename.rsplit(".", 1)[1].lower()
                file_bytes = uploaded_file.read()

                if not file_bytes:

                    error = "The uploaded file is empty."

                elif len(file_bytes) > MAX_FILE_SIZE:

                    error = "File is too large. Maximum size is 10 MB."

                else:

                    file_path = os.path.join(
                        UPLOAD_FOLDER,
                        filename
                    )

                    try:

                        with open(file_path, "wb") as file:
                            file.write(file_bytes)

                        extracted_text = extract_text(
                            file_path,
                            extension
                        )

                        medical_data, reference_ranges = (
                            extract_parameters(extracted_text)
                        )

                        found_parameters = [
                            parameter
                            for parameter, value in medical_data.items()
                            if value is not None
                        ]

                        if not found_parameters:

                            error = (
                                "No supported medical parameters were "
                                "identified. Please check the report "
                                "or upload a clearer file."
                            )

                            extracted_text = None

                        else:

                            table_data = []

                            for parameter in found_parameters:

                                value = medical_data[parameter]

                                reference = reference_ranges.get(
                                    parameter
                                )

                                status = analyze_value(
                                    parameter,
                                    value,
                                    reference_ranges
                                )

                                explanation = explain_medical_parameter(
                                    parameter,
                                    value,
                                    reference,
                                    status
                                )

                                table_data.append({
                                    "Parameter": parameter,
                                    "Value": value,
                                    "Reference Range": (
                                        f"{reference[0]} - {reference[1]}"
                                        if reference is not None
                                        else "Not Available"
                                    ),
                                    "Status": status,
                                    "Explanation": explanation
                                })

                            # Calculate dashboard counts from extracted statuses.
                            statuses = [item["Status"] for item in table_data]

                            below_count = statuses.count("Below Reference Range")
                            above_count = statuses.count("Above Reference Range")
                            within_count = statuses.count("Within Reference Range")

                            range_unavailable_count = statuses.count(
                                "Reference Range Not Available"
                            )

                            value_unavailable_count = statuses.count(
                                "Not Available"
                            )

                            dashboard_stats = {
                                "total": len(table_data),
                                "below": below_count,
                                "above": above_count,
                                "within": within_count,
                                "range_unavailable": range_unavailable_count,
                                "value_unavailable": value_unavailable_count,
                                "outside": below_count + above_count
                            }

                            # Store report information for PDF download.
                            session["table_data"] = table_data
                            session["report_filename"] = filename

                            session["generated_at"] = (
                                datetime.now().strftime(
                                    "%d-%m-%Y %I:%M:%S %p"
                                )
                            )

                            success = (
                                "Report uploaded and analysis completed!"
                            )

                    except (
                        pymupdf.FileDataError,
                        UnidentifiedImageError
                    ):

                        error = (
                            "The uploaded file is corrupted or invalid. "
                            "Please upload a valid report."
                        )

                    except ValueError as validation_error:

                        error = str(validation_error)

                    except Exception as exception:

                        error = (
                            "An error occurred while processing the "
                            "report. Please check the file and try again."
                        )

                        print("Processing error:", exception)

                    finally:

                        if os.path.exists(file_path):
                            os.remove(file_path)

    return render_template_string(
        HTML_PAGE,
        error=error,
        success=success,
        extracted_text=extracted_text,
        table_data=table_data,
        dashboard_stats=dashboard_stats
    )


# --------------------------------------------------
# 11. DOWNLOAD PDF
# --------------------------------------------------

@report_bp.route("/download-report")
def download_report():

    table_data = session.get("table_data")

    if not table_data:
        return redirect(url_for("report.home"))

    filename = session.get(
        "report_filename",
        "Uploaded Report"
    )

    generated_at = session.get(
        "generated_at",
        "Not Available"
    )

    pdf_buffer = generate_pdf_report(
        table_data,
        filename,
        generated_at
    )

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Medical_Report_Analysis.pdf",
        mimetype="application/pdf"
    )


# --------------------------------------------------
# 12. FILE SIZE ERROR HANDLER
# --------------------------------------------------

@report_bp.app_errorhandler(413)
def file_too_large(error):

    return render_template_string(
        HTML_PAGE,
        error="File is too large. Maximum allowed size is 10 MB.",
        success=None,
        extracted_text=None,
        table_data=None,
        dashboard_stats=None
    ), 413


# --------------------------------------------------
# 13. RUN APPLICATION
# --------------------------------------------------

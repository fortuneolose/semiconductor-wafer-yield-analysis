"""Create a polished Word report from the simulated wafer-yield project."""

from datetime import date
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Simulated_Wafer_Yield_Analysis_Intel_PIE.docx"
DATA = ROOT / "outputs" / "data"
FIGURES = ROOT / "outputs" / "figures"

INTEL_BLUE = "0068B5"
DARK_BLUE = "183B56"
LIGHT_BLUE = "EAF4FB"
LIGHT_GREY = "F2F4F6"
DARK_GREY = "404040"
WHITE = "FFFFFF"

SOURCE_INTEL_YIELD = (
    "https://www.intel.com/content/www/us/en/it-management/"
    "intel-it-best-practices/transforming-manufacturing-yield-analysis.html"
)
SOURCE_INTEL_BE_ROLE = (
    "https://intel.wd1.myworkdayjobs.com/en-US/External/job/"
    "US-Oregon-Hillsboro/Intel-Process-Integration-Engineer----BE-_JR0282071"
)
SOURCE_INTEL_SIP_ROLE = (
    "https://intel.wd1.myworkdayjobs.com/External/job/"
    "Silicon-Photonics-TD-Process-Product-Integration-Engineer_JR0285227"
)
SOURCE_IRELAND_ROLE = "https://builtin.com/job/process-integration-engineer/9844051"


def set_cell_shading(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), color)


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def add_hyperlink(paragraph, text: str, url: str) -> None:
    part = paragraph.part
    relation_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relation_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), INTEL_BLUE)
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_field(paragraph, instruction: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, end])


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.68)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.72)
    section.right_margin = Inches(0.72)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor.from_string(DARK_GREY)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.08

    for name, size, color in [
        ("Title", 27, DARK_BLUE),
        ("Subtitle", 13, DARK_GREY),
        ("Heading 1", 18, INTEL_BLUE),
        ("Heading 2", 13, DARK_BLUE),
        ("Heading 3", 10.5, INTEL_BLUE),
    ]:
        style = styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.bold = name != "Subtitle"
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True

    for style_name in ["List Bullet", "List Number"]:
        styles[style_name].font.name = "Aptos"
        styles[style_name].font.size = Pt(9.5)
        styles[style_name].paragraph_format.space_after = Pt(2.5)

    header = section.header.paragraphs[0]
    header.text = "SIMULATED WAFER YIELD ANALYSIS  |  PROCESS INTEGRATION"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.name = "Aptos"
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.bold = True
    header.runs[0].font.color.rgb = RGBColor.from_string(INTEL_BLUE)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Portfolio case study  •  Synthetic data  •  ")
    add_field(footer, "PAGE")
    for run in footer.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor.from_string("666666")


def add_title_page(doc: Document) -> None:
    doc.add_paragraph("")
    doc.add_paragraph("")
    line = doc.add_table(rows=1, cols=1)
    line.autofit = False
    line.columns[0].width = Inches(6.7)
    set_cell_shading(line.cell(0, 0), INTEL_BLUE)
    line.cell(0, 0).height = Inches(0.08)

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.add_run("Simulated Wafer\nYield Analysis")
    subtitle = doc.add_paragraph(style="Subtitle")
    subtitle.add_run("Findings and relevance to Intel’s Process Integration Engineer role")

    doc.add_paragraph("")
    callout = doc.add_table(rows=1, cols=1)
    callout.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = callout.cell(0, 0)
    set_cell_shading(cell, LIGHT_BLUE)
    set_cell_margins(cell, 180, 180, 180, 180)
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(
        "A reproducible Python case study covering wafer-level yield analysis, "
        "defect Pareto prioritization, process variation, statistical screening, "
        "root-cause hypotheses, corrective actions, and a randomized 2×2 DOE."
    )
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string(DARK_BLUE)

    doc.add_paragraph("")
    metadata = doc.add_table(rows=4, cols=2)
    metadata.alignment = WD_TABLE_ALIGNMENT.LEFT
    metadata.autofit = False
    labels = ["Prepared", "Study type", "Analysis stack", "Important caveat"]
    values = [
        date(2026, 7, 3).strftime("%d %B %Y"),
        "Portfolio demonstration using generated manufacturing data",
        "Python, pandas, NumPy, matplotlib",
        "The project demonstrates analytical method, not Intel fab experience",
    ]
    for index, (label, value) in enumerate(zip(labels, values)):
        metadata.cell(index, 0).width = Inches(1.35)
        metadata.cell(index, 1).width = Inches(5.15)
        set_cell_shading(metadata.cell(index, 0), LIGHT_GREY)
        metadata.cell(index, 0).text = label
        metadata.cell(index, 1).text = value
        metadata.cell(index, 0).paragraphs[0].runs[0].bold = True
        for cell in metadata.rows[index].cells:
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    doc.add_paragraph("")
    note = doc.add_paragraph()
    note.add_run("Purpose. ").bold = True
    note.add_run(
        "Show how a Process Integration Engineer can move from manufacturing data "
        "to prioritized investigations, a controlled experiment, and measurable "
        "corrective-action proposals."
    )
    doc.add_page_break()


def add_executive_summary(doc: Document, production, pareto, effects) -> None:
    doc.add_heading("Executive summary", level=1)
    mean_yield = production["yield_pct"].mean()
    top_two = pareto.head(2)["percentage"].sum()
    interaction = effects.loc[
        effects["term"] == "Temperature x Pressure", "effect"
    ].iat[0]
    worst = production.groupby("chamber")["yield_pct"].mean().idxmin()

    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    metrics = [
        ("360", "production wafers"),
        (f"{mean_yield:.2f}%", "mean yield"),
        (f"{top_two:.1f}%", "top-two defect share"),
        (f"{interaction:.2f} pp", "DOE interaction"),
    ]
    for cell, (value, label) in zip(table.rows[0].cells, metrics):
        set_cell_shading(cell, LIGHT_BLUE)
        set_cell_margins(cell, 130, 80, 130, 80)
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        value_run = paragraph.add_run(value + "\n")
        value_run.bold = True
        value_run.font.size = Pt(16)
        value_run.font.color.rgb = RGBColor.from_string(INTEL_BLUE)
        label_run = paragraph.add_run(label)
        label_run.font.size = Pt(8)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    doc.add_paragraph(
        f"The simulated production dataset averaged {mean_yield:.2f}% yield. "
        f"Particle and electrical failures accounted for {top_two:.1f}% of all "
        f"recorded defects, while chamber {worst} showed the lowest chamber-level "
        "mean. Statistical screening highlighted alignment deviation, particle "
        "count, pressure deviation, and etch-time deviation as investigation "
        "priorities."
    )
    doc.add_paragraph(
        "A balanced 2×2 experiment separated observational correlation from a "
        "controlled comparison. It identified a material temperature–pressure "
        f"interaction ({interaction:.2f} percentage points, low-to-high coded "
        "effect), making the 405 °C / 52 mTorr combination the principal condition "
        "to contain and verify."
    )

    doc.add_heading("Recommended disposition", level=2)
    actions = [
        "Temporarily avoid the 405 °C / 52 mTorr combination pending confirmation.",
        "Prioritize chamber C particle inspection and post-clean monitor wafers.",
        "Verify alignment calibration and establish an absolute-offset reaction limit.",
        "Check etch endpoint and pressure-control stability.",
        "Repeat the DOE across chambers and lots, with blocking and center points.",
    ]
    for action in actions:
        doc.add_paragraph(action, style="List Bullet")

    warning = doc.add_table(rows=1, cols=1)
    cell = warning.cell(0, 0)
    set_cell_shading(cell, "FFF4CE")
    set_cell_margins(cell, 120, 130, 120, 130)
    paragraph = cell.paragraphs[0]
    paragraph.add_run("Interpretation boundary: ").bold = True
    paragraph.add_run(
        "production correlations prioritize hypotheses; they do not establish "
        "causality. Confirmation requires controlled experimentation and physical "
        "failure analysis."
    )


def add_findings(doc: Document, production, pareto, correlations, effects) -> None:
    doc.add_heading("1. Analytical findings", level=1)

    doc.add_heading("1.1 Yield and defect concentration", level=2)
    doc.add_paragraph(
        "The defect Pareto translates a broad failure population into an ordered "
        "improvement queue. Particle defects were the largest category (34.9%), "
        "followed by electrical (21.0%), overlay (20.9%), etch (17.5%), and cracks "
        "(5.6%). Particle plus electrical defects represented 55.9% of the total."
    )
    doc.add_picture(str(FIGURES / "01_defect_pareto.png"), width=Inches(6.55))
    caption = doc.add_paragraph("Figure 1. Defect Pareto and cumulative contribution.")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True
    caption.runs[0].font.size = Pt(8)

    doc.add_heading("Engineering interpretation", level=3)
    doc.add_paragraph(
        "The Pareto supports resource prioritization: particle-source isolation "
        "should precede lower-frequency crack investigations unless severity or "
        "reliability risk changes that order. The analysis retains all defect "
        "counts even though each wafer also receives a dominant-failure label."
    )

    doc.add_heading("1.2 Variation by run order and chamber", level=2)
    doc.add_paragraph(
        "The individual-wafer 3-sigma chart flagged two extreme wafers. It is used "
        "as a screening chart—not a formal control chart—because rational subgroups "
        "were not defined. Chamber C averaged 96.40%, compared with 96.84% for A "
        "and 96.99% for B."
    )
    doc.add_picture(str(FIGURES / "02_yield_control_chart.png"), width=Inches(6.55))
    caption = doc.add_paragraph("Figure 2. Wafer yield by production run order.")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True
    caption.runs[0].font.size = Pt(8)
    doc.add_picture(str(FIGURES / "03_chamber_variation.png"), width=Inches(5.6))
    caption = doc.add_paragraph("Figure 3. Yield distribution by chamber.")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True
    caption.runs[0].font.size = Pt(8)
    doc.add_paragraph(
        "The chamber comparison is a signal for stratification and physical review, "
        "not proof of a chamber effect. Recipe mix, incoming lots, maintenance state, "
        "and run timing are plausible confounders."
    )

    doc.add_heading("1.3 Parameter screening and root-cause hypotheses", level=2)
    yield_corr = correlations["yield_pct"].drop("yield_pct").sort_values()
    bullets = [
        (
            "Alignment deviation",
            yield_corr["alignment_deviation_um"],
            "Inspect alignment calibration, clamping, and mark quality.",
        ),
        (
            "Particle count",
            yield_corr["particle_count"],
            "Inspect chamber condition, cleaning effectiveness, and particle trends.",
        ),
        (
            "Pressure deviation",
            yield_corr["pressure_deviation_mtorr"],
            "Check pressure-control stability and interactions with etch settings.",
        ),
        (
            "Etch-time deviation",
            yield_corr["etch_time_deviation_s"],
            "Review endpoint detection, recipe execution, and chamber matching.",
        ),
    ]
    for name, corr, action in bullets:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.add_run(f"{name} (r = {corr:.3f}). ").bold = True
        paragraph.add_run(action)
    doc.add_picture(str(FIGURES / "04_correlation_heatmap.png"), width=Inches(5.9))
    caption = doc.add_paragraph(
        "Figure 4. Pearson correlations using absolute distance from nominal where appropriate."
    )
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True
    caption.runs[0].font.size = Pt(8)
    doc.add_paragraph(
        "Absolute deviations were engineered because a process may degrade on either "
        "side of target while showing weak correlation with the signed raw setting. "
        "This is a useful process-integration habit: test the physical relationship "
        "implied by the mechanism, not only the most convenient statistical form."
    )

    doc.add_heading("1.4 DOE-style controlled comparison", level=2)
    interaction = effects.loc[
        effects["term"] == "Temperature x Pressure", "effect"
    ].iat[0]
    temp = effects.loc[effects["term"] == "Temperature", "effect"].iat[0]
    pressure = effects.loc[effects["term"] == "Pressure", "effect"].iat[0]
    doc.add_paragraph(
        "The randomized and balanced 2×2 experiment used 12 replicates per "
        "temperature–pressure combination. Estimated full coded effects were "
        f"{temp:.2f} points for temperature, {pressure:.2f} points for pressure, "
        f"and {interaction:.2f} points for their interaction."
    )
    doc.add_picture(str(FIGURES / "06_doe_interaction.png"), width=Inches(5.7))
    caption = doc.add_paragraph(
        "Figure 5. Nonparallel lines indicate a temperature–pressure interaction."
    )
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True
    caption.runs[0].font.size = Pt(8)
    doc.add_paragraph(
        "The interaction demonstrates why one-factor-at-a-time tuning is inadequate: "
        "the effect of temperature changes with pressure. The high/high treatment "
        "produced the lowest mean yield. Before process release, the next design "
        "should include center points, chamber/lot blocking, engineering constraints, "
        "and confirmation lots."
    )


def add_role_alignment(doc: Document) -> None:
    doc.add_heading("2. Relevance to Intel’s Process Integration Engineer role", level=1)
    doc.add_paragraph(
        "Current Intel role descriptions emphasize process characterization, yield "
        "and defect reduction, statistical root-cause analysis, DOE/SPC, corrective "
        "actions, process monitoring, high-volume manufacturing readiness, and "
        "collaboration across yield, device, defect, module, reliability, and product "
        "engineering teams. Intel Ireland’s Leixlip role also calls out Python-based "
        "analysis, NPI support, quality-event containment, and communicating findings."
    )

    rows = [
        (
            "Yield improvement",
            "Quantified wafer yield, ranked defect loss, and segmented chamber performance.",
            "Turns a broad yield problem into a prioritized improvement roadmap.",
        ),
        (
            "Root-cause closure",
            "Converted statistical signals into physical hypotheses and explicit verification steps.",
            "Shows disciplined separation of signal, mechanism, and confirmation.",
        ),
        (
            "DOE and process characterization",
            "Designed a randomized balanced 2×2 comparison and estimated main and interaction effects.",
            "Directly demonstrates experimental reasoning and process-window awareness.",
        ),
        (
            "Statistical process monitoring",
            "Used variation charts, chamber distributions, Pareto analysis, and correlations.",
            "Demonstrates screening and stratification while acknowledging SPC limits.",
        ),
        (
            "Corrective action",
            "Proposed containment, chamber checks, calibration, control verification, and confirmation lots.",
            "Connects analysis to executable manufacturing action.",
        ),
        (
            "Python/data analysis",
            "Built a reproducible pandas/NumPy/matplotlib workflow with exported data and charts.",
            "Matches the role’s need to synthesize manufacturing data into actionable insight.",
        ),
        (
            "Technical communication",
            "Produced an executive summary, engineering caveats, visual evidence, and decision-oriented recommendations.",
            "Supports communication across multidisciplinary teams and quality stakeholders.",
        ),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    headers = ["Role requirement", "Project evidence", "Engineering value"]
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = text
        set_cell_shading(cell, INTEL_BLUE)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(WHITE)
        cell.paragraphs[0].runs[0].bold = True
        set_cell_margins(cell)
    set_repeat_table_header(table.rows[0])
    for row_index, values in enumerate(rows, start=1):
        cells = table.add_row().cells
        for cell, value in zip(cells, values):
            cell.text = value
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        if row_index % 2 == 0:
            for cell in cells:
                set_cell_shading(cell, LIGHT_GREY)

    doc.add_heading("What this project demonstrates credibly", level=2)
    strengths = [
        "Structured problem solving from detection through proposed verification.",
        "Comfort with wafer-level manufacturing data and defect/yield vocabulary.",
        "Correct use of Pareto prioritization, stratification, correlation, and DOE.",
        "Recognition of interactions and confounding rather than overreliance on pithy correlations.",
        "Ability to automate a repeatable analysis and communicate an engineering disposition.",
    ]
    for item in strengths:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("What it does not demonstrate", level=2)
    gaps = [
        "Hands-on semiconductor fab, cleanroom, metrology, or tool ownership experience.",
        "Real device physics, electrical test structures, wafer maps, or failure-analysis imagery.",
        "Formal capability analysis against specification limits (Cpk/Ppk) or a qualified SPC control plan.",
        "NPI execution, technology transfer, reliability qualification, or customer quality-event ownership.",
        "Cross-functional leadership under real manufacturing constraints.",
    ]
    for item in gaps:
        doc.add_paragraph(item, style="List Bullet")
    doc.add_paragraph(
        "These boundaries should be stated directly in an interview. The project is "
        "strong evidence of analytical readiness; it is not a substitute for fab "
        "experience."
    )


def add_corrective_action_plan(doc: Document) -> None:
    doc.add_heading("3. Proposed corrective-action plan", level=1)
    rows = [
        (
            "0–24 hours",
            "Contain",
            "Avoid high-temperature/high-pressure treatment; increase review of chamber C output.",
            "Exposure limited; affected material identified.",
        ),
        (
            "1–3 days",
            "Diagnose",
            "Inspect chamber C; verify particle monitors, alignment calibration, pressure stability, and etch endpoint.",
            "Physical evidence supports or rejects each hypothesis.",
        ),
        (
            "1–2 weeks",
            "Confirm",
            "Run blocked DOE across chambers/lots with randomization, center points, and predeclared responses.",
            "Effects repeat with acceptable uncertainty.",
        ),
        (
            "2–4 weeks",
            "Implement",
            "Set reaction limits, update recipe/process windows, document controls, and train owners.",
            "Controls are executable and traceable.",
        ),
        (
            "Ongoing",
            "Sustain",
            "Trend yield and defect rates by chamber/lot; audit recurrence and review false alarms.",
            "Sustained gain without reliability or cycle-time penalty.",
        ),
    ]
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Timing", "Phase", "Action", "Exit criterion"]
    for cell, header in zip(table.rows[0].cells, headers):
        cell.text = header
        set_cell_shading(cell, DARK_BLUE)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(WHITE)
        cell.paragraphs[0].runs[0].bold = True
        set_cell_margins(cell)
    set_repeat_table_header(table.rows[0])
    for index, values in enumerate(rows):
        cells = table.add_row().cells
        for cell, value in zip(cells, values):
            cell.text = value
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        if index % 2:
            for cell in cells:
                set_cell_shading(cell, LIGHT_GREY)

    doc.add_heading("Success measures", level=2)
    measures = [
        "Mean yield improvement versus a pre-change baseline with confidence intervals.",
        "Reduction in particle and electrical defects per 1,000 tested dies.",
        "Reduced chamber-to-chamber yield spread.",
        "No adverse reliability, performance, cycle-time, or cost impact.",
        "Stable process behavior under a defined control and reaction plan.",
    ]
    for item in measures:
        doc.add_paragraph(item, style="List Bullet")


def add_interview_translation(doc: Document) -> None:
    doc.add_heading("4. How to discuss the project in an Intel interview", level=1)
    doc.add_heading("Concise project narrative", level=2)
    narrative = doc.add_table(rows=4, cols=2)
    narrative.style = "Table Grid"
    items = [
        (
            "Situation",
            "I built a synthetic wafer-yield case study to demonstrate how I would structure a fab yield excursion.",
        ),
        (
            "Task",
            "Identify dominant failure modes, isolate likely process drivers, distinguish correlation from causality, and propose corrective action.",
        ),
        (
            "Action",
            "I automated wafer-level analysis in Python, used Pareto and variation views, engineered physically meaningful deviation variables, and ran a randomized 2×2 DOE with interaction analysis.",
        ),
        (
            "Result",
            "The workflow prioritized particle and electrical loss, isolated chamber C as an investigation target, identified alignment/particle signals, and showed that the high-temperature/high-pressure combination reduced yield.",
        ),
    ]
    for index, (label, text) in enumerate(items):
        narrative.cell(index, 0).text = label
        narrative.cell(index, 1).text = text
        set_cell_shading(narrative.cell(index, 0), LIGHT_BLUE)
        narrative.cell(index, 0).paragraphs[0].runs[0].bold = True
        for cell in narrative.rows[index].cells:
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP

    doc.add_heading("Likely follow-up questions", level=2)
    qa = [
        (
            "Why not claim chamber C caused the loss?",
            "Because chamber assignment was observational and potentially confounded. I would stratify by recipe and lot, inspect tool history, then confirm with a blocked experiment.",
        ),
        (
            "Why use absolute deviation variables?",
            "A process can degrade above or below nominal. Signed linear correlation may cancel that relationship; distance from target better represents the hypothesized mechanism.",
        ),
        (
            "Why is the chart not formal SPC?",
            "Rational subgroups and a stable baseline were not defined. I used it for screening and would select an appropriate I-MR or subgroup chart only after validating sampling and process assumptions.",
        ),
        (
            "What would you add with real fab data?",
            "Wafer maps, tool/chamber history, product and route stratification, metrology, maintenance events, specification limits, inline/electrical responses, and reliability checks.",
        ),
        (
            "What is the key DOE lesson?",
            "The interaction matters. Optimizing temperature or pressure independently could choose a poor joint setting, so process-window decisions must consider factor combinations.",
        ),
    ]
    for question, answer in qa:
        paragraph = doc.add_paragraph()
        paragraph.add_run(question + " ").bold = True
        paragraph.add_run(answer)


def add_method_and_sources(doc: Document) -> None:
    doc.add_heading("5. Method, reproducibility, and sources", level=1)
    doc.add_heading("Reproducibility", level=2)
    doc.add_paragraph(
        "The project uses a fixed random seed and generates the full production and "
        "DOE datasets from code. Running analysis.py regenerates the CSV outputs, "
        "figures, DOE coefficients, and Markdown report. This supports review, "
        "traceability, and controlled revision."
    )
    doc.add_paragraph("Project components:", style=None)
    for item in [
        "analysis.py — data generation, analysis, charting, and report logic",
        "outputs/data — wafer observations, defect summary, correlations, DOE runs, and effects",
        "outputs/figures — six analysis visualizations",
        "outputs/report.md — concise technical findings and actions",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("Intel relevance sources", level=2)
    references = [
        (
            "1. Intel IT — Improve Manufacturing Yield Analysis with AI",
            SOURCE_INTEL_YIELD,
            "Intel describes wafer-level issue detection, yield-impact prioritization, and engineer-led root-cause analysis.",
        ),
        (
            "2. Intel — Process Integration Engineer (Back End)",
            SOURCE_INTEL_BE_ROLE,
            "Role language includes integrated process flows, yield/defect reduction, DOE/SPC/FMEA, corrective action, process monitoring, capability analysis, reliability, and HVM transfer.",
        ),
        (
            "3. Intel — Silicon Photonics TD Process/Product Integration Engineer",
            SOURCE_INTEL_SIP_ROLE,
            "Role language emphasizes process characterization, yield and reliability requirements, experiments, roadmaps, and cross-functional integration.",
        ),
        (
            "4. Intel Ireland Process Integration Engineer listing snapshot",
            SOURCE_IRELAND_ROLE,
            "The Leixlip listing emphasizes yield, DOE, root-cause closure, Python/statistical analysis, NPI, quality containment, and multidisciplinary collaboration.",
        ),
    ]
    for title, url, description in references:
        paragraph = doc.add_paragraph()
        add_hyperlink(paragraph, title, url)
        paragraph.add_run(". " + description)

    doc.add_paragraph("")
    caveat = doc.add_paragraph()
    caveat.add_run("Source note. ").bold = True
    caveat.add_run(
        "Job descriptions change. The alignment reflects listings and Intel materials "
        "available on 3 July 2026 and should be checked against the specific requisition "
        "used for an application."
    )


def add_appendix(doc: Document, production, pareto, effects) -> None:
    doc.add_page_break()
    doc.add_heading("Appendix: key numerical results", level=1)
    doc.add_heading("Defect Pareto", level=2)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    headers = ["Defect", "Count", "Share", "Cumulative"]
    for cell, header in zip(table.rows[0].cells, headers):
        cell.text = header
        set_cell_shading(cell, INTEL_BLUE)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(WHITE)
        cell.paragraphs[0].runs[0].bold = True
    for _, row in pareto.iterrows():
        cells = table.add_row().cells
        values = [
            row["defect_type"],
            f"{int(row['count']):,}",
            f"{row['percentage']:.2f}%",
            f"{row['cumulative_percentage']:.2f}%",
        ]
        for cell, value in zip(cells, values):
            cell.text = str(value)
            set_cell_margins(cell)

    doc.add_heading("Chamber yield", level=2)
    chamber = production.groupby("chamber")["yield_pct"].agg(["mean", "std", "count"])
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    for cell, header in zip(table.rows[0].cells, ["Chamber", "Mean yield", "Std. dev.", "Wafers"]):
        cell.text = header
        set_cell_shading(cell, DARK_BLUE)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(WHITE)
        cell.paragraphs[0].runs[0].bold = True
    for name, row in chamber.iterrows():
        cells = table.add_row().cells
        values = [name, f"{row['mean']:.3f}%", f"{row['std']:.3f}", f"{int(row['count'])}"]
        for cell, value in zip(cells, values):
            cell.text = value
            set_cell_margins(cell)

    doc.add_heading("DOE coefficient summary", level=2)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    for cell, header in zip(table.rows[0].cells, ["Term", "Coefficient", "Full effect", "Effect SE"]):
        cell.text = header
        set_cell_shading(cell, INTEL_BLUE)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(WHITE)
        cell.paragraphs[0].runs[0].bold = True
    for _, row in effects.iterrows():
        cells = table.add_row().cells
        values = [
            row["term"],
            f"{row['estimate']:.3f}",
            f"{row['effect']:.3f}",
            f"{row['effect_se']:.3f}",
        ]
        for cell, value in zip(cells, values):
            cell.text = value
            set_cell_margins(cell)


def set_core_properties(doc: Document) -> None:
    properties = doc.core_properties
    properties.title = "Simulated Wafer Yield Analysis — Intel Process Integration Engineer"
    properties.subject = "Portfolio case study: yield, defect, DOE, and corrective-action analysis"
    properties.author = "Portfolio Candidate"
    properties.keywords = "Intel, process integration, wafer yield, DOE, SPC, Python"
    properties.comments = "Generated from a reproducible synthetic-data analysis."


def main() -> None:
    production = pd.read_csv(DATA / "wafer_production_data.csv")
    pareto = pd.read_csv(DATA / "defect_pareto.csv")
    correlations = pd.read_csv(DATA / "process_correlations.csv", index_col=0)
    effects = pd.read_csv(DATA / "doe_effects.csv")

    doc = Document()
    configure_document(doc)
    set_core_properties(doc)
    add_title_page(doc)
    add_executive_summary(doc, production, pareto, effects)
    add_findings(doc, production, pareto, correlations, effects)
    add_role_alignment(doc)
    add_corrective_action_plan(doc)
    add_interview_translation(doc)
    add_method_and_sources(doc)
    add_appendix(doc, production, pareto, effects)
    doc.save(OUTPUT)
    print(f"Created: {OUTPUT}")


if __name__ == "__main__":
    main()

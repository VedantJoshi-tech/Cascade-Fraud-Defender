"""
Solution Walkthrough Documentation Generator
Automatically generates comprehensive documentation for the Cascade Agent fraud defense system.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os
import sys


def create_styled_document():
    """Create a new document with custom styling."""
    doc = Document()
    styles = doc.styles
    
    # Title style
    title_style = styles.add_style('CustomTitle', WD_STYLE_TYPE.PARAGRAPH)
    title_font = title_style.font
    title_font.name = 'Arial'
    title_font.size = Pt(24)
    title_font.bold = True
    title_font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
    
    # Heading 1 style
    heading1_style = styles.add_style('CustomHeading1', WD_STYLE_TYPE.PARAGRAPH)
    heading1_font = heading1_style.font
    heading1_font.name = 'Arial'
    heading1_font.size = Pt(18)
    heading1_font.bold = True
    heading1_font.color.rgb = RGBColor(0, 51, 102)
    
    # Heading 2 style
    heading2_style = styles.add_style('CustomHeading2', WD_STYLE_TYPE.PARAGRAPH)
    heading2_font = heading2_style.font
    heading2_font.name = 'Arial'
    heading2_font.size = Pt(14)
    heading2_font.bold = True
    heading2_font.color.rgb = RGBColor(51, 51, 51)
    
    # Normal style
    normal_style = styles.add_style('CustomNormal', WD_STYLE_TYPE.PARAGRAPH)
    normal_font = normal_style.font
    normal_font.name = 'Arial'
    normal_font.size = Pt(11)
    normal_font.color.rgb = RGBColor(0, 0, 0)
    
    return doc


def add_title(doc, text):
    """Add a title to the document."""
    paragraph = doc.add_paragraph(text)
    paragraph.style = 'CustomTitle'
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return paragraph


def add_heading(doc, text, level=1):
    """Add a heading to the document."""
    if level == 1:
        paragraph = doc.add_paragraph(text)
        paragraph.style = 'CustomHeading1'
    elif level == 2:
        paragraph = doc.add_paragraph(text)
        paragraph.style = 'CustomHeading2'
    else:
        paragraph = doc.add_heading(text, level=level)
    return paragraph


def add_paragraph(doc, text):
    """Add a normal paragraph to the document."""
    paragraph = doc.add_paragraph(text)
    paragraph.style = 'CustomNormal'
    return paragraph


def add_bullet_point(doc, text):
    """Add a bullet point to the document."""
    paragraph = doc.add_paragraph(text, style='List Bullet')
    for run in paragraph.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(11)
    return paragraph


def add_numbered_list(doc, text):
    """Add a numbered list item to the document."""
    paragraph = doc.add_paragraph(text, style='List Number')
    for run in paragraph.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(11)
    return paragraph


def add_code_block(doc, code):
    """Add a code block to the document."""
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(code)
    run.font.name = 'Courier New'
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(40, 40, 40)
    paragraph.paragraph_format.left_indent = Inches(0.4)
    return paragraph


def generate_solution_walkthrough():
    """Generate the complete solution walkthrough document."""
    doc = create_styled_document()
    
    # Title
    add_title(doc, "Cascade Agent: AI-Powered Payment Fraud Defense System")
    add_paragraph(doc, "Mastercard Innovation Challenge @ GFF 2026")
    add_paragraph(doc, "")
    
    # Executive Summary
    add_heading(doc, "Executive Summary", 1)
    add_paragraph(doc, 
        "The Cascade Agent system represents a closed-loop Red Team/Blue Team AI defense framework "
        "engineered for next-generation payment security. By combining synthetic adversarial attack generation, "
        "spatiotemporal feature engineering, and a self-improving PyTorch LSTM Autoencoder, the platform "
        "autonomously discovers emerging GenAI fraud vectors and fortifies production defenses in real time.")
    add_paragraph(doc, "")
    
    # System Architecture
    add_heading(doc, "System Architecture", 1)
    add_paragraph(doc, "The system is built on a modular architecture consisting of six main components:")
    add_paragraph(doc, "")
    
    add_heading(doc, "Component Overview", 2)
    add_bullet_point(doc, "identify/ - Attack vector definitions and GenAI threat taxonomy")
    add_bullet_point(doc, "generate/ - Synthetic transaction generation and spatiotemporal feature engineering")
    add_bullet_point(doc, "defend/ - PyTorch LSTM Autoencoder for sequence anomaly detection")
    add_bullet_point(doc, "app/ - Streamlit dashboard for real-time monitoring and attack injection")
    add_bullet_point(doc, "docs/ - Automated walkthrough and technical report generator")
    add_bullet_point(doc, "main.py - Closed-loop orchestration and dynamic retraining pipeline")
    add_paragraph(doc, "")
    
    # PyTorch Architecture
    add_heading(doc, "PyTorch LSTM Autoencoder Architecture", 1)
    add_paragraph(doc, 
        "The Blue Team defense mechanism utilizes a sequence-based LSTM Autoencoder implemented in PyTorch "
        "to capture complex temporal payment dynamics without relying on hardcoded static rules:")
    add_paragraph(doc, "")
    
    add_heading(doc, "Model Architecture", 2)
    add_paragraph(doc, "The autoencoder network utilizes a compressed latent bottleneck (64 → 32 → 64):")
    add_paragraph(doc, "")
    
    add_heading(doc, "Encoder Pipeline:", 2)
    add_bullet_point(doc, "LSTM Layer 1: input_size (19 features) → 64 hidden units (batch_first=True)")
    add_bullet_point(doc, "LSTM Layer 2: 64 → 32 hidden units (compressed latent sequence representation)")
    add_paragraph(doc, "")
    
    add_heading(doc, "Decoder Pipeline:", 2)
    add_bullet_point(doc, "LSTM Layer 1: 32 → 64 hidden units")
    add_bullet_point(doc, "LSTM Layer 2: 64 → input_size hidden units")
    add_bullet_point(doc, "Linear Output Layer: Fully connected projection to reconstruct input sequence dimensions")
    add_paragraph(doc, "")
    
    add_heading(doc, "Technical Implementation Details", 2)
    add_bullet_point(doc, "Data Processing: Windowed 3D tensors (batch_size, sequence_length, feature_dim)")
    add_bullet_point(doc, "Feature Scaling: Fitted StandardScaler applied across sequence dimensions")
    add_bullet_point(doc, "Loss Objective: nn.MSELoss() calculating per-sequence reconstruction error")
    add_bullet_point(doc, "Optimization: Adam optimizer with learning rate decay")
    add_bullet_point(doc, "Edge Padding: Automatic boundary padding for variable batch lengths")
    add_bullet_point(doc, "Hardware Acceleration: Native CUDA GPU detection and fallback to multi-core CPU")
    add_paragraph(doc, "")
    
    # Feature Engineering
    add_heading(doc, "Feature Engineering Pipeline", 1)
    add_paragraph(doc, 
        "The generator extracts 19 high-dimensional behavioral, temporal, and spatial features:")
    add_paragraph(doc, "")
    
    add_heading(doc, "Temporal Features", 2)
    add_bullet_point(doc, "time_elapsed_between_transactions (Δt in seconds)")
    add_bullet_point(doc, "rolling_count_1h, rolling_count_24h, rolling_count_7d (Sliding transaction frequency)")
    add_bullet_point(doc, "rolling_spend_1h, rolling_spend_24h, rolling_spend_7d (Sliding cumulative expenditure)")
    add_bullet_point(doc, "time_of_day, day_of_week (Cyclic temporal identifiers)")
    add_paragraph(doc, "")
    
    add_heading(doc, "Spatial and Behavioral Features", 2)
    add_bullet_point(doc, "geographic_distance_km (Haversine formula measuring displacement between consecutive points)")
    add_bullet_point(doc, "geo_velocity_kmh (Implied physical speed of card usage in km/h)")
    add_bullet_point(doc, "amount_deviation_from_user_mean (Z-score displacement from baseline profile)")
    add_bullet_point(doc, "merchant_diversity_score (Entropy score across merchant category codes)")
    add_bullet_point(doc, "device_id_change_flag (Binary indicator of device identity spoofing)")
    add_paragraph(doc, "")
    
    add_heading(doc, "Mathematical Formulations", 2)
    add_paragraph(doc, "Haversine Distance Formula:")
    add_code_block(doc, 
        "distance = 2 * R * arcsin(√(sin²(Δlat/2) + cos(lat1) * cos(lat2) * sin²(Δlon/2)))\n"
        "where R = 6371 km (Earth's mean radius)")
    add_paragraph(doc, "")
    
    add_paragraph(doc, "Geographic Velocity Calculation:")
    add_code_block(doc, "geo_velocity_kmh = geographic_distance_km / max(time_elapsed_seconds / 3600.0, 1e-5)")
    add_paragraph(doc, "")
    
    # Attack Vectors
    add_heading(doc, "Identified GenAI Attack Vector Taxonomy", 1)
    add_paragraph(doc, "The Red Team engine simulates three high-fidelity GenAI adversarial attack vectors:")
    add_paragraph(doc, "")
    
    add_heading(doc, "1. LLM-Orchestrated Drip Attacks", 2)
    add_bullet_point(doc, "Sub-threshold micro-transactions ($1.00 - $15.00)")
    add_bullet_point(doc, "High-frequency burst sequencing (10-30 transactions/hour)")
    add_bullet_point(doc, "AI-driven velocity trigger evasion across distributed merchant categories")
    add_bullet_point(doc, "Detection Difficulty: High (bypasses traditional rule-based value thresholds)")
    add_paragraph(doc, "")
    
    add_heading(doc, "2. Adaptive Geo-Hopping", 2)
    add_bullet_point(doc, "Rapid coordinate transitions within 5-15 minute intervals")
    add_bullet_point(doc, "Impossible travel velocities (>900 km/h) simulating IP proxy rotation")
    add_bullet_point(doc, "GPS coordinate spoofing with international routing hops (500-10,000 km)")
    add_bullet_point(doc, "Detection Difficulty: Medium-High")
    add_paragraph(doc, "")
    
    add_heading(doc, "3. Synthetic Account Aging", 2)
    add_bullet_point(doc, "Long-tail baseline trust building (30-180 days of normal small transactions)")
    add_bullet_point(doc, "Gradual credit/spending limit expansion (10% stepped increments)")
    add_bullet_point(doc, "Sudden coordinated exfiltration surge (10x-50x baseline volume)")
    add_bullet_point(doc, "Detection Difficulty: Very High (leverages established behavioral trust)")
    add_paragraph(doc, "")
    
    # Detection Metrics
    add_heading(doc, "Detection Metrics & Evaluation Methodology", 1)
    add_paragraph(doc, "Model performance is evaluated on reconstruction error distribution separation:")
    add_paragraph(doc, "")
    
    add_heading(doc, "Evaluation Criteria", 2)
    add_bullet_point(doc, "Precision: TP / (TP + FP) - Purity of flagged fraud alerts")
    add_bullet_point(doc, "Recall: TP / (TP + FN) - Total fraud capture rate")
    add_bullet_point(doc, "F1 Score: Harmonic mean balancing precision and recall")
    add_bullet_point(doc, "False Positive Rate (FPR): FP / (FP + TN) - Guardrail to prevent merchant friction")
    add_bullet_point(doc, "Adaptive Threshold: Dynamically calibrated at the 95th-99th percentile of normal baseline errors")
    add_paragraph(doc, "")
    
    # Closed-Loop System
    add_heading(doc, "Closed-Loop Adversarial Orchestration", 1)
    add_paragraph(doc, "The closed-loop orchestrator (main.py) automates a 4-phase continuous hardening cycle:")
    add_paragraph(doc, "")
    
    add_numbered_list(doc, "Phase 1: Baseline Generation & Cold-Start Training - Generates normal transactions and trains the initial Autoencoder.")
    add_numbered_list(doc, "Phase 2: Adversarial Injection - Streams simulated novel GenAI attack vectors through the active defense model.")
    add_numbered_list(doc, "Phase 3: Evasion Identification - Isolates False Negatives (fraud transactions that bypassed the anomaly threshold).")
    add_numbered_list(doc, "Phase 4: Dynamic Fine-Tuning - Appends evasive sequences with sample weighting to retrain the model and recalibrate thresholds.")
    add_paragraph(doc, "")
    
    # Deployment and Implementation
    add_heading(doc, "Real-World Feasibility in Live Payment Environments", 1)
    add_paragraph(doc, "Engineered for real-world integration into low-latency payment rails:")
    add_paragraph(doc, "")
    
    add_heading(doc, "Low Latency & High Throughput", 2)
    add_bullet_point(doc, "Sub-15ms PyTorch sequence inference suitable for real-time authorization flows")
    add_bullet_point(doc, "Sliding-window buffer caching to maintain stateful rolling counts in memory (e.g., Redis)")
    add_paragraph(doc, "")
    
    add_heading(doc, "Production Integration", 2)
    add_bullet_point(doc, "Exposes REST/gRPC endpoints compatible with standard ISO 8583 payment messaging formats")
    add_bullet_point(doc, "Configurable risk thresholds allow banks to balance friction vs. risk tolerance")
    add_paragraph(doc, "")
    
    # Technical Requirements
    add_heading(doc, "Technical Dependencies", 1)
    add_code_block(doc, 
        "torch>=2.0.0\n"
        "pandas>=2.0.0\n"
        "numpy>=1.24.0\n"
        "scikit-learn>=1.3.0\n"
        "streamlit>=1.30.0\n"
        "plotly>=5.18.0\n"
        "geopy>=2.4.0\n"
        "python-docx>=1.1.0\n"
        "seaborn>=0.12.0\n"
        "matplotlib>=3.7.0")
    add_paragraph(doc, "")
    
    # Save the document
    output_path = "docs/Solution_Walkthrough.docx"
    os.makedirs("docs", exist_ok=True)
    doc.save(output_path)
    
    return output_path


def main():
    """Main execution function."""
    print("Generating Solution Walkthrough documentation (.docx)...")
    try:
        output_path = generate_solution_walkthrough()
        print(f"SUCCESS: Solution Walkthrough generated at '{output_path}'")
        return True
    except Exception as e:
        print(f"ERROR: Failed to generate document: {str(e)}")
        return False


if __name__ == "__main__":
    main()
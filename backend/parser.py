import pandas as pd
import pdfplumber
import json
import re

def parse_file(filepath):
    """
    Returns structured dictionary with fields like:
    general info, TX stats, RX stats, QoS, jitter, etc.
    """
    content = ""
    if filepath.endswith(".csv"):
        content = pd.read_csv(filepath).to_string()
    elif filepath.endswith(".json"):
        with open(filepath, "r") as f:
            content = json.dumps(json.load(f))
    elif filepath.endswith(".pdf"):
        text = ""
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                if page.extract_text():
                    text += page.extract_text() + "\n"
        content = text
    else:
        with open(filepath, "r") as f:
            content = f.read()

    # -------------------
    # Extract fields
    # -------------------
    data = {}

    # General Information
    data['Company'] = re.search(r"Company\s+(\w+)", content)
    data['Company'] = data['Company'].group(1) if data['Company'] else "Unknown"

    data['User'] = re.search(r"User\s+(\w+)", content)
    data['User'] = data['User'].group(1) if data['User'] else "Unknown"

    data['DuT'] = re.search(r"DuT\s+([\d\.]+)", content)
    data['DuT'] = data['DuT'].group(1) if data['DuT'] else "Unknown"

    data['IP Address'] = re.search(r"IP Address\s+([\d\.\/]+)", content)
    data['IP Address'] = data['IP Address'].group(1) if data['IP Address'] else "Unknown"

    data['Slot/Port'] = re.search(r"Slot / Port\s+(\d+/\d+)", content)
    data['Slot/Port'] = data['Slot/Port'].group(1) if data['Slot/Port'] else "Unknown"

    data['TX Frames'] = re.search(r"Total Frames\s+(\d+)", content)
    data['TX Frames'] = int(data['TX Frames'].group(1)) if data['TX Frames'] else 0

    data['RX Good Frames'] = re.search(r"Total Good Frames\s+(\d+)", content)
    data['RX Good Frames'] = int(data['RX Good Frames'].group(1)) if data['RX Good Frames'] else 0

    data['Average Bandwidth'] = re.search(r"Average\s+(\d+)", content)
    data['Average Bandwidth'] = int(data['Average Bandwidth'].group(1)) if data['Average Bandwidth'] else 0

    data['Jitter'] = re.search(r"Curr. Avrg\.\s+\[ns\]\s+([\d\.]+)", content)
    data['Jitter'] = float(data['Jitter'].group(1)) if data['Jitter'] else 0.0

    return content, data

def analyze_report(text):
    text = text.lower()
    faults = []
    if "loss" in text or "attenuation" in text:
        faults.append("Fiber Fault")
    if "latency" in text or "delay" in text:
        faults.append("Latency Issue")
    if "jitter" in text:
        faults.append("Jitter Issue")
    if "packet" in text or "drop" in text:
        faults.append("Packet Loss")

    status = "FAIL" if faults else "PASS"
    fault_type = ", ".join(faults) if faults else "No Fault Detected"
    return status, fault_type

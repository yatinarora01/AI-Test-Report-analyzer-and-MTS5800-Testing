def suggest_action(fault_type):
    actions = {
        "Fiber Fault": "Clean fiber connectors, check splice loss, measure optical power.",
        "Latency Issue": "Verify routing path, check congestion, inspect QoS policies.",
        "Jitter Issue": "Check synchronization, buffer configuration, and real-time traffic.",
        "Packet Loss": "Inspect interface errors, congestion points, and firewall rules."
    }
    for key in actions:
        if key in fault_type:
            return actions[key]
    return "System healthy. No corrective action required."

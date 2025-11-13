def compare(single_time, multi_time):
    faster = "Multi-thread" if multi_time < single_time else "Single-thread"
    diff = round(abs(single_time - multi_time), 2)
    return {"faster": faster, "difference": diff}

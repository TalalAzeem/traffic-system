
def get_density(count):
    if count < 5:
        return "Low"
    elif count < 15:
        return "Medium"
    return "High"

def smart_signal(count):
    if count > 20:
        return "60s"
    elif count > 10:
        return "40s"
    return "20s"

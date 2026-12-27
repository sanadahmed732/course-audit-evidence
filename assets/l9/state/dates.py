from datetime import datetime
def read_day(text):
    return datetime.strptime(text, "%d/%m/%Y")
print(read_day("45/12/2026"))

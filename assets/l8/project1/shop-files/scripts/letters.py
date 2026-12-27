from pathlib import Path
path = Path("data/old_name.txt")
text = path.read_text(encoding="cp1256")
print(len(text), len(path.read_bytes()))
print(ascii(text))

seen = []
first = "none"
while True:
    text = input()
    if not text:
        break
    if text not in seen:
        seen.append(text)
    elif first == "none":
        first = text
print(f"Unique : {len(seen)}")
print(f"First repeat : {first}")

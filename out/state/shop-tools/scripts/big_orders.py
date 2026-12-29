big = 0
biggest = 0
while True:
    text = input()
    if not text:
        break
    quantity = int(text)
    if quantity >= 10:
        big += 1
    if quantity > biggest:
        biggest = quantity
print(f"Big orders : {big}")
print(f"Biggest : {biggest}")

units = {}
while True:
    text = input()
    if not text:
        break
    product, quantity = text.split(",")
    units[product] = units.get(product, 0) + int(quantity)
best = "none"
biggest = 0
for product, total in units.items():
    if total > biggest:
        best = product
        biggest = total
print(f"Products : {len(units)}")
print(f"Best : {best}")
print(f"Units : {biggest}")

# The daily report. It works, but the whole program is in one file.
# Screen output is ASCII only.
orders = []
while True:
    text = input()
    if not text:
        break
    product, quantity = text.split(",")
    orders.append((product, int(quantity)))

units = {}
for product, quantity in orders:
    units[product] = units.get(product, 0) + quantity

total = 0
best = "none"
biggest = 0
for product, number in units.items():
    total += number
    if number > biggest:
        best = product
        biggest = number

if total >= 100:
    day = "Big day"
else:
    day = "Quiet day"

print("Daily report")
print(f"Orders : {len(orders)}")
print(f"Units : {total}")
for product, number in units.items():
    print(f"{product} : {number}")
print(f"Best : {best}")
print(f"Day : {day}")

total = 0
count = 0
while True:
    text = input()
    if not text:
        break
    quantity = int(text)
    if quantity == 0:
        continue
    total += quantity
    count += 1
print(f"Orders : {count}")
print(f"Units : {total}")
if count:
    print(f"Average : {total / count:.1f}")
else:
    print("No orders")

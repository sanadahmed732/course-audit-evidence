quantities = []
while True:
    text = input()
    if not text:
        break
    quantities.append(int(text))
print(f"Orders : {len(quantities)}")
print(f"Third : {quantities[2]}")
print(f"Last : {quantities[-1]}")
print(f"Units : {sum(quantities)}")
print(f"Top three : {sorted(quantities)[-3:]}")

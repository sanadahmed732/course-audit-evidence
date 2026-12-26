quantities = []
while True:
    text = input()
    if not text:
        break
    quantities.append(int(text))
print(f"Big : {[quantity for quantity in quantities if quantity >= 10]}")
print(f"Last three : {quantities[-3:]}")

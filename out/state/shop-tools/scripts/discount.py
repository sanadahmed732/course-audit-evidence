price = float(input("Price: "))
percent = float(input("Percent: "))
save = price * percent / 100
print(f"You save : {save:.2f}")
print(f"You pay : {price - save:.2f}")

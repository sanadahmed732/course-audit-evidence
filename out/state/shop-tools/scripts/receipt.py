# Receipt for one order. Screen output is ASCII only.
price = float(input("Price: "))
quantity = int(input("Quantity: "))
total = price * quantity
print(f"Total : {total:.2f}")

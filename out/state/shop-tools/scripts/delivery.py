total = float(input("Total: "))
pickup = input("Pickup (yes/no): ") == "yes"
if pickup or total >= 500:
    print("Delivery : 0")
elif total >= 200:
    print("Delivery : 30")
else:
    print("Delivery : 50")

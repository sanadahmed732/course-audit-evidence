paid = input("Paid (yes/no): ") == "yes"
regular = input("Regular (yes/no): ") == "yes"
if paid or regular:
    print("Send it")
else:
    print("Wait")
if regular and not paid:
    print("Add to the bill")

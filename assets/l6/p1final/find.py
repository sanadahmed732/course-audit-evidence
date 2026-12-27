wanted = input("Find: ")
products = []
while True:
    text = input()
    if not text:
        break
    products.append(text)
print(f"Times : {products.count(wanted)}")
if wanted in products:
    print(f"First : {products.index(wanted) + 1}")
else:
    print("First : none")

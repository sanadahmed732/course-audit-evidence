for text in ["3", "two", "4"]:
    try:
        print(int(text))
    except ValueError:
        print("Not a number :", text)

def steps():
    print("Working on 1")
    yield 1
    print("Working on 2")
    yield 2
numbers = steps()
print("Nothing yet")
print("Got", next(numbers))
print("Got", next(numbers))

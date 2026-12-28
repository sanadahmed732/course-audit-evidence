class Door:
    def __enter__(self):
        print("Open")
        return self
    def __exit__(self, kind, error, trace):
        print("Close")
with Door():
    print("Work")
    int("two")

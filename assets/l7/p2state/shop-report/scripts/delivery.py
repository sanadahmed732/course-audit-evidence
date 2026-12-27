def get_delivery(total):
    if total >= 500:
        return 0
    if total >= 200:
        return 30
    return 50
print(get_delivery(620), get_delivery(200), get_delivery(80))

def division(a, b):
    if b == 0:
        return "No se puede dividir por cero."
    return float(a) / float(b)

if __name__ == "__main__":
    print(division(10, 2))
    print(division(10, 0))
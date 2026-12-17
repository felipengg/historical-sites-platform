import suma, multiplicar, division, resta

def calcular (operacion, a , b):
    if operacion == "suma":
        return suma.suma(a, b)
    elif operacion == "resta":
        return resta.resta(a, b)
    elif operacion == "multiplicacion":
        return multiplicar.multiplicar(a, b)
    elif operacion == "division":
        return division.division(a, b)
    
if __name__ == "__main__":
    print("Seleccione una operacion: suma, resta, multiplicacion, division")
    operacion = input("Ingrese la operacion: ")
    num1 = float(input("Ingrese el primer numero: "))
    num2 = float(input("Ingrese el segundo numero: "))
    resultado = calcular(operacion, num1, num2)
    print(f"Resultado: {resultado}")
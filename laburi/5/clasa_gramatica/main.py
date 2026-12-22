import sys

from gramatica import EroareGramatica, Gramatica


def multime(simboluri):
    return "{" + ", ".join(simboluri) + "}"

def afiseaza_simboluri(gramatica):
    print(f"Terminale:   {multime(gramatica.terminale)}")
    print(f"Neterminale: {multime(gramatica.neterminale)}")
    print(f"Simbolul de start: {gramatica.start}")

def afiseaza_neutilizabile(gramatica):
    neutilizabile = gramatica.neutilizabile()
    if not neutilizabile:
        print("Gramatica NU are simboluri neutilizabile.")
        return
    print(f"Gramatica ARE simboluri neutilizabile: {multime(neutilizabile)}")
    print(f"  neproductive: {multime(gramatica.neproductive())}")
    print(f"  inaccesibile: {multime(gramatica.inaccesibile())}")
    if gramatica.genereaza_limbajul_vid():
        print("Simbolul de start este neproductiv, deci gramatica genereaza limbajul vid.")


def main():
    cale = sys.argv[1] if len(sys.argv) > 1 else input("Fisierul cu gramatica: ").strip()
    try:
        gramatica = Gramatica.din_fisier(cale)
    except EroareGramatica as eroare:
        print(f"Eroare: {eroare}")
        sys.exit(1)
    afiseaza_simboluri(gramatica)
    print()
    afiseaza_neutilizabile(gramatica)


if __name__ == "__main__":
    main()

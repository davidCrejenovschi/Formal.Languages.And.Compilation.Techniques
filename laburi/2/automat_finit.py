import sys
from pathlib import Path

SECTIUNI = ("stari", "alfabet", "initiala", "finale", "tranzitii")


class EroareAutomat(Exception):
    pass


def fara_duplicate(elemente):
    return list(dict.fromkeys(elemente))


class AutomatFinit:
    
    def __init__(self, stari, alfabet, stare_initiala, stari_finale, tranzitii):
        self.stari = fara_duplicate(stari)
        self.alfabet = fara_duplicate(alfabet)
        self.stare_initiala = stare_initiala
        self.stari_finale = fara_duplicate(stari_finale)
        self.tranzitii = {}

        if not self.stari:
            raise EroareAutomat("multimea starilor este vida")
        if not self.alfabet:
            raise EroareAutomat("alfabetul este vid")
        self.cere_stare(stare_initiala, "starea initiala")
        for stare in self.stari_finale:
            self.cere_stare(stare, "starea finala")
        for sursa, simbol, destinatie in tranzitii:
            self.adauga_tranzitie(sursa, simbol, destinatie)

        self.determinist = all(len(d) == 1 for d in self.tranzitii.values())

    # b^m reunit cu ab^2na

    @classmethod
    def din_fisier(cls, cale):
        try:
            text = Path(cale).read_text(encoding="utf-8")
        except OSError as eroare:
            raise EroareAutomat(f"nu pot citi fisierul '{cale}': {eroare.strerror}")
        return cls.din_text(text)

    @classmethod
    def din_text(cls, text):
        linii = [(nr, linie.strip()) for nr, linie in enumerate(text.splitlines(), start=1)]
        utile = [(nr, linie) for nr, linie in linii if linie and not linie.startswith("#")]
        if len(utile) < len(SECTIUNI):
            raise EroareAutomat(f"lipsesc sectiuni; se asteapta, in ordine: {', '.join(SECTIUNI)}")

        antet, corp = utile[:len(SECTIUNI)], utile[len(SECTIUNI):]
        stari, alfabet, initiala, finale, rest = (
            citeste_sectiune(nr, linie, cheie) for (nr, linie), cheie in zip(antet, SECTIUNI)
        )
        if len(initiala) != 1:
            raise EroareAutomat(f"linia {antet[2][0]}: trebuie data exact o stare initiala")
        if rest:
            raise EroareAutomat(f"linia {antet[4][0]}: tranzitiile se scriu pe liniile urmatoare")

        tranzitii = [t for nr, linie in corp for t in citeste_tranzitii(nr, linie)]
        return cls(stari, "".join(alfabet), initiala[0], finale, tranzitii)

    def cere_stare(self, stare, rol):
        if stare not in self.stari:
            raise EroareAutomat(f"{rol} '{stare}' nu face parte din multimea starilor")

    def adauga_tranzitie(self, sursa, simbol, destinatie):
        self.cere_stare(sursa, "starea sursa")
        self.cere_stare(destinatie, "starea destinatie")
        if simbol not in self.alfabet:
            raise EroareAutomat(f"simbolul '{simbol}' din tranzitia {sursa} -> {destinatie} nu face parte din alfabet")
        destinatii = self.tranzitii.setdefault((sursa, simbol), [])
        if destinatie not in destinatii:
            destinatii.append(destinatie)

    def lungime_prefix_acceptat(self, text, inceput=0):
        if not self.determinist:
            raise EroareAutomat("operatia este definita doar pentru automate finite deterministe")
        stare = self.stare_initiala
        lungime = 0 if stare in self.stari_finale else None
        for pozitie in range(inceput, len(text)):
            destinatii = self.tranzitii.get((stare, text[pozitie]))
            if destinatii is None:
                break
            stare = destinatii[0]
            if stare in self.stari_finale:
                lungime = pozitie - inceput + 1
        return lungime

    def accepta(self, secventa):
        return self.lungime_prefix_acceptat(secventa) == len(secventa)

    def cel_mai_lung_prefix(self, secventa):
        lungime = self.lungime_prefix_acceptat(secventa)
        return None if lungime is None else secventa[:lungime]


def citeste_sectiune(nr, linie, cheie):
    eticheta, separator, valoare = linie.partition(":")
    if not separator or eticheta.strip() != cheie:
        raise EroareAutomat(f"linia {nr}: se astepta '{cheie}:'")
    return valoare.split()


def citeste_tranzitii(nr, linie):
    cuvinte = linie.split()
    if len(cuvinte) < 3:
        raise EroareAutomat(f"linia {nr}: tranzitia trebuie sa aiba forma 'stare simboluri stare'")
    sursa, *grupuri, destinatie = cuvinte
    return [(sursa, simbol, destinatie) for simbol in "".join(grupuri)]


def citeste_de_la_tastatura():
    linii = [
        "stari: " + input("Starile (separate prin spatiu): "),
        "alfabet: " + input("Alfabetul (simboluri de un caracter): "),
        "initiala: " + input("Starea initiala: "),
        "finale: " + input("Starile finale (separate prin spatiu): "),
        "tranzitii:",
    ]
    print("Tranzitiile, cate una pe linie, in forma 'stare simboluri stare' (linie goala = gata):")
    while linie := input("> ").strip():
        linii.append(linie)
    return AutomatFinit.din_text("\n".join(linii))


def incarca_automat(argumente):
    if argumente:
        return AutomatFinit.din_fisier(argumente[0])
    optiune = input("Citire automat: 1 = din fisier, 2 = de la tastatura: ").strip()
    if optiune == "1":
        return AutomatFinit.din_fisier(input("Fisierul: ").strip())
    if optiune == "2":
        return citeste_de_la_tastatura()
    raise EroareAutomat("optiune invalida")


def multime(elemente):
    return "{" + ", ".join(elemente) + "}"


def afiseaza_stari(af):
    print(f"Q  = {multime(af.stari)}")
    print(f"q0 = {af.stare_initiala}")


def afiseaza_alfabet(af):
    print(f"Sigma = {multime(af.alfabet)}")


def afiseaza_tranzitii(af):
    grupate = {}
    for (sursa, simbol), destinatii in af.tranzitii.items():
        for destinatie in destinatii:
            grupate.setdefault((sursa, destinatie), []).append(simbol)
    latime = max((len(sursa) for sursa, _ in grupate), default=0)
    for (sursa, destinatie), simboluri in grupate.items():
        print(f"  {sursa:<{latime}} --[{''.join(simboluri)}]--> {destinatie}")


def afiseaza_finale(af):
    print(f"F = {multime(af.stari_finale)}")


def verifica_secventa(af):
    secventa = input("Secventa: ").strip()
    rezultat = "este acceptata" if af.accepta(secventa) else "NU este acceptata"
    print(f"Secventa '{secventa}' {rezultat}.")


def afiseaza_prefix(af):
    secventa = input("Secventa: ").strip()
    prefix = af.cel_mai_lung_prefix(secventa)
    if prefix is None:
        print("Niciun prefix al secventei nu este acceptat.")
    elif prefix == "":
        print("Cel mai lung prefix acceptat este secventa vida.")
    else:
        print(f"Cel mai lung prefix acceptat: '{prefix}'")


OPTIUNI = {
    "1": ("Multimea starilor", afiseaza_stari),
    "2": ("Alfabetul", afiseaza_alfabet),
    "3": ("Tranzitiile", afiseaza_tranzitii),
    "4": ("Multimea starilor finale", afiseaza_finale),
    "5": ("Verifica daca o secventa este acceptata (AFD)", verifica_secventa),
    "6": ("Cel mai lung prefix acceptat al unei secvente (AFD)", afiseaza_prefix),
}


def meniu(af):
    tip = "determinist" if af.determinist else "nedeterminist"
    print(f"Automatul a fost citit; este {tip}.")
    while True:
        print()
        for cheie, (descriere, _) in OPTIUNI.items():
            print(f"  {cheie}. {descriere}")
        print("  0. Iesire")
        optiune = input("Optiunea: ").strip()
        if optiune == "0":
            return
        if optiune not in OPTIUNI:
            print("Optiune invalida.")
            continue
        try:
            OPTIUNI[optiune][1](af)
        except EroareAutomat as eroare:
            print(f"Eroare: {eroare}")


def main():
    try:
        meniu(incarca_automat(sys.argv[1:]))
    except EroareAutomat as eroare:
        print(f"Eroare: {eroare}")
        sys.exit(1)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()

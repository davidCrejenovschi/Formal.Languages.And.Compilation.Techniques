from pathlib import Path

SAGEATA = "->"
SEPARATOR = "|"
EPSILON = "ε"


class EroareGramatica(Exception):
    pass

def fara_duplicate(elemente):
    return list(dict.fromkeys(elemente))

def este_neterminal(simbol):
    return "A" <= simbol <= "Z"

def este_productiv(simbol, productive):
    return simbol in productive or not este_neterminal(simbol)

def doar_simboluri_productive(drept, productive):
    return all(este_productiv(simbol, productive) for simbol in drept)


class Gramatica:

    def __init__(self, productii):
        if not productii:
            raise EroareGramatica("gramatica nu are nicio productie")
        self.productii = fara_duplicate(productii)
        self.start = self.productii[0][0]
        simboluri = fara_duplicate(simbol for stang, drept in self.productii for simbol in stang + drept)
        self.neterminale = [simbol for simbol in simboluri if este_neterminal(simbol)]
        self.terminale = [simbol for simbol in simboluri if not este_neterminal(simbol)]
        self.simboluri = self.neterminale + self.terminale

    @classmethod
    def din_fisier(cls, cale):
        try:
            text = Path(cale).read_text(encoding="utf-8")
        except OSError as eroare:
            raise EroareGramatica(f"nu pot citi fisierul '{cale}': {eroare.strerror}")
        return cls.din_text(text)

    @classmethod
    def din_text(cls, text):
        productii = []
        for nr, linie in enumerate(text.splitlines(), start=1):
            if linie.strip():
                productii += citeste_regula(nr, linie)
        return cls(productii)

    def neterminale_productive(self):
        productive = set()
        while True:
            noi = {
                stang for stang, drept in self.productii
                if stang not in productive and doar_simboluri_productive(drept, productive)
            }
            if not noi:
                return productive
            productive |= noi

    def accesibile(self, productii):
        accesibile = {self.start}
        while True:
            noi = {simbol for stang, drept in productii if stang in accesibile for simbol in drept} - accesibile
            if not noi:
                return accesibile
            accesibile |= noi

    def simboluri_utile(self):
        productive = self.neterminale_productive()
        ramase = [(stang, drept) for stang, drept in self.productii if doar_simboluri_productive(drept, productive)]
        return {simbol for simbol in self.accesibile(ramase) if este_productiv(simbol, productive)}

    def neproductive(self):
        productive = self.neterminale_productive()
        return [simbol for simbol in self.neterminale if simbol not in productive]

    def inaccesibile(self):
        neproductive = self.neproductive()
        utile = self.simboluri_utile()
        return [simbol for simbol in self.simboluri if simbol not in utile and simbol not in neproductive]

    def neutilizabile(self):
        utile = self.simboluri_utile()
        return [simbol for simbol in self.simboluri if simbol not in utile]

    def genereaza_limbajul_vid(self):
        return self.start in self.neproductive()


def citeste_regula(nr, linie):
    stang, sageata, drept = linie.replace("→", SAGEATA).partition(SAGEATA)
    stang = stang.strip()
    if not sageata:
        raise EroareGramatica(f"linia {nr}: lipseste '{SAGEATA}'")
    if len(stang) != 1 or not este_neterminal(stang):
        raise EroareGramatica(f"linia {nr}: in stanga lui '{SAGEATA}' trebuie sa fie un singur neterminal (litera mare)")
    return [(stang, simbolurile(alternativa)) for alternativa in drept.split(SEPARATOR)]

def simbolurile(alternativa):
    return "".join(caracter for caracter in alternativa if not caracter.isspace() and caracter != EPSILON)

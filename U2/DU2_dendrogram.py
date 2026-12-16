import random as rn
import matplotlib.pyplot as plt
import numpy as np
import rasterio as rs

zaplava_barev = ["r", "g", "b", "m", "y", "c", "k", "w"]

class Bod:

    def __init__(self, souradnice, klaster = None ):
        self.souradnice = souradnice
        self.klaster = klaster


    def nejblizsi (self, kandidati):             # Najdeme nejblizsi bod ze seznamu kandidatu
        minimum = 0
        nalez = False
        for prvek in kandidati:
            dalka = vzdalenost( self, prvek)
            if (dalka < minimum or nalez == False):
                minimum = dalka
                nalez = prvek

        return nalez

    def zarad_bod (self, tridy):                  #Priradi bod do tridy k nejblizsimu centroidu
        kam = self.nejblizsi( tridy)
        kam.prvky.append(self)



class Trida:

    def __init__(self, prvky, bod, jmeno = None):
        self.centroid = bod
        self.prvky = prvky
        self.jmeno = jmeno

    def aktualizuj_centroid(self):

        if len(self.prvky) == 0:                # Prazdna trida - centroid nechame na miste
            return 0

        delka = len(self.centroid.souradnice)
        souradnice = [ 0 for x in range (delka)]
        for x in self.prvky:
            for p in range (delka):
                souradnice[p] += x.souradnice[p]

        if len(self.prvky) != 0:
            for p in range (delka):
                souradnice[p] = souradnice[p] / len(self.prvky)
        novy = Bod(souradnice)

        pohyb = vzdalenost(self.centroid, novy)

        self.centroid = novy
        return pohyb

    
    
def vzdalenost (bod_1, bod_2):                  # Vzdalenost 2 bodu euklidovsky - jelikoz jde jen o porovnani, neodmocnujeme!!!!

    euklid = 0
    if type(bod_2) == Bod:
        for x in range(len(bod_1.souradnice)):
            euklid += (abs(bod_1.souradnice[x] - bod_2.souradnice[x]))**2
    else:                                               #Jde o tridu zastupovanou svym centrem
        for x in range(len(bod_1.souradnice)):
            euklid += (abs(bod_1.souradnice[x] - (bod_2.centroid).souradnice[x]))**2
    return euklid



def prumer_2_bodu(bod_1, bod_2):                         # Najde bod presne v puli usecky mezi bod_1 a bod_2
    rozmer = len(bod_1.souradnice)
    souradnic = [0 for _ in range (rozmer)]
    for p in range (rozmer):
        souradnic [p] = (bod_1.souradnice[p] + bod_2.souradnice[p])/2
    return souradnic


# Schema k-means: 1. nahodne zvolime k centroidu, 2. kazdy bod priradime k nejblizsimu centroidu, 3. centroid posuneme do prumeru jeho bodu, 4. kroky 2 a 3 opakujeme, dokud se centroidy hybou


def k_prumer (k, rozsah, seznam_bodu):      #Vlastni implemenetace metody k-means - pocet trid musi byt na vstupu

    pozic = len(seznam_bodu[0].souradnice)
    seznam_trid = []

    for x in range (k):                    # Vytvorim k-trid
        umisteni = []
        for y in range (pozic):
            umisteni.append(rn.randint(int(rozsah[y][0]), int( rozsah[y][1])))     #Souradnice cetra nahodne v rozsahu dat

        novy_centroid = Bod(umisteni)
        seznam_trid.append(Trida([],novy_centroid, jmeno = x))
    
    pocitadlo = 0
    zastavit = False

    while not zastavit and pocitadlo != 1000:                          # Iterujeme pohyby centra, zastavime pokud - A moc opakovani, nebo B centroidy se moc nehybou
        presnost = iterace(seznam_bodu, seznam_trid)                   # Jedna iterace

        if (pocitadlo > 10 and presnost < 100):             
            zastavit = True

        pocitadlo += 1

    return seznam_trid



def iterace (seznam_bodu, seznam_trid):             # Jedna iterace s pohybem centroidu

    for trida in seznam_trid:                       # Kazdou tridu nema na zacatku zadny prvek
        trida.prvky=[]
    for bod in seznam_bodu:                         # Kazdy bod priradime k nejblizsi
        bod.zarad_bod(seznam_trid)

    pohyby = []                                     # Seznam vzdalenosti |stary_centroid - novy_centorid|
    for trida in seznam_trid:                       # Nyni aktualizujeme centroid
        a = trida.aktualizuj_centroid()
        pohyby.append(a)

    return vzdalenost(Bod([0 for _ in range(len(seznam_trid))]), Bod(pohyby))       # Resime velikost chyboveho vektoru



def rozsah_dat (seznam_bodu):             # Určí minim a maximum každé souradnice
    rozsah= []
    for pozice in range(len(seznam_bodu[0].souradnice)):
        minimum = seznam_bodu[0].souradnice[pozice]
        maximum = seznam_bodu[0].souradnice[pozice]
        for bod in seznam_bodu:
            if bod.souradnice[pozice] > maximum:
                maximum = bod.souradnice[pozice]
            if bod.souradnice[pozice] < minimum:
                minimum = bod.souradnice[pozice]
        rozsah.append( (minimum, maximum))
    return rozsah                             #seznam dvojic (min, max)



def plotuj(seznam_bodu, seznam_trid, souradnice, nazev = "Neco"):     # Kontrola vysledku - Kazdy bod ma mnoho souradnic - proto si ukazeme jen prumet dvou
    X =[]
    Y =[]
    trida =[]

    osa_1 = souradnice[0]                             #Souradnice je dvojice intu, odpovidajich pouzitym souradnice
    osa_2 = souradnice[1]

    for bod in seznam_bodu:
        X.append(bod.souradnice[osa_1])
        Y.append(bod.souradnice[osa_2])
        for x in range(len(seznam_trid)):
            if bod in seznam_trid[x].prvky:           #Prislusnot ke tride je reprezenotavana cislem 0 ... k-1
                trida.append(x)
                
    colormap = []
    zaplava_barev= ["r", "g", "b", "m", "y", "c", "k", "w"]
    for x in range(len(seznam_trid)):
        colormap.append(zaplava_barev[x])
    plt.scatter(X,Y, c=[colormap[t] for t in trida])
    plt.title(nazev)
    plt.show()




# Schema dendrogramu: 1. kazdy bod je samostatny shluk, 2. najdeme dva nejblizsi shluky a spojime je (zastupuje je bod v puli mezi nimi), 
# 3. prepocitame vzdalenosti a opakujeme, dokud nezbyde jediny shluk, 4. strom rozrizneme na pozadovany pocet trid

class bod_dendrogramu:

    def __init__(self, dite_1 = None , dite_2 = None, bod= None, vyska = 0):
        self.dite_1 = dite_1
        self.dite_2 = dite_2
        self.vyska = vyska                              # Vzdalenost, na ktere se deti spojily (list ma 0)
        if dite_1 == None:
            self.bod = bod
            self.prvky = [bod]
        else:
            self.bod = Bod(prumer_2_bodu(dite_1.bod, dite_2.bod))
            self.prvky = dite_1.prvky + dite_2.prvky    # Vsechny puvodni body pod timto uzlem



def vytvor_matici_sousednosti(seznam_bodu):
    vysledek = np.zeros((len(seznam_bodu), len(seznam_bodu)))
    for i in range (len(seznam_bodu)):
        for j in range (len(seznam_bodu)):
            vysledek[i][j] = vzdalenost (seznam_bodu[i], seznam_bodu[j])
    return vysledek



def minimum_matice (matice):                            # Najde radek a sloupec nejmensiho prvku - stačí v knihovně
    poradi = np.argmin(matice)
    return divmod(int(poradi), len(matice))



def sestav_dendogram(seznam_bodu):                      # Vraci seznam uzlu - nejdrive listy, pak spojeni v poradi jak vznikala (posledni je koren)
    reseny_dendogram = []
    for m in seznam_bodu:
        reseny_dendogram.append(bod_dendrogramu(bod = m))

    aktivni = list(reseny_dendogram)                    # Shluky, ktere jeste muzeme spojovat - pozice odpovida radku matice
    matice = vytvor_matici_sousednosti(seznam_bodu)
    np.fill_diagonal(matice, np.inf)                    # Bod nesmime spojit se sebou samym

    for _ in range(len(seznam_bodu) - 1):
        i, j = minimum_matice(matice)
        novy = bod_dendrogramu(aktivni[i], aktivni[j], vyska = matice[i][j]**0.5)       # Vyska uz se kresli, proto odmocnujeme
        reseny_dendogram.append(novy)

        aktivni[i] = novy                               # Novy shluk zabere misto i, misto j uz se nepouzije
        aktivni[j] = None
        matice[j,:] = np.inf
        matice[:,j] = np.inf

        for x in range(len(aktivni)):
            if x != i and aktivni[x] != None:
                matice[i][x] = vzdalenost(novy.bod, aktivni[x].bod)
                matice[x][i] = matice[i][x]

    return reseny_dendogram



def rozrizni_dendrogram(dendrogram, pocet_trid):        # Zrusi poslednich (pocet_trid - 1) spojeni, zbyle podstromy jsou tridy
    uzly = [dendrogram[-1]]
    for x in range(1, pocet_trid):
        posledni = dendrogram[-x]
        uzly.remove(posledni)
        uzly.append(posledni.dite_1)
        uzly.append(posledni.dite_2)

    seznam_trid = []
    for x in range(len(uzly)):
        novacek = Trida(uzly[x].prvky, uzly[x].bod, jmeno=x)
        novacek.aktualizuj_centroid()                   # Centroid jako prumer bodu - stejne jako u k-means, at jde vysledky porovnat
        seznam_trid.append(novacek)

    return seznam_trid



def odhadni_pocet_trid(dendrogram, maximum = 10):       # Rez vedeme tam, kde je mezi dvema spojenimi nejvetsi skok vysky
    nejvetsi_skok = 0
    pocet_trid = 1
    for x in range(2, maximum + 1):
        skok = dendrogram[-x + 1].vyska - dendrogram[-x].vyska
        if skok > nejvetsi_skok:
            nejvetsi_skok = skok
            pocet_trid = x
    return pocet_trid



def plotuj_dendrogram(dendrogram, seznam_trid, nazev = "Dendrogram"):         # Vykresli strom, vetve pod rezem maji barvu sve tridy, vytvořeno s pomocí LLM pro lepší vizulní výsledky
    k = len(seznam_trid)
    listy = dendrogram[-1].prvky                        # Poradi bodu v koreni zaruci, ze se vetve nekrizi
    spojeni = dendrogram[len(listy):]

    osa_x = dict()                                      # Vodorovna poloha uzlu
    for x in range(len(listy)):
        osa_x[listy[x]] = x
    for uzel in dendrogram[:len(listy)]:
        osa_x[uzel] = osa_x[uzel.bod]

    barvy = dict()
    for x in range(k):
        for bod in seznam_trid[x].prvky:
            barvy[bod] = zaplava_barev[x % len(zaplava_barev)]

    for poradi in range(len(spojeni)):
        uzel = spojeni[poradi]
        x_1 = osa_x[uzel.dite_1]
        x_2 = osa_x[uzel.dite_2]
        osa_x[uzel] = (x_1 + x_2)/2

        barva = "k"                                     # Spojeni nad rezem jsou cerna
        if poradi < len(spojeni) - (k - 1):
            barva = barvy[uzel.prvky[0]]
        plt.plot([x_1, x_1, x_2, x_2], [uzel.dite_1.vyska, uzel.vyska, uzel.vyska, uzel.dite_2.vyska], c=barva, linewidth=0.8)

    if k > 1:                                           # Rez v puli mezi poslednim ponechanym a prvnim zrusenym spojenim
        plt.axhline((spojeni[-k].vyska + spojeni[-k + 1].vyska)/2, c="orange", linestyle="--")

    plt.title(nazev)
    plt.xticks([])
    plt.xlabel("Body")
    plt.ylabel("Vzdalenost spojovanych shluku")
    plt.tight_layout()
    plt.show()



# Vyuziti knihovny

from sklearn.cluster import KMeans

def knihovni_reseni(seznam_bodu):

    ciste_souradnice = []

    for bod in seznam_bodu:
        ciste_souradnice.append(bod.souradnice)

    ciste_souradnice = np.array(ciste_souradnice)
    pocet_klasteru = 5
    kmeans = KMeans(n_clusters= pocet_klasteru, random_state=0, n_init="auto").fit(ciste_souradnice)
    stredy = kmeans.cluster_centers_

    seznam_trid =[]
    for x in range(pocet_klasteru):
        misto = stredy[x]
        cetrum = Bod(misto)
        novacek = Trida([],cetrum, jmeno=x)
        seznam_trid.append(novacek)

    for bod in  seznam_bodu:
        bod.zarad_bod(seznam_trid)

    return seznam_trid



def generuj_nahodny_bod(omezeni = [(0,1000000), (0,1000000)], dim = 2):   #Vygeneruje nahodny bod se souradnicemi v rozmezi danem vstupem. Souradnice pro rychlejsi vypocet celociselne

    souradnice =[]
    for x in range (dim):
        souradnice.append(rn.randint(omezeni[x][0], omezeni[x][1]))

    return Bod(souradnice)



def zasum_bod(bod, klas = None, odchylka = 40000):       # Vytvori novy bod se zasumnenimy souradnicemi podle normalniho rozdeleni okolo stareho

    nove_souradnice = []

    for cislo in range (len(bod.souradnice)):
        sumim = np.random.normal(0, odchylka )       #Stred je puvodni cislo, odchylka 
        nove_souradnice.append(bod.souradnice[cislo] + sumim)

    return Bod(nove_souradnice, klaster = klas)



# Tvorba Klastrů

def vytvor_body( pocet_trid = 5, dimenze = 2, dana_centra = None):

    if dana_centra == None:
        dana_centra = []
        for x in range (pocet_trid):
            dana_centra.append(generuj_nahodny_bod(dim = dimenze))
    
    pocet_bodu_po_tridach = dict()
    for x in range (pocet_trid):
        pocet_bodu_po_tridach[x] = rn.randint(50, 150)

    komplet_body =[]

    for x in range (pocet_trid):
        while pocet_bodu_po_tridach[x] != 0:
            komplet_body.append(zasum_bod(dana_centra[x], klas = x))
            pocet_bodu_po_tridach[x] -= 1

    pouzite_tridy = []
    for x in range(len(dana_centra)):
        pouzite_tridy.append(Trida(prvky=[b for b in komplet_body if b.klaster == x], bod =  dana_centra[x], jmeno= x))

    return komplet_body, pouzite_tridy




def kontrolni_matice(seznam_trid):                                #Vytvori chybovou matici --> orientace urcena faktem, ze vsechny body zarazene do jedne tridy jsou v radku
    matice = np.zeros((len(seznam_trid), len(seznam_trid)))

    for t in seznam_trid:
        for p in t.prvky:
            matice[t.jmeno][p.klaster] +=1

    return matice






rn.seed(6)                                                    #Pevne seminko, aby beh sel zopakovat a sedela diskuse na konci
np.random.seed(6)

seznam_bodu, _ = vytvor_body()                                #Ulozime vsechny pouzivane body do seznamu
rozsah = rozsah_dat(seznam_bodu)
seznam_trid = k_prumer(5, rozsah, seznam_bodu )


#Vzorovy beh
seznam_bodu, seznam_trid=vytvor_body()


rozsah = rozsah_dat(seznam_bodu)
vlastni_vysledek = k_prumer (5, rozsah, seznam_bodu)
vlastni_vysledek_2 = k_prumer (5, rozsah, seznam_bodu)           #Stejna data, jine nahodne pocatecni stredy
vlastni_vysledek_4 = k_prumer (4, rozsah, seznam_bodu)           #Jiny pocet trid
kontrola_knihovnou = knihovni_reseni(seznam_bodu)
dendrogram = sestav_dendogram(seznam_bodu)
vysledek_dendrogramu = rozrizni_dendrogram(dendrogram, 5)

plotuj(seznam_bodu, seznam_trid, [0,1], "Vstupni data")
plotuj(seznam_bodu, vlastni_vysledek, [0,1], "Vlastni k-means, k = 5")
print (kontrolni_matice(vlastni_vysledek))
plotuj(seznam_bodu, vlastni_vysledek_2, [0,1], "Vlastni k-means, k = 5, jine pocatecni stredy")
print (kontrolni_matice(vlastni_vysledek_2))
plotuj(seznam_bodu, vlastni_vysledek_4, [0,1], "Vlastni k-means, k = 4")
plotuj(seznam_bodu, kontrola_knihovnou, [0,1], "Knihovni k-means++, k = 5")
print (kontrolni_matice(kontrola_knihovnou))
plotuj_dendrogram(dendrogram, vysledek_dendrogramu)
plotuj(seznam_bodu, vysledek_dendrogramu, [0,1], "Tridy z dendrogramu")
print (kontrolni_matice(vysledek_dendrogramu))
print ("Odhad poctu trid z dendrogramu:", odhadni_pocet_trid(dendrogram))
LAB07 - SIMILARITATE COSINUS INTRE DESCRIERILE PRODUSELOR TESCO
============================================================

SCOP SI DATE
Calculul similaritatii textuale dintre item-uri, folosind TF-IDF si cosine
similarity. Datasetul tesco_sample.json, furnizat pentru laborator, contine
266 de produse cu campul description in HTML. Se compara numai descrierile;
numele si SKU-ul servesc pentru identificarea produselor.
Datasetul original este inclus in data/ pentru reproducerea rezultatelor.
Nu s-au colectat date noi de pe Tesco si nu se revendica o licenta asupra lor.

RULARE
Python 3.9 sau mai nou; fara biblioteci externe.
Din folderul lab07:

    python3 similarity.py
    python3 -m unittest -v

Pe Windows se poate utiliza python in loc de python3.
Optiuni suplimentare:
    python3 similarity.py --input data/tesco_sample.json --output results --top 20

METODA
Fluxul tutorialului este adaptat de la fisiere cu articole la descrierile
dintr-un JSON: incarcare -> preprocesare -> TF-IDF -> cosine similarity.
In locul apelurilor scikit-learn, formulele sunt implementate explicit cu
biblioteca standard Python, pentru a putea urmari fiecare pas fara instalari.

Preprocesare: eliminare tag-uri HTML si continut script/style; decodare
entitati HTML; litere mici; pastrare cuvinte englezesti de minimum doua litere;
eliminare numere, punctuatie si o lista de stopwords englezesti. Lista exacta
este in similarity.py. Nu se aplica lematizare.

    TF(t,d) = numarul aparitiilor termenului t in descrierea d
    IDF(t) = ln((1 + N) / (1 + df(t))) + 1
    TF-IDF(t,d) = TF(t,d) * IDF(t)

N este numarul descrierilor, iar df(t) numarul descrierilor care contin t.
Vectorii sunt normalizati L2 si stocati ca dictionare rare.

    cosine(A,B) = suma(A[t] * B[t]) / (norma(A) * norma(B))

Scorurile pentru vectorii TF-IDF nenegativi sunt in [0,1]. Valoarea 1 indica
aceeasi directie a vectorilor, iar 0 lipsa termenilor comuni. Pentru vectori
nuli, similaritatea este definita ca 0, inclusiv pe diagonala. Acest dataset
nu produce vectori nuli. Matricea este simetrica.

REZULTATE
    Produse: 266
    Vocabular: 3730 termeni
    Matrice: 266 x 266
    Perechi distincte fara diagonala: 35245
    Vectori nuli: 0

Fisierele din results/ sunt incluse si se regenereaza la fiecare rulare:
  similarity_matrix.csv - matricea completa, scoruri cu 8 zecimale;
  products_cleaned.json - nume, SKU si descrieri fara HTML;
  top_pairs.json - primele 10 perechi distincte, ordonate dupa scor;
  summary.json - statisticile rularii.

Indicii sunt pozitiile din dataset, numerotate de la 0. Prima linie si prima
coloana din CSV sunt etichete. Pentru acest dataset, diagonala este 1.
Perechile (i,j) si (j,i) apar o singura data in top.

EXEMPLU DE DOUA PRODUSE ASEMANATOARE
    [211] Tesco 5W40 Fully Synthetic Oil 2L
    [214] Tesco 5W30 F. Synthetic Oil Bmw/Vx/Mb 2L
    Cosine similarity: 0.97370080 (aproximativ 0.973701)

Ambele sunt uleiuri de motor complet sintetice, la 2 litri. Descrierile
contin termeni comuni precum ash, emissions, engines, petrol si diesel si
aceleasi afirmatii privind reducerea emisiilor si a depunerilor. Perechea
este relevanta ca recomandare bazata pe continut: aceeasi categorie si
utilizare generala. Clasele de vascozitate din denumiri difera; similaritatea
textuala nu demonstreaza ca produsele sunt interschimbabile intr-un motor.
Scorul se verifica in CSV la intersectia randului 211 cu coloana 214.

LIMITE
TF-IDF compara cuvinte, fara a intelege sinonimele, sensul sau compatibilitatea
produselor. Scorul nu este o probabilitate si nu are un prag universal.
Normalizarea reduce influenta lungimii, dar continutul adaugat schimba scorul.
Eliminarea numerelor pierde diferente de dimensiune, cantitate sau varsta.
Textele generice, adresele si instructiunile repetitive pot creste scorul.

De exemplu, [24] Henri Wintermans Corona Sumatra Single si [35] Leobancroft
Kids 24 Pack Mini Band Pastel au ambele descrierea curatata "Information".
Primesc scorul 1 desi produsele nu sunt similare. De aceea, perechea discutata
mai sus a fost aleasa prin inspectarea descrierilor si categoriei, nu doar
dupa primul rezultat din top. O extensie ar fi filtrarea descrierilor foarte
scurte si a sectiunilor generice. Aici se pastreaza toate produsele initiale.
Matricea necesita O(N^2) comparatii si memorie O(N^2). Pentru cataloage mari
ar fi preferabila cautarea vecinilor top-k fara matricea completa.

TESTE
Sase teste verifica exemplul din curs (0.75), formula TF-IDF pe un corpus mic,
curatarea HTML, tokenizarea, texte identice, texte fara termeni comuni,
simetria matricei, vectori nuli si vocabular gol.

REFERINTE
  2026_11_24-Cosine_Similarity.pdf - Gabriel Gutu-Robu, Laborator 05,
  24.11.2026. Numele folderului lab07 urmeaza organizarea repository-ului.
  medium-document_similarity.pdf - Sandani Fernando, Document Similarity
  Using Cosine Similarity (2022), tutorialul furnizat pentru laborator.
  tesco_sample.json - datasetul furnizat pentru laborator.

PREDARE
Fisierul repository_link.txt contine link-ul repository-ului GitHub si este
fisierul .txt care trebuie incarcat pe platforma laboratorului, conform
enuntului curent. Codul, datele, rezultatele si acest README sunt in lab07/.

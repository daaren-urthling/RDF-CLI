# Conversazione completa: RDF/OWL per la struttura documentale di Mago

## Utente
in RDF come definisco un predicato nell'ontologia?

## Copilot
In RDF, un **predicato** è una **risorsa identificata da un URI/IRI** che rappresenta la relazione tra soggetto e oggetto di una tripla:

`Soggetto → Predicato → Oggetto`

Però c’è una distinzione importante: **RDF ti permette di usare un predicato; RDFS/OWL ti permettono di descrivere formalmente cosa significa quel predicato**.

### Esempio semplice

Supponiamo di voler rappresentare:

> Andrea lavoraPer Zucchetti

In Turtle:

```turtle
@prefix ex: <http://example.org/> .

ex:Andrea ex:lavoraPer ex:Zucchetti .
```

Qui:

- `ex:Andrea` = soggetto
- `ex:lavoraPer` = **predicato**
- `ex:Zucchetti` = oggetto

Formalmente, in RDF il predicato è quindi l'IRI:

```text
http://example.org/lavoraPer
```

### Se vuoi definirlo nell'ontologia

Con RDF Schema puoi dichiararlo come proprietà:

```turtle
ex:lavoraPer
    a rdf:Property ;
    rdfs:domain ex:Persona ;
    rdfs:range ex:Azienda .
```

Stai dicendo:

- `lavoraPer` è una proprietà
- il soggetto della proprietà è una `Persona`
- l'oggetto è una `Azienda`

Quindi:

```turtle
ex:Andrea ex:lavoraPer ex:Zucchetti .
```

permette a un reasoner RDFS di inferire:

```turtle
ex:Andrea a ex:Persona .
ex:Zucchetti a ex:Azienda .
```

### In OWL

Se stai costruendo una vera ontologia OWL, normalmente distingui due tipi principali di proprietà.

Relazione tra due entità:

```turtle
ex:lavoraPer
    a owl:ObjectProperty ;
    rdfs:domain ex:Persona ;
    rdfs:range ex:Azienda .
```

Esempio:

```text
Andrea ──lavoraPer──> Zucchetti
```

Se invece la proprietà punta a un valore:

```turtle
ex:haEta
    a owl:DatatypeProperty ;
    rdfs:domain ex:Persona ;
    rdfs:range xsd:integer .
```

e quindi:

```turtle
ex:Andrea ex:haEta 45 .
```

Concettualmente:

```text
                    ┌─ lavoraPer ─→ Azienda
Persona ────────────┤
                    └─ haEta ─────→ integer
```

### La cosa importante

Nel modello RDF, **il predicato della tripla corrisponde normalmente a una proprietà dell'ontologia**.

Quindi, pensando a un'ontologia:

| Concetto | RDF/OWL |
|---|---|
| Persona | `owl:Class` |
| Azienda | `owl:Class` |
| lavoraPer | `owl:ObjectProperty` |
| haEta | `owl:DatatypeProperty` |
| Andrea | individuo |
| Zucchetti | individuo |

Per esempio, una piccola ontologia completa potrebbe essere:

```turtle
@prefix ex: <http://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ex:Persona a owl:Class .
ex:Azienda a owl:Class .

ex:lavoraPer
    a owl:ObjectProperty ;
    rdfs:domain ex:Persona ;
    rdfs:range ex:Azienda .

ex:Andrea ex:lavoraPer ex:Zucchetti .
```

Quindi, rispetto alla tua domanda precedente su **OWL**, il modo più utile di pensarla è:

**RDF definisce le triple → RDFS/OWL danno semantica ai predicati usati nelle triple.**

---

## Utente
come definirei in un esempio pratico che il BO Contacts è un "master" ed è collegato a degli "slaves" ContactPeople, ContactBranches e ContactNotes?

## Copilot
Sì. In RDF/OWL io eviterei di modellare direttamente i concetti tecnici di `"master"` e `"slave"` come semplici etichette. Modellerei invece **la relazione semantica tra i Business Object**.

Nel tuo caso potresti dire:

- `Contacts` è un `BusinessObject`
- `ContactPeople`, `ContactBranches`, `ContactNotes` sono `BusinessObject`
- esiste una proprietà `hasChildBusinessObject`
- eventualmente la relazione inversa è `isChildBusinessObjectOf`

### Esempio OWL/Turtle

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# Classe
mago:BusinessObject a owl:Class .

# Proprietà
mago:hasChildBusinessObject
    a owl:ObjectProperty ;
    rdfs:domain mago:BusinessObject ;
    rdfs:range mago:BusinessObject ;
    owl:inverseOf mago:isChildBusinessObjectOf .

mago:isChildBusinessObjectOf
    a owl:ObjectProperty ;
    rdfs:domain mago:BusinessObject ;
    rdfs:range mago:BusinessObject .

# I Business Object
mago:Contacts a mago:BusinessObject .
mago:ContactPeople a mago:BusinessObject .
mago:ContactBranches a mago:BusinessObject .
mago:ContactNotes a mago:BusinessObject .

# Relazioni
mago:Contacts mago:hasChildBusinessObject mago:ContactPeople .
mago:Contacts mago:hasChildBusinessObject mago:ContactBranches .
mago:Contacts mago:hasChildBusinessObject mago:ContactNotes .
```

Concettualmente hai:

```text
Contacts
   │
   │ hasChildBusinessObject
   ├──────────→ ContactPeople
   ├──────────→ ContactBranches
   └──────────→ ContactNotes
```

Queste ultime tre sono precisamente le triple RDF:

```text
Contacts → hasChildBusinessObject → ContactPeople
Contacts → hasChildBusinessObject → ContactBranches
Contacts → hasChildBusinessObject → ContactNotes
```

### Ma c'è una scelta ontologica importante

Se nel dominio Mago `"Master"` e `"Slave"` sono **concetti ufficiali dell'architettura dei BO**, allora li modellerei esplicitamente.

Per esempio:

```turtle
mago:MasterBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .

mago:SlaveBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .
```

E quindi:

```turtle
mago:Contacts a mago:MasterBusinessObject .

mago:ContactPeople a mago:SlaveBusinessObject .
mago:ContactBranches a mago:SlaveBusinessObject .
mago:ContactNotes a mago:SlaveBusinessObject .

mago:Contacts mago:hasSlave mago:ContactPeople .
mago:Contacts mago:hasSlave mago:ContactBranches .
mago:Contacts mago:hasSlave mago:ContactNotes .
```

con:

```turtle
mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:MasterBusinessObject ;
    rdfs:range mago:SlaveBusinessObject ;
    owl:inverseOf mago:hasMaster .
```

Questa seconda versione mi sembra **più adatta al tuo caso**, se stai costruendo un'ontologia che descrive la struttura applicativa di Mago.

## Attenzione però a un aspetto

`ContactPeople` potrebbe non essere realmente "uno slave", ma **un tipo di Business Object che svolge il ruolo di slave rispetto a Contacts**.

La differenza è importante.

Potresti avere in futuro:

```text
A → hasSlave → B
C → hasSlave → B
```

In quel caso B non è intrinsecamente uno `SlaveBusinessObject`: è slave **nella relazione con A o C**.

Per questo, personalmente partirei con un'ontologia più neutra:

```turtle
mago:Contacts
    mago:hasChild mago:ContactPeople ,
                  mago:ContactBranches ,
                  mago:ContactNotes .
```

e definirei:

```turtle
mago:hasChild
    a owl:ObjectProperty ;
    rdfs:domain mago:BusinessObject ;
    rdfs:range mago:BusinessObject ;
    owl:inverseOf mago:hasParent .
```

Così l'ontologia esprime la **struttura**, senza trasformare prematuramente "master/slave" in tipi ontologici.

Se il tuo obiettivo è costruire una sorta di **knowledge graph della struttura di Mago interrogabile poi da un LLM/GraphRAG**, questa distinzione diventa particolarmente importante.

---

## Utente
COntactPeolpe è solo slave di contact

## Copilot
Esatto. In questo caso il modello più esplicito va benissimo: **ContactPeople può essere definito proprio come `SlaveBusinessObject`**, perché nel tuo dominio quel ruolo è strutturale e non contestuale.

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# Classi

mago:BusinessObject a owl:Class .

mago:MasterBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .

mago:SlaveBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .


# Relazione Master -> Slave

mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:MasterBusinessObject ;
    rdfs:range mago:SlaveBusinessObject ;
    owl:inverseOf mago:hasMaster .

mago:hasMaster
    a owl:ObjectProperty ;
    rdfs:domain mago:SlaveBusinessObject ;
    rdfs:range mago:MasterBusinessObject .


# Business Object

mago:Contacts
    a mago:MasterBusinessObject .

mago:ContactPeople
    a mago:SlaveBusinessObject .

mago:ContactBranches
    a mago:SlaveBusinessObject .

mago:ContactNotes
    a mago:SlaveBusinessObject .


# Struttura

mago:Contacts
    mago:hasSlave mago:ContactPeople ,
                  mago:ContactBranches ,
                  mago:ContactNotes .
```

Hai quindi semanticamente:

```text
Contacts
   │
   ├── hasSlave → ContactPeople
   ├── hasSlave → ContactBranches
   └── hasSlave → ContactNotes
```

E grazie a:

```turtle
owl:inverseOf mago:hasMaster
```

un reasoner OWL può anche ricavare automaticamente:

```turtle
mago:ContactPeople mago:hasMaster mago:Contacts .
mago:ContactBranches mago:hasMaster mago:Contacts .
mago:ContactNotes mago:hasMaster mago:Contacts .
```

### Se ContactPeople può avere un solo master

Qui puoi rendere l'ontologia ancora più precisa. Se **ogni Slave BO appartiene esattamente a un Master BO**, puoi definire:

```turtle
mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:SlaveBusinessObject ;
    rdfs:range mago:MasterBusinessObject .
```

`owl:FunctionalProperty` significa sostanzialmente:

> per ogni `SlaveBusinessObject` può esistere al massimo un valore di `hasMaster`.

Quindi:

```text
ContactPeople ──hasMaster──> Contacts
```

ma non:

```text
ContactPeople ──hasMaster──> Contacts
              └─hasMaster──> Customers
```

almeno non interpretandoli come due entità distinte.

Nel tuo caso, **se la relazione master/slave è una caratteristica strutturale dei BO di Mago**, sceglierei proprio questo modello. Ti permette poi di fare query SPARQL molto naturali, ad esempio: "dammi tutti gli slave del BO Contacts".

---

## Utente
Definisci l’ontologia completa con Contact come unico master

## Copilot
Sì. Partendo esattamente dal modello che hai descritto, farei un’ontologia in cui **Contact è l’unico Master Business Object** e gli altri tre sono Slave, ciascuno con un solo master.

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .

# ============================================================
# ONTOLOGY
# ============================================================

<https://mago.example.org/ontology>
    a owl:Ontology .


# ============================================================
# CLASSES
# ============================================================

mago:BusinessObject
    a owl:Class ;
    rdfs:label "Business Object" .

mago:MasterBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject ;
    rdfs:label "Master Business Object" .

mago:SlaveBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject ;
    rdfs:label "Slave Business Object" .


# Master e Slave sono categorie distinte

mago:MasterBusinessObject
    owl:disjointWith mago:SlaveBusinessObject .


# ============================================================
# OBJECT PROPERTIES
# ============================================================

mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:label "has slave" ;
    rdfs:domain mago:MasterBusinessObject ;
    rdfs:range mago:SlaveBusinessObject ;
    owl:inverseOf mago:hasMaster .


mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:label "has master" ;
    rdfs:domain mago:SlaveBusinessObject ;
    rdfs:range mago:MasterBusinessObject ;
    owl:inverseOf mago:hasSlave .


# ============================================================
# BUSINESS OBJECTS
# ============================================================

mago:Contact
    a mago:MasterBusinessObject ;
    rdfs:label "Contact" .


mago:ContactPeople
    a mago:SlaveBusinessObject ;
    rdfs:label "Contact People" ;
    mago:hasMaster mago:Contact .


mago:ContactBranches
    a mago:SlaveBusinessObject ;
    rdfs:label "Contact Branches" ;
    mago:hasMaster mago:Contact .


mago:ContactNotes
    a mago:SlaveBusinessObject ;
    rdfs:label "Contact Notes" ;
    mago:hasMaster mago:Contact .


# ============================================================
# MASTER -> SLAVE RELATIONSHIPS
# ============================================================

mago:Contact
    mago:hasSlave mago:ContactPeople ,
                  mago:ContactBranches ,
                  mago:ContactNotes .
```

## Cosa stai esprimendo

La parte fondamentale dell'ontologia è questa:

```text
                 hasSlave
Contact ─────────────────────→ ContactPeople
   │
   ├─────────────────────────→ ContactBranches
   │
   └─────────────────────────→ ContactNotes
```

e nella direzione opposta:

```text
ContactPeople   ──hasMaster──→ Contact
ContactBranches ──hasMaster──→ Contact
ContactNotes    ──hasMaster──→ Contact
```

La cosa interessante è che **non sarebbe necessario dichiarare entrambe le direzioni**.

Avendo definito:

```turtle
owl:inverseOf mago:hasMaster
```

potresti limitarti a scrivere:

```turtle
mago:Contact
    mago:hasSlave mago:ContactPeople ,
                  mago:ContactBranches ,
                  mago:ContactNotes .
```

e un reasoner OWL potrebbe inferire:

```turtle
mago:ContactPeople
    mago:hasMaster mago:Contact .

mago:ContactBranches
    mago:hasMaster mago:Contact .

mago:ContactNotes
    mago:hasMaster mago:Contact .
```

## Perché `hasMaster` è FunctionalProperty

Ho aggiunto:

```turtle
mago:hasMaster
    a owl:FunctionalProperty .
```

perché hai specificato che, per esempio, `ContactPeople` è **solo slave di Contact**.

Significa:

> Un determinato SlaveBusinessObject può avere al massimo un `hasMaster`.

Quindi il modello ammette:

```text
ContactPeople → hasMaster → Contact
```

ma non due master distinti:

```text
                  ┌→ Contact
ContactPeople ────┤
                  └→ Customer
```

### Un'ulteriore precisazione

Se vuoi dire qualcosa di ancora più forte, cioè:

> ogni SlaveBusinessObject deve avere esattamente un MasterBusinessObject

allora aggiungerei una restrizione OWL:

```turtle
mago:SlaveBusinessObject
    rdfs:subClassOf [
        a owl:Restriction ;
        owl:onProperty mago:hasMaster ;
        owl:qualifiedCardinality "1"^^<http://www.w3.org/2001/XMLSchema#nonNegativeInteger> ;
        owl:onClass mago:MasterBusinessObject
    ] .
```

A quel punto semanticamente l'ontologia stabilisce:

**SlaveBusinessObject → ha esattamente 1 MasterBusinessObject.**

Questa, secondo me, è la versione più corretta se stiamo cercando di rappresentare formalmente l'architettura dei BO di Mago e successivamente renderla interrogabile tramite SPARQL, knowledge graph o RAG/GraphRAG.

---

## Utente
aggiungiamo il caso in cui un master oltre a degli slave può avere anche degli slavebuffered (relazione 1-n)

## Copilot
Sì. In questo caso estenderei il modello distinguendo **due tipi di relazione master-detail**:

- `hasSlave`: relazione normale master → slave
- `hasBufferedSlave`: relazione master → slave buffered, con cardinalità **1:N**
- entrambi rimangono `BusinessObject`
- uno `BufferedSlaveBusinessObject` ha un solo master

Per esempio, ipotizziamo che `Contact` abbia `ContactPeople`, `ContactBranches` e `ContactNotes` come slave normali e `ContactReferences` come slave buffered.

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .


# ============================================================
# ONTOLOGY
# ============================================================

<https://mago.example.org/ontology>
    a owl:Ontology .


# ============================================================
# CLASSES
# ============================================================

mago:BusinessObject
    a owl:Class .


mago:MasterBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .


mago:SlaveBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .


mago:BufferedSlaveBusinessObject
    a owl:Class ;
    rdfs:subClassOf mago:BusinessObject .


# Le tre tipologie sono distinte

mago:MasterBusinessObject
    owl:disjointWith
        mago:SlaveBusinessObject ,
        mago:BufferedSlaveBusinessObject .

mago:SlaveBusinessObject
    owl:disjointWith mago:BufferedSlaveBusinessObject .


# ============================================================
# NORMAL SLAVE RELATIONSHIP
# ============================================================

mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:MasterBusinessObject ;
    rdfs:range mago:SlaveBusinessObject ;
    owl:inverseOf mago:hasMaster .


mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:SlaveBusinessObject ;
    rdfs:range mago:MasterBusinessObject .


# Ogni slave ha esattamente un master

mago:SlaveBusinessObject
    rdfs:subClassOf [
        a owl:Restriction ;
        owl:onProperty mago:hasMaster ;
        owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ;
        owl:onClass mago:MasterBusinessObject
    ] .


# ============================================================
# BUFFERED SLAVE RELATIONSHIP
# ============================================================

mago:hasBufferedSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:MasterBusinessObject ;
    rdfs:range mago:BufferedSlaveBusinessObject ;
    owl:inverseOf mago:hasBufferedMaster .


mago:hasBufferedMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:BufferedSlaveBusinessObject ;
    rdfs:range mago:MasterBusinessObject .


# Ogni buffered slave ha esattamente un master

mago:BufferedSlaveBusinessObject
    rdfs:subClassOf [
        a owl:Restriction ;
        owl:onProperty mago:hasBufferedMaster ;
        owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ;
        owl:onClass mago:MasterBusinessObject
    ] .


# ============================================================
# BUSINESS OBJECTS
# ============================================================

mago:Contact
    a mago:MasterBusinessObject .


# Normal slaves

mago:ContactPeople
    a mago:SlaveBusinessObject ;
    mago:hasMaster mago:Contact .

mago:ContactBranches
    a mago:SlaveBusinessObject ;
    mago:hasMaster mago:Contact .

mago:ContactNotes
    a mago:SlaveBusinessObject ;
    mago:hasMaster mago:Contact .


# Buffered slave

mago:ContactReferences
    a mago:BufferedSlaveBusinessObject ;
    mago:hasBufferedMaster mago:Contact .


# ============================================================
# MASTER RELATIONSHIPS
# ============================================================

mago:Contact
    mago:hasSlave
        mago:ContactPeople ,
        mago:ContactBranches ,
        mago:ContactNotes ;

    mago:hasBufferedSlave
        mago:ContactReferences .
```

### La struttura risultante

Avresti concettualmente:

```text
Contact
   │
   ├── hasSlave ─────────────→ ContactPeople
   ├── hasSlave ─────────────→ ContactBranches
   ├── hasSlave ─────────────→ ContactNotes
   │
   └── hasBufferedSlave ─────→ ContactReferences
```

La relazione inversa di quest'ultima è:

```text
ContactReferences ──hasBufferedMaster──→ Contact
```

### Dove rappresentiamo l'1:N?

Qui farei una precisazione importante.

La proprietà:

```turtle
mago:hasBufferedSlave
```

**è già multivalore per natura**. In OWL, una `ObjectProperty` può avere più valori finché non la dichiari `FunctionalProperty`.

Quindi è perfettamente valido:

```turtle
mago:Contact
    mago:hasBufferedSlave
        mago:ContactReferences ,
        mago:ContactActivities ,
        mago:ContactAttachments .
```

mentre abbiamo dichiarato:

```turtle
mago:hasBufferedMaster
    a owl:FunctionalProperty .
```

Di conseguenza la relazione è:

**Master 1 ← N BufferedSlave**

ovvero:

```text
                         ContactReferences
                       /
Contact ─────────────── ContactActivities
                       \
                         ContactAttachments
```

Ciascuno dei tre ha **un solo master**, mentre `Contact` può avere **N Buffered Slave**.

Un punto che terrei distinto nell'ontologia, però, è se "1:N" descrive **il rapporto tra i tipi di BO** oppure le **istanze/record contenute nei BO**. Per esempio, "un record Contact può avere N righe ContactReferences" è semanticamente diverso da "il BO Contact ha come slave buffered il BO ContactReferences". Se il tuo obiettivo finale è descrivere Mago abbastanza bene da farlo comprendere a un LLM, modellerei anche questa distinzione.

---

## Utente
È possibile chiamare anche "mago:hasBufferedMaster" di mago:BufferedSlaveBusinessObject come "mago:hasMaster"?

## Copilot
Sì, ed è probabilmente **più pulito**. Se sia gli slave normali sia i `BufferedSlaveBusinessObject` hanno semanticamente un unico master, puoi usare la stessa proprietà `mago:hasMaster`.

La definirei così:

```turtle
mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain [
        a owl:Class ;
        owl:unionOf (
            mago:SlaveBusinessObject
            mago:BufferedSlaveBusinessObject
        )
    ] ;
    rdfs:range mago:MasterBusinessObject ;
    owl:inverseOf mago:hasChild .
```

Però c'è un problema: se vuoi mantenere **due relazioni inverse differenti**:

```text
hasSlave
hasBufferedSlave
```

non conviene dichiarare semplicemente entrambe come inverse della stessa `hasMaster`, perché finiresti per rendere semanticamente equivalenti le due relazioni.

### Modello che ti consiglio

Mantieni:

```turtle
mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:range mago:MasterBusinessObject .
```

e usalo sui due tipi:

```turtle
mago:ContactPeople
    a mago:SlaveBusinessObject ;
    mago:hasMaster mago:Contact .

mago:ContactReferences
    a mago:BufferedSlaveBusinessObject ;
    mago:hasMaster mago:Contact .
```

Dal lato master continui invece a distinguere:

```turtle
mago:Contact
    mago:hasSlave mago:ContactPeople ;
    mago:hasBufferedSlave mago:ContactReferences .
```

Quindi il knowledge graph è molto naturale:

```text
Contact
  │
  ├── hasSlave ──────────→ ContactPeople
  │
  └── hasBufferedSlave ──→ ContactReferences

ContactPeople
  └── hasMaster ─────────→ Contact

ContactReferences
  └── hasMaster ─────────→ Contact
```

In altre parole, **`hasMaster` descrive chi è il parent**, mentre `hasSlave` / `hasBufferedSlave` descrivono anche **il tipo di relazione**.

Questa separazione nel tuo caso è particolarmente utile, perché una query come:

```sparql
?bo mago:hasMaster mago:Contact .
```

restituisce genericamente **tutti i BO dipendenti da Contact**, mentre:

```sparql
mago:Contact mago:hasBufferedSlave ?bo .
```

restituisce **solo i buffered slave**.

È il modello che sceglierei per l'ontologia Mago.

---

## Utente
proviamo un approccio diverso.
In Mago ci sono i documenti, come Contact: si tratta di un oggetto composto di più parti, un Master e più Slave (relazione 1:1 con il Master) o SlaveBuffered (relazione 1:n con il Master).
Contact ha gli SlaveBuffered ContactPeople, ContactBranches e ContactNotes. Master, Slave e SlaveBuffered hanno ciascuno una tabella di DBMS e sono legati da relazione di foreign key.
Descrivi con RDF la struttura

## Copilot
Sì. Con questa descrizione cambierei il modello precedente: **Contact non è il Master**, ma è il **Document** che aggrega una parte Master e più parti Slave/SlaveBuffered. Questa distinzione rappresenta molto meglio la struttura applicativa che hai descritto.

## 1. Modello concettuale

Per prima cosa definirei:

- `Document`: documento Mago composto da più parti
- `DocumentPart`: parte di un documento
- `Master`: parte principale
- `Slave`: parte collegata 1:1 al Master
- `SlaveBuffered`: parte collegata 1:N al Master
- `DatabaseTable`: tabella DBMS associata alla parte
- `hasMaster`: collega il Document al suo Master
- `hasSlave`: collega il Master agli Slave
- `hasBufferedSlave`: collega il Master agli SlaveBuffered
- `hasTable`: associa ogni parte alla propria tabella
- `hasForeignKeyTo`: rappresenta la relazione FK tra le tabelle

In Turtle:

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .


# ============================================================
# CLASSES
# ============================================================

mago:Document
    a owl:Class .

mago:DocumentPart
    a owl:Class .

mago:Master
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:Slave
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:SlaveBuffered
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:DatabaseTable
    a owl:Class .
```

## 2. Relazioni strutturali

Il documento possiede un Master:

```turtle
mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:Master .
```

Il Master può avere Slave:

```turtle
mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:Master ;
    rdfs:range mago:Slave .
```

e SlaveBuffered:

```turtle
mago:hasBufferedSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:Master ;
    rdfs:range mago:SlaveBuffered .
```

Nota importante: non rendiamo `hasBufferedSlave` funzionale perché il Master può averne diversi.

## 3. Relazione con le tabelle

Ogni parte corrisponde a una tabella DBMS:

```turtle
mago:hasTable
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range mago:DatabaseTable .
```

Definiamo anche la relazione FK:

```turtle
mago:hasForeignKeyTo
    a owl:ObjectProperty ;
    rdfs:domain mago:DatabaseTable ;
    rdfs:range mago:DatabaseTable .
```

Qui ho deliberatamente messo la foreign key **tra le tabelle**, non tra Master e Slave, perché la FK è un concetto del modello relazionale del DBMS.

---

# 4. Il caso concreto Contact

Ora possiamo descrivere `Contact`:

```turtle
mago:Contact
    a mago:Document ;
    mago:hasMaster mago:ContactMaster .
```

Il Master:

```turtle
mago:ContactMaster
    a mago:Master ;
    mago:hasTable mago:MATable ;
    mago:hasBufferedSlave
        mago:ContactPeople ,
        mago:ContactBranches ,
        mago:ContactNotes .
```

Gli SlaveBuffered:

```turtle
mago:ContactPeople
    a mago:SlaveBuffered ;
    mago:hasTable mago:ContactPeopleTable .

mago:ContactBranches
    a mago:SlaveBuffered ;
    mago:hasTable mago:ContactBranchesTable .

mago:ContactNotes
    a mago:SlaveBuffered ;
    mago:hasTable mago:ContactNotesTable .
```

Ho usato `MATable` solo come nome di esempio per la tabella del Master, perché non hai indicato il nome reale.

## 5. Tabelle e foreign key

Le tabelle possono quindi essere descritte separatamente:

```turtle
mago:MATable
    a mago:DatabaseTable .

mago:ContactPeopleTable
    a mago:DatabaseTable ;
    mago:hasForeignKeyTo mago:MATable .

mago:ContactBranchesTable
    a mago:DatabaseTable ;
    mago:hasForeignKeyTo mago:MATable .

mago:ContactNotesTable
    a mago:DatabaseTable ;
    mago:hasForeignKeyTo mago:MATable .
```

Abbiamo quindi due livelli distinti:

```text
Livello applicativo

Contact : Document
    │
    └── hasMaster → ContactMaster : Master
                         │
                         ├── hasBufferedSlave → ContactPeople
                         ├── hasBufferedSlave → ContactBranches
                         └── hasBufferedSlave → ContactNotes


Livello database

MasterTable
    ↑
    │ FK
    ├── ContactPeopleTable
    ├── ContactBranchesTable
    └── ContactNotesTable
```

## 6. La semantica 1:N

C'è una distinzione importante: **non interpreteri `hasBufferedSlave` come la relazione 1:N stessa**.

Questa:

```turtle
mago:ContactMaster
    mago:hasBufferedSlave mago:ContactPeople .
```

dice:

> La struttura del documento Contact contiene una parte di tipo SlaveBuffered chiamata ContactPeople.

Il fatto che sia `SlaveBuffered` stabilisce invece che **a livello delle istanze/record** la relazione con il Master è 1:N.

Per rendere esplicita anche questa informazione nell'ontologia, possiamo introdurre:

```turtle
mago:relationshipCardinality
    a owl:DatatypeProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range xsd:string .
```

e scrivere:

```turtle
mago:ContactPeople
    a mago:SlaveBuffered ;
    mago:relationshipCardinality "1:N" ;
    mago:hasTable mago:ContactPeopleTable .
```

Personalmente, però, **non userei la stringa `"1:N"`**. Modellerei il concetto direttamente nell'ontologia:

```turtle
mago:OneToOneRelationship a owl:Class .
mago:OneToManyRelationship a owl:Class .
```

oppure, ancora meglio, lascerei che la distinzione derivi direttamente dal tipo:

```text
Slave          → semantica 1:1
SlaveBuffered  → semantica 1:N
```

Questo rende il modello molto semplice da interrogare.

Ad esempio:

```sparql
SELECT ?part
WHERE {
    mago:Contact mago:hasMaster ?master .
    ?master mago:hasBufferedSlave ?part .
}
```

restituirebbe:

```text
ContactPeople
ContactBranches
ContactNotes
```

Questa struttura secondo me è una base molto più solida anche per procedere successivamente con **campi delle tabelle, primary key, foreign key, tipi dei campi e relazioni tra BO**, perché tiene nettamente separati il **modello applicativo di Mago** e il **modello fisico del database**.

---

## Utente
in alternativa, possiamo formalizzare che esistono Master e Slave, e che alcuni di questi sono 1:1 (Slave) ed altri 1:n (SlaveBuffered)

## Copilot
Sì. Anzi, questo modello mi sembra **più elegante**, perché `SlaveBuffered` non è concettualmente qualcosa di diverso da uno `Slave`: è uno **Slave con cardinalità 1:N rispetto al Master**.

La gerarchia diventerebbe:

```text
DocumentPart
 ├── Master
 └── Slave
      └── SlaveBuffered
```

Quindi:

- `Master` = parte principale
- `Slave` = parte dipendente con relazione 1:1
- `SlaveBuffered` = specializzazione di `Slave` con relazione 1:N

### Ontologia

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .


# ============================================================
# CLASSES
# ============================================================

mago:Document
    a owl:Class .

mago:DocumentPart
    a owl:Class .


mago:Master
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .


mago:Slave
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .


mago:SlaveBuffered
    a owl:Class ;
    rdfs:subClassOf mago:Slave .


mago:DatabaseTable
    a owl:Class .
```

La parte importante è:

```turtle
mago:SlaveBuffered
    rdfs:subClassOf mago:Slave .
```

Quindi ogni `SlaveBuffered` è automaticamente anche uno `Slave`.

### Struttura del documento

Possiamo ora usare una relazione generica `hasSlave`:

```turtle
mago:hasMaster
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:Master .


mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:Master ;
    rdfs:range mago:Slave .
```

A questo punto **non abbiamo più bisogno di `hasBufferedSlave`**.

Il fatto che uno slave sia 1:1 oppure 1:N è determinato dal suo tipo.

## Contact

Il documento:

```turtle
mago:Contact
    a mago:Document ;
    mago:hasMaster mago:ContactMaster .
```

Il Master:

```turtle
mago:ContactMaster
    a mago:Master ;
    mago:hasSlave
        mago:ContactPeople ,
        mago:ContactBranches ,
        mago:ContactNotes .
```

Dato che nel tuo caso sono tutti 1:N:

```turtle
mago:ContactPeople
    a mago:SlaveBuffered .

mago:ContactBranches
    a mago:SlaveBuffered .

mago:ContactNotes
    a mago:SlaveBuffered .
```

Essendo `SlaveBuffered` sottoclasse di `Slave`, il modello implica:

```text
ContactPeople
    is a SlaveBuffered
    is a Slave
    is a DocumentPart
```

### Tabelle

Aggiungiamo:

```turtle
mago:hasTable
    a owl:ObjectProperty ,
      owl:FunctionalProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range mago:DatabaseTable .
```

e quindi, usando nomi di tabella esemplificativi:

```turtle
mago:ContactMaster
    mago:hasTable mago:MA_Contact .

mago:ContactPeople
    mago:hasTable mago:MA_ContactPeople .

mago:ContactBranches
    mago:hasTable mago:MA_ContactBranches .

mago:ContactNotes
    mago:hasTable mago:MA_ContactNotes .
```

Le tabelle:

```turtle
mago:MA_Contact
    a mago:DatabaseTable .

mago:MA_ContactPeople
    a mago:DatabaseTable .

mago:MA_ContactBranches
    a mago:DatabaseTable .

mago:MA_ContactNotes
    a mago:DatabaseTable .
```

E le foreign key:

```turtle
mago:hasForeignKeyTo
    a owl:ObjectProperty ;
    rdfs:domain mago:DatabaseTable ;
    rdfs:range mago:DatabaseTable .


mago:MA_ContactPeople
    mago:hasForeignKeyTo mago:MA_Contact .

mago:MA_ContactBranches
    mago:hasForeignKeyTo mago:MA_Contact .

mago:MA_ContactNotes
    mago:hasForeignKeyTo mago:MA_Contact .
```

## Il modello risultante

Hai quindi due livelli ben distinti.

**Modello applicativo:**

```text
Contact : Document
│
└── ContactMaster : Master
    ├── Id : Field
    ├── Name : Field
    ├── TaxId : Field
    │
    ├── ContactPeople : SlaveBuffered
    │   ├── ContactId : Field
    │   ├── Line : Field
    │   ├── FirstName : Field
    │   ├── LastName : Field
    │   └── Email : Field
    │
    ├── ContactBranches : SlaveBuffered
    │   └── ...
    │
    └── ContactNotes : SlaveBuffered
        └── ...
```

Quindi io terrei chiaramente distinti **tre livelli**:

1. `Document` / `Master` / `Slave` / `SlaveBuffered`: struttura applicativa del documento Mago
2. `Field`: modello logico/applicativo dei dati
3. `DatabaseTable` / `DatabaseColumn` / foreign key: modello fisico DBMS

È una separazione che diventa molto potente quando poi vuoi interrogare il knowledge graph, ad esempio: **"in quale tabella e colonna del database viene memorizzato il campo Email di ContactPeople?"**


## Utente
se aggiungiamo dei campi sia al master che agli slave, come li definiamo_

## Copilot
Sì. A questo punto introdurrei una classe `Field`: sia `Master` sia `Slave` sono `DocumentPart`, e ogni `DocumentPart` può avere dei campi tramite `hasField`.

### 1. Modello

```turtle
mago:DocumentPart
    a owl:Class .

mago:Master
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:Slave
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:SlaveBuffered
    a owl:Class ;
    rdfs:subClassOf mago:Slave .

mago:Field
    a owl:Class .
```

Poi introduciamo:

```turtle
mago:hasField
    a owl:ObjectProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range mago:Field .
```

Il vantaggio è che non servono `MasterField`, `SlaveField`, ecc. Il campo appartiene genericamente a una parte del documento.

### 2. Esempio Contact

Supponiamo che il Master di Contact abbia:

- `Id`
- `Name`
- `TaxId`

e `ContactPeople` abbia:

- `ContactId`
- `Line`
- `FirstName`
- `LastName`
- `Email`

Possiamo scrivere:

```turtle
mago:ContactMaster
    a mago:Master ;
    mago:hasField
        mago:Contact_Id ,
        mago:Contact_Name ,
        mago:Contact_TaxId ;
    mago:hasSlave
        mago:ContactPeople ,
        mago:ContactBranches ,
        mago:ContactNotes .


mago:ContactPeople
    a mago:SlaveBuffered ;
    mago:hasField
        mago:ContactPeople_ContactId ,
        mago:ContactPeople_Line ,
        mago:ContactPeople_FirstName ,
        mago:ContactPeople_LastName ,
        mago:ContactPeople_Email .
```

### 3. Descrizione dei campi

Poi puoi dare ai campi le loro caratteristiche:

```turtle
mago:fieldName
    a owl:DatatypeProperty ;
    rdfs:domain mago:Field ;
    rdfs:range xsd:string .

mago:dataType
    a owl:DatatypeProperty ;
    rdfs:domain mago:Field ;
    rdfs:range xsd:string .

mago:nullable
    a owl:DatatypeProperty ;
    rdfs:domain mago:Field ;
    rdfs:range xsd:boolean .
```

Per esempio:

```turtle
mago:Contact_Name
    a mago:Field ;
    mago:fieldName "Name" ;
    mago:dataType "string" ;
    mago:nullable false .

mago:ContactPeople_Email
    a mago:Field ;
    mago:fieldName "Email" ;
    mago:dataType "string" ;
    mago:nullable true .
```

## 4. Campo logico vs colonna DBMS

Qui farei però un passo ulteriore, importante per l'ontologia Mago.

Non assumerei necessariamente che:

**Field = colonna del database**

Terrei separati i due concetti:

```turtle
mago:Field
    a owl:Class .

mago:DatabaseColumn
    a owl:Class .

mago:mapsToColumn
    a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:DatabaseColumn .
```

Così puoi rappresentare:

```turtle
mago:Contact_Name
    a mago:Field ;
    mago:fieldName "Name" ;
    mago:mapsToColumn mago:MA_Contact_CompanyName .

mago:MA_Contact_CompanyName
    a mago:DatabaseColumn ;
    mago:columnName "CompanyName" .
```

Questo dice:

> il campo applicativo `Name` di Contact è memorizzato nella colonna DBMS `CompanyName`.

È una distinzione utile perché in Mago potresti avere campi applicativi che non corrispondono direttamente 1:1 alle colonne fisiche.

### Struttura complessiva

A questo punto il modello diventa:

```text
Document
└── Master
    ├── Field
    ├── Field
    ├── Field
    │
    └── Slave
        ├── Field
        └── Field
```

Nel caso specifico:

```text
Contact : Document
│
└── ContactMaster : Master
    ├── Id : Field
    ├── Name : Field
    ├── TaxId : Field
    │
    ├── ContactPeople : SlaveBuffered
    │   ├── ContactId : Field
    │   ├── Line : Field
    │   ├── FirstName : Field
    │   ├── LastName : Field
    │   └── Email : Field
    │
    ├── ContactBranches : SlaveBuffered
    │   └── ...
    │
    └── ContactNotes : SlaveBuffered
        └── ...
```

Quindi io terrei chiaramente distinti **tre livelli**:

1. `Document` / `Master` / `Slave` / `SlaveBuffered`: struttura applicativa del documento Mago
2. `Field`: modello logico/applicativo dei dati
3. `DatabaseTable` / `DatabaseColumn` / foreign key: modello fisico DBMS

È una separazione che diventa molto potente quando poi vuoi interrogare il knowledge graph, ad esempio: **"in quale tabella e colonna del database viene memorizzato il campo Email di ContactPeople?"**

---

## Utente
come si possono comporre più files con pezzi di ontologia, es. uno comune con le classi di base, uno per ciascun documento, ecc.?

## Copilot
Sì. È un approccio molto naturale in OWL: puoi **suddividere l'ontologia in più file Turtle** e collegarli tramite `owl:imports`.

Per Mago adotterei una struttura modulare come questa:

```text
ontology/
│
├── mago-core.ttl
│
├── documents/
│   ├── contact.ttl
│   ├── customer.ttl
│   ├── supplier.ttl
│   └── sales-order.ttl
│
└── mago.ttl
```

## 1. `mago-core.ttl`

Contiene tutto ciò che è comune all'architettura Mago:

```turtle
@prefix mago: <https://mago.example.org/ontology#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<https://mago.example.org/ontology/core>
    a owl:Ontology .


# Classes

mago:Document
    a owl:Class .

mago:DocumentPart
    a owl:Class .

mago:Master
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:Slave
    a owl:Class ;
    rdfs:subClassOf mago:DocumentPart .

mago:SlaveBuffered
    a owl:Class ;
    rdfs:subClassOf mago:Slave .

mago:Field
    a owl:Class .

mago:DatabaseTable
    a owl:Class .

mago:DatabaseColumn
    a owl:Class .


# Properties

mago:hasMaster
    a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:Master .

mago:hasSlave
    a owl:ObjectProperty ;
    rdfs:domain mago:Master ;
    rdfs:range mago:Slave .

mago:hasField
    a owl:ObjectProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range mago:Field .

mago:hasTable
    a owl:ObjectProperty ;
    rdfs:domain mago:DocumentPart ;
    rdfs:range mago:DatabaseTable .

mago:mapsToColumn
    a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:DatabaseColumn .
```

Questo file costituisce il **vocabolario comune**.

---

## 2. `contact.ttl`

Il file specifico di Contact importa il core:

```turtle
@prefix mago:    <https://mago.example.org/ontology#> .
@prefix contact: <https://mago.example.org/ontology/contact#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .

<https://mago.example.org/ontology/contact>
    a owl:Ontology ;
    owl:imports <https://mago.example.org/ontology/core> .
```

E poi descrive Contact:

```turtle
contact:Contact
    a mago:Document ;
    mago:hasMaster contact:Master .


contact:Master
    a mago:Master ;
    mago:hasSlave
        contact:ContactPeople ,
        contact:ContactBranches ,
        contact:ContactNotes ;
    mago:hasField
        contact:Id ,
        contact:Name ,
        contact:TaxId .


contact:ContactPeople
    a mago:SlaveBuffered ;
    mago:hasField
        contact:ContactId ,
        contact:FirstName ,
        contact:LastName ,
        contact:Email .


contact:ContactBranches
    a mago:SlaveBuffered .


contact:ContactNotes
    a mago:SlaveBuffered .
```

Quindi `contact.ttl` **non ha bisogno di ridefinire** cosa siano `Master`, `Slave`, `Field`, `hasSlave`, ecc.

Li prende da:

```turtle
owl:imports <https://mago.example.org/ontology/core>
```

---

## 3. `customer.ttl`

Lo stesso principio vale per qualsiasi altro documento:

```turtle
@prefix mago:     <https://mago.example.org/ontology#> .
@prefix customer: <https://mago.example.org/ontology/customer#> .
@prefix owl:      <http://www.w3.org/2002/07/owl#> .

<https://mago.example.org/ontology/customer>
    a owl:Ontology ;
    owl:imports <https://mago.example.org/ontology/core> .


customer:Customer
    a mago:Document ;
    mago:hasMaster customer:Master .

customer:Master
    a mago:Master ;
    mago:hasSlave
        customer:Addresses ,
        customer:BankAccounts .

customer:Addresses
    a mago:SlaveBuffered .

customer:BankAccounts
    a mago:SlaveBuffered .
```

---

# 4. Ontologia principale `mago.ttl`

Puoi infine creare un'ontologia "aggregatrice":

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<https://mago.example.org/ontology>
    a owl:Ontology ;

    owl:imports
        <https://mago.example.org/ontology/core> ,
        <https://mago.example.org/ontology/contact> ,
        <https://mago.example.org/ontology/customer> ,
        <https://mago.example.org/ontology/supplier> ,
        <https://mago.example.org/ontology/sales-order> .
```

Così hai due possibilità.

Se carichi:

```text
contact.ttl
```

ottieni:

```text
core
 +
Contact
```

Se carichi:

```text
mago.ttl
```

ottieni concettualmente:

```text
                  mago.ttl
                     │
        ┌────────────┼─────────────┐
        ↓            ↓             ↓
   contact.ttl  customer.ttl  supplier.ttl
        │            │             │
        └────────────┼─────────────┘
                     ↓
                mago-core.ttl
```

## Un dettaglio importante: file ≠ URI

Da tenere ben separati questi concetti:

```text
file fisico

./documents/contact.ttl
```

e:

```text
URI dell'ontologia

https://mago.example.org/ontology/contact
```

Nel file dichiari:

```turtle
<https://mago.example.org/ontology/contact>
    a owl:Ontology .
```

L'URI identifica **l'ontologia**, non necessariamente il file fisico che la contiene.

In locale, strumenti come Protégé o RDFLib possono usare un mapping tra URI e file locale.

## Per il progetto Mago farei così

Separerei almeno:

```text
mago-core.ttl
     │
     │ Document
     │ Master
     │ Slave
     │ SlaveBuffered
     │ Field
     │ DatabaseTable
     │ DatabaseColumn
     │ hasMaster
     │ hasSlave
     │ hasField
     │ ...
     │
     ├── contact.ttl
     ├── customer.ttl
     ├── supplier.ttl
     ├── item.ttl
     ├── sales-order.ttl
     └── ...
```

E valuterei successivamente un'ulteriore separazione:

```text
mago-core.ttl          concetti applicativi Mago

mago-database.ttl      Table, Column, PK, FK, datatype...

mago-ui.ttl            Form, Dialog, Control...

mago-security.ttl      ruoli, permessi...

documents/
   contact.ttl
   customer.ttl
   ...
```

In questo modo `mago-core.ttl` rimane **piccolo, stabile e astratto**, mentre la conoscenza specifica cresce nei moduli.

Un vantaggio molto pratico per il progetto che stai costruendo è che puoi modificare o generare automaticamente `contact.ttl` senza toccare l'ontologia base. Questo rende anche molto più gestibile un futuro processo di generazione automatica dell'ontologia Mago a partire dai metadati dei Business Object.

---

## Utente
come definire i collegamenti tra documenti, es. SaleOrder che collega Customer tramite un campo del Master

## Copilot
Sì. Qui introdurrei una relazione esplicita tra un `Field` e il `Document` referenziato. In questo modo puoi dire non solo che `SaleOrder` è collegato a `Customer`, ma anche **attraverso quale campo del Master avviene il collegamento**.

## Esempio

Supponiamo:

- `SaleOrder` è un `Document`
- il suo Master è `SaleOrderMaster`
- `SaleOrderMaster` contiene il campo `Customer`
- quel campo referenzia il documento `Customer`

Nel core aggiungerei:

```turtle
mago:referencesDocument
    a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:Document .
```

Poi in `saleorder.ttl`:

```turtle
@prefix mago:      <https://mago.example.org/ontology#> .
@prefix saleorder: <https://mago.example.org/ontology/saleorder#> .
@prefix customer:  <https://mago.example.org/ontology/customer#> .
@prefix owl:       <http://www.w3.org/2002/07/owl#> .

<https://mago.example.org/ontology/saleorder>
    a owl:Ontology ;
    owl:imports
        <https://mago.example.org/ontology/core> ,
        <https://mago.example.org/ontology/customer> .


saleorder:SaleOrder
    a mago:Document ;
    mago:hasMaster saleorder:Master .


saleorder:Master
    a mago:Master ;
    mago:hasField
        saleorder:DocumentNumber ,
        saleorder:DocumentDate ,
        saleorder:Customer .


saleorder:Customer
    a mago:Field ;
    mago:referencesDocument customer:Customer .
```

Semanticamente ottieni:

```text
SaleOrder
   │
   └─ hasMaster → Master
                    │
                    ├─ hasField → DocumentNumber
                    ├─ hasField → DocumentDate
                    │
                    └─ hasField → Customer
                                      │
                                      └─ referencesDocument → Customer
                                                               Document
```

Quindi puoi sapere entrambe le cose:

```turtle
saleorder:Master
    mago:hasField saleorder:Customer .
```

e:

```turtle
saleorder:Customer
    mago:referencesDocument customer:Customer .
```

## Separerei questo dalla Foreign Key

Secondo me è importante tenere separati:

**livello applicativo**

```text
SaleOrder.Customer → Customer
```

da:

**livello DBMS**

```text
SaleOrd.Customer → MA_Customer.Customer
```

Potresti quindi avere:

```turtle
saleorder:Customer
    a mago:Field ;
    mago:referencesDocument customer:Customer ;
    mago:mapsToColumn saleorder:CustomerColumn .
```

e:

```turtle
saleorder:CustomerColumn
    a mago:DatabaseColumn ;
    mago:hasForeignKeyTo customer:CustomerKeyColumn .
```

In pratica:

```text
APPLICATION MODEL

SaleOrder
   └─ Master
       └─ Customer : Field
            └─ referencesDocument → Customer


DATABASE MODEL

SaleOrder.Customer : DatabaseColumn
       │
       └─ FK → Customer.Customer : DatabaseColumn
```

## Ancora meglio: `ReferenceField`

Dato che nell'ontologia Mago questo probabilmente è un concetto importante e ricorrente, introdurrei una specializzazione di `Field`:

```turtle
mago:ReferenceField
    a owl:Class ;
    rdfs:subClassOf mago:Field .
```

Quindi:

```turtle
saleorder:Customer
    a mago:ReferenceField ;
    mago:referencesDocument customer:Customer .
```

Questo ti permette query molto interessanti.

Per esempio, trovare **tutti i riferimenti presenti in SaleOrder**:

```sparql
SELECT ?field ?target
WHERE {
    saleorder:Master mago:hasField ?field .
    ?field a mago:ReferenceField ;
           mago:referencesDocument ?target .
}
```

Risultato:

```text
Customer → Customer
```

Oppure trovare **tutti i documenti che fanno riferimento a Customer**:

```sparql
SELECT ?document ?field
WHERE {
    ?document mago:hasMaster ?master .
    ?master mago:hasField ?field .
    ?field mago:referencesDocument customer:Customer .
}
```

Potresti ottenere:

```text
SaleOrder     Customer
Invoice       Customer
DeliveryNote  Customer
CreditNote    Customer
...
```

Questo secondo me è un passaggio molto importante per l'ontologia che stai costruendo: inizi a trasformare la descrizione strutturale dei singoli documenti in un vero **grafo delle relazioni tra i documenti di Mago**.


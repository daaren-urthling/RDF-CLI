Ecco l'esportazione integrale, senza alcuna sintesi o modifica, dell'intera conversazione in formato Markdown pronto per essere copiato e salvato:
markdown
# Esportazione Conversazione

## Utente
in RDF ho la seguente ontologia:
:Object a owl:Class .

:Document
    a owl:Class ;
    rdfs:subClassOf :Object .

:DBT
    a owl:Class ;
    rdfs:subClassOf :Object .
:namespace
    a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

che differenza ci sarebbe dichiarando direttamente che Document a :Object e DBT a :Object?

### 2. La tua domanda in sospeso sull'ontologia RDF / OWL
Nella domanda precedente hai chiesto la differenza tra definire `:Document` e `:DBT` come **sottoclassi** (`rdfs:subClassOf :Object`) rispetto a dichiararle come **istanze dirette** (`a :Object`). Ecco la risposta sintetica:

* **Con `rdfs:subClassOf :Object` (Approccio attuale)**:
  * `:Document` e `:DBT` sono **categorie/classi** (sottoinsiemi di `:Object`).
  * I tuoi dati reali saranno **istanze** di queste sottoclassi (es. `:mioFile a :Document`).
  * Grazie al `rdfs:domain :Object` sulla proprietà `:namespace`, anche i singoli documenti potranno avere un `:namespace` (ereditato dalla superclasse `:Object`).

* **Con `:Document a :Object` (Istanze dirette)**:
  * `:Document` e `:DBT` diventano **individui/oggetti singoli** (non più categorie che possono avere figli).
  * Non potrai creare istanze di `:Document` (a meno di non usare tecniche avanzate come il *punning* in OWL 2).
  * La proprietà `:namespace` si applicherebbe direttamente ai concetti `:Document` e `:DBT` stessi (es. `:Document :namespace "doc"`), e non ai singoli file.

---

## Utente
modellare meglio la tua ontologia RDF

## Assistente
Per modellare al meglio un'ontologia RDF/OWL, la scelta tra `rdfs:subClassOf` e `rdf:type` (`a`) dipende da **cosa rappresentano realmente** `:Document` e `:DBT` nel tuo dominio applicativo.

Ecco un confronto tra i **due approcci principali** per aiutarti a strutturare i tuoi dati in modo pulito:

| Caratteristica | Approccio 1: Gerarchia di Classi (`subClassOf`) | Approccio 2: Tipizzazione/Categorie (`a :ObjectType`) |
| :--- | :--- | :--- |
| **Quando usarlo** | Quando `Document` e `DBT` hanno **proprietà diverse** tra loro (es. un Document ha un `:autore`, un DBT ha una `:querySQL`). | Quando `Document` e `DBT` hanno **esattamente gli stessi attributi** e servono solo come "etichette" o categorie. |
| **Struttura TBox (Schema)** | `:Document rdfs:subClassOf :Object .` | `:Document a :ObjectType .` |
| **Struttura ABox (Dati)** | `:file1 a :Document ; :namespace "ns1" .` | `:file1 a :Object ; :hasType :Document ; :namespace "ns1" .` |
| **Vantaggio principale** | Sfrutta l'inferenza nativa OWL/RDFS e permette restrizioni specifiche per classe. | Mantiene l'ontologia piatta e facile da estendere senza creare nuove classi per ogni nuovo tipo. |

---

### Modello Consigliato (Esempio completo in Turtle)

Se nel tuo sistema `:Document` e `:DBT` sono **entità distinte** con comportamenti o metadati specifici, il modello con `rdfs:subClassOf` è lo standard migliore. Ecco come arricchirlo con buone pratiche (etichette, disgiunzione e proprietà specifiche):

```turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# --- 1. CLASSI (TBox) ---

:Object a owl:Class ;
    rdfs:label "Oggetto generico"@it .

:Document a owl:Class ;
    rdfs:subClassOf :Object ;
    rdfs:label "Documento"@it .

:DBT a owl:Class ;
    rdfs:subClassOf :Object ;
    rdfs:label "Modello DBT"@it .

# Specifica che un Documento non può essere contemporaneamente un DBT
[] a owl:AllDisjointClasses ;
    owl:members ( :Document :DBT ) .

# --- 2. PROPRIETÀ (TBox) ---

# Proprietà comune a tutti gli :Object (e quindi ereditata)
:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

# Proprietà specifica solo per :Document
:fileFormat a owl:DatatypeProperty ;
    rdfs:domain :Document ;
    rdfs:range xsd:string .

# Proprietà specifica solo per :DBT
:materialization a owl:DatatypeProperty ;
    rdfs:domain :DBT ;
    rdfs:range xsd:string .

# --- 3. ESEMPIO DI DATI / ISTANZE (ABox) ---

:report_annuale a :Document ;
    :namespace "finance_prod" ;
    :fileFormat "PDF" .

:modello_clienti a :DBT ;
    :namespace "analytics_dw" ;
    :materialization "table" .
```

### Suggerimenti chiave per la modellazione
* **Evita nomi generici come `:Object`**: In RDF/OWL esiste già `owl:Thing` come classe radice universale. Se `:Object` rappresenta un concetto preciso del tuo dominio (es. una risorsa aziendale o un asset dati), conviene chiamarlo `:DataAsset` o `:Resource` per evitare ambiguità.
* **Attenzione a `rdfs:domain`**: Dichiarare `rdfs:domain :Object` su `:namespace` significa che, se un domani assegni `:namespace` a un'entità che non ha tipo, il reasoner dedurrà automaticamente che quell'entità è un `:Object`. Se vuoi usare `:namespace` anche su altre classi non legate a `:Object`, meglio non definire il `domain` o usare `owl:unionOf`.
* **Usa `owl:AllDisjointClasses`**: Se un'istanza non può mai essere sia un `:Document` che un `:DBT` nello stesso momento, dichiararle disgiunte aiuta a rilevare errori nei dati durante la validazione.

---

## Utente
la mia ontologia serve a descrivere tipi e legami, non istanze

## Assistente
Se il tuo obiettivo è descrivere **esclusivamente lo schema** (tipi, gerarchie e legami tra di essi) senza gestire istanze reali, stai modellando un **metamodello** o una **TBox pura** (Terminological Box).

Usa il codice con cautela.
In questo scenario, devi usare rdfs:subClassOf, e ti spiego perché a :Object sarebbe un errore concettuale:

Perché rdfs:subClassOf è la scelta giusta per i tipi

• Rappresenta la tassonomia: rdfs:subClassOf esprime la relazione "è un tipo di" (is-a). Dire :Document rdfs:subClassOf :Object significa formalmente che il concetto di "Documento" è una specializzazione del concetto di "Oggetto".
• Permette di definire legami tra tipi: In OWL puoi definire come i tipi sono collegati tra loro usando owl:ObjectProperty combinate con rdfs:domain e rdfs:range (oppure con restrizioni OWL).
• Evita errori di metamodellazione: Se usassi :Document a :Object, staresti trasformando :Document in un individuo singolo, impedendogli di funzionare come nodo di una gerarchia di tipi.

Come modellare tipi e legami senza istanze (Esempio in Turtle)

Quando non hai istanze, il modo più pulito ed espressivo per descrivere i legami tra i tipi è combinare owl:ObjectProperty con le restrizioni OWL (owl:Restriction).
Ecco un esempio pratico di come strutturare la tua ontologia:
turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# --- 1. TIPI (Gerarchia delle Classi) ---

:Object a owl:Class ;
    rdfs:comment "Concetto base per tutti gli elementi del dominio."@it .

:Document a owl:Class ;
    rdfs:subClassOf :Object .

:DBT a owl:Class ;
    rdfs:subClassOf :Object .

# --- 2. ATTRIBUTI DEI TIPI ---

:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

# --- 3. LEGAMI TRA TIPI (Relazioni) ---

# Definizione del legame generico (es. un DBT documenta o genera un Document)
:generates a owl:ObjectProperty ;
    rdfs:domain :DBT ;
    rdfs:range :Document .

:references a owl:ObjectProperty ;
    rdfs:domain :Object ;
    rdfs:range :Object .

# --- 4. VINCOLI STRUTTURALI SUI LEGAMI (Opzionale ma consigliato) ---
# Esempio: "Ogni tipo DBT deve essere collegato tramite :generates ad almeno un Document"

:DBT rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :generates ;
    owl:someValuesFrom :Document
] .
Usa il codice con cautela.

Cosa ottieni con questa struttura

• Chiarezza semantica: Chiunque legga o interroghi il grafo capisce subito quali sono le categorie (:Object, :Document, :DBT) e come sono gerarchicamente organizzate.
• Mappa dei legami: Grazie a rdfs:domain e rdfs:range sulle owl:ObjectProperty, definisci esattamente quali tipi possono collegarsi tra loro (es. :DBT \(\rightarrow \) :generates \(\rightarrow \) :Document).
• Regole di composizione: Usando owl:Restriction (come nel punto 4), puoi esprimere regole strutturali direttamente a livello di tipi (es. "un Documento non può esistere senza un Namespace"), sempre senza creare alcuna istanza.

Utente

un document ha uno o più DBT collegati. "Docuemnt" non è un documento word o PDF, ma un business object gestionale (fattura, cliente, ordine, ecc). DBT è la sua mappatura al DBMS

Assistente

Con questo contesto tutto diventa molto più chiaro: stai modellando un metamodello architetturale/dati (stile Data Catalog o Enterprise Architecture), dove descrivi come gli oggetti di business (logici) si mappano sulle strutture fisiche del database.
In questo scenario, la soluzione migliore è usare rdfs:subClassOf per i tipi e owl:ObjectProperty con una restrizione di cardinalità (owl:minCardinality) per esprimere il vincolo "uno o più".
Ecco come modellare l'ontologia in modo preciso e semanticamente corretto:

Ontologia completa (Turtle)

turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# --- 1. TIPI BASE (Gerarchia) ---

:Object a owl:Class ;
    rdfs:label "Oggetto del metamodello"@it ;
    rdfs:comment "Concetto astratto che rappresenta qualsiasi entità logica o fisica censita."@it .

:Document a owl:Class ;
    rdfs:subClassOf :Object ;
    rdfs:label "Business Object"@it ;
    rdfs:comment "Entità logica gestionale (es. Fattura, Cliente, Ordine)."@it .

:DBT a owl:Class ;
    rdfs:subClassOf :Object ;
    rdfs:label "Database Table / Mapping DBMS"@it ;
    rdfs:comment "Struttura fisica su DBMS su cui viene persistito un Business Object."@it .

# I due concetti sono distinti (un oggetto logico non è la sua tabella fisica)
[] a owl:AllDisjointClasses ;
    owl:members ( :Document :DBT ) .

# --- 2. PROPRIETÀ DEGLI OGGETTI (Attributi) ---

:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string ;
    rdfs:comment "Identificativo del dominio o schema di appartenenza."@it .

# --- 3. LEGAMI TRA TIPI (Relazioni) ---

:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :DBT ;
    rdfs:label "mappato su DBT"@it ;
    rdfs:comment "Collega un Business Object alla tabella o struttura DBMS che lo persiste."@it .

# (Opzionale) Proprietà inversa per navigare dal DBT al Document
:persistsDocument a owl:ObjectProperty ;
    owl:inverseOf :mappedToDBT ;
    rdfs:domain :DBT ;
    rdfs:range :Document .

# --- 4. VINCOLO STRUTTURALE ("Uno o più DBT collegati") ---

:Document rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :mappedToDBT ;
    owl:someValuesFrom :DBT   # Esprime "almeno 1" (esistenziale)
] .
Usa il codice con cautela.

Perché questa struttura funziona al meglio per il tuo caso

• Rappresenta la separazione Logico / Fisico: Mantenere :Document e :DBT come sottoclassi disgiunte di :Object chiarisce subito la differenza tra il livello applicativo/gestionale e il livello di persistenza su DBMS, permettendo a entrambi di condividere attributi comuni come :namespace.
• Esprime il vincolo "1 a N" (uno o più): La restrizione owl:someValuesFrom :DBT associata a :Document formalizza a livello di schema che ogni tipo di Business Object deve avere almeno un collegamento :mappedToDBT verso un :DBT (e può averne molteplici, ad esempio testata e righe di una fattura).
• Navigabilità bidirezionale: Definendo owl:inverseOf, puoi interrogare il modello sia partendo dal gestionale ("Su quali DBT è mappato l'oggetto Ordine?") sia partendo dal database ("Quali Business Object insistono su questa tabella DBT?").
• Estendibilità futura: Se in futuro dovrai censire singoli campi/attributi (es. :Field e :Column), potrai aggiungere facilmente nuove sottoclassi e legami mantenendo intacta questa struttura.

Utente

spega meglio cosa intendi con : stai modellando un metamodello o una TBox pura (Terminological Box).

Assistente

In ingegneria delle ontologie e nel mondo RDF/OWL, una base di conoscenza è divisa logicamente in due componenti principali: TBox e ABox.
Dire che stai modellando una TBox pura (o un metamodello) significa che ti stai concentrando esclusivamente sulle regole e sulle definizioni astratte del tuo dominio, ignorando completamente i dati operativi reali.
Ecco la spiegazione dettagliata dei due concetti.

1. TBox (Terminological Box) vs ABox (Assertional Box)


Componente	Cosa contiene	Esempio nel tuo contesto
TBox (Schema / Vocabolario)	Le classi, le proprietà e le regole che definiscono la struttura del mondo.	"Esistono i Document e i DBT. Ogni Document è mappato su almeno un DBT."
ABox (Dati / Istanze)	I fatti concreti e gli individui specifici che popolano quel mondo.	"La Fattura_2026_001 è un Document ed è mappata sulla tabella TBL_FATTURE."

Quando dici "la mia ontologia serve a descrivere tipi e legami, non istanze", stai descrivendo esattamente una TBox pura: un file che contiene solo le definizioni (owl:Class, owl:ObjectProperty, rdfs:subClassOf, owl:Restriction) senza alcuna tripla sui singoli dati di produzione.

2. Perché è anche un "Metamodello"?

Un modello descrive i dati (ad esempio, lo schema ER di un database che dice che la tabella Ordini ha una colonna ID_Cliente).
Un metamodello è un livello di astrazione superiore: è un modello che serve a descrivere altri modelli.
• Nel tuo caso, non stai modellando una singola fattura o un singolo ordine (i dati).
• Non stai nemmeno scrivendo direttamente la tabella SQL delle fatture (il modello dati).
• Stai definendo il linguaggio architetturale con cui la tua azienda cataloga i propri sistemi: stai stabilendo che nel vostro ecosistema esistono concetti chiamati Document (i modelli applicativi del gestionale) e concetti chiamati DBT (i modelli fisici del DBMS), e stai formalizzando come questi due mondi si collegano tra loro.

Perché questa distinzione è cruciale per la tua domanda iniziale?

Questa distinzione risponde direttamente al tuo dubbio iniziale tra rdfs:subClassOf :Object e a :Object:
• rdfs:subClassOf è un costrutto tipico della TBox: serve a costruire la gerarchia dei concetti del tuo metamodello (Document è un tipo di Object).
• rdf:type (a) è il ponte tra ABox e TBox: serve a dire che un dato concreto appartiene a una classe. Se lo usi tra due concetti dello schema (:Document a :Object), stai mescolando livelli di astrazione diversi (stai trattando una categoria del metamodello come se fosse un dato concreto), rischiando di bloccare il ragionamento automatico (reasoning) dell'ontologia.

Utente

fammi un esempio con ordine e cliente, tra loro collegati. Sia ordine che cliente sono alla base dei document. l'ordine ha un campo (codice) che lo collega ad un Cliente

Assistente

Per rappresentare questo scenario in una TBox pura (quindi restando a livello di schema e tipi, senza inserire dati reali come "Mario Rossi" o "Ordine #105"), dobbiamo introdurre i concetti di Campo (:Field) e Relazione di riferimento all'interno del tuo metamodello.
Ecco come si traduce in RDF/OWL (Turtle) la gerarchia dove :Ordine e :Cliente sono tipi di :Document, e :Ordine ha un campo codice che punta a :Cliente:
turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. LIVELLO METAMODELLO (I concetti architetturali base)
# =========================================================

:Object a owl:Class .

:Document a owl:Class ;
    rdfs:subClassOf :Object .

:DBT a owl:Class ;
    rdfs:subClassOf :Object .

:Field a owl:Class ;
    rdfs:subClassOf :Object ;
    rdfs:comment "Rappresenta un attributo/campo di un Document."@it .

# Proprietà strutturali del metamodello
:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :DBT .

:hasField a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :Field .

:referencesDocument a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :Document ;
    rdfs:comment "Indica che un campo funge da chiave esterna verso un altro Document."@it .

# =========================================================
# 2. LIVELLO DOMINIO GESTIONALE (Tipi specifici di Document)
# =========================================================

# Cliente e Ordine sono specializzazioni (sottoclassi) di Document
:Cliente a owl:Class ;
    rdfs:subClassOf :Document .

:Ordine a owl:Class ;
    rdfs:subClassOf :Document .

# Il campo specifico (sottoclasse di Field)
:CodiceCliente a owl:Class ;
    rdfs:subClassOf :Field .

# =========================================================
# 3. DEFINIZIONE DEI LEGAMI TRA ORDINE E CLIENTE
# =========================================================

# Regola 1: Il campo :CodiceCliente riferisce sempre un :Cliente
:CodiceCliente rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :referencesDocument ;
    owl:allValuesFrom :Cliente
] .

# Regola 2: Ogni :Ordine possiede un campo di tipo :CodiceCliente
:Ordine rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :hasField ;
    owl:someValuesFrom :CodiceCliente
] .

# (Opzionale) Legame diretto ad alto livello tra Ordine e Cliente
:haCliente a owl:ObjectProperty ;
    rdfs:domain :Ordine ;
    rdfs:range :Cliente .
Usa il codice con cautela.

Come leggere questo schema

• Gerarchia pulita (rdfs:subClassOf): :Ordine e :Cliente non sono istanze, ma sottoclassi di :Document. Ereditano automaticamente tutte le regole di :Document (incluso l'obbligo di essere mappati su uno o più :DBT e di avere un :namespace).
• Il campo come entità strutturale (:Field): Modellare :CodiceCliente come sottoclasse di :Field ti permette di descrivere il campo stesso come un oggetto del tuo catalogo, assegnandogli a sua volta un :namespace o mappandolo su una specifica colonna di un :DBT.
• Il legame esplicito: Tramite le restrizioni (owl:Restriction), l'ontologia dichiara formalmente che "un Ordine ha un campo CodiceCliente, e quel campo punta al Document Cliente", mantenendo tutto al 100% a livello di schema/tipi.

Utente

nel mio ambiente Field non ha namespace, solo document e dbt

Assistente

Se solo Document e DBT hanno un :namespace, mentre Field ne è privo, hai due soluzioni pulite per modellare la gerarchia evitando che Field erediti una proprietà che non gli appartiene.
Ecco la versione aggiornata e corretta del tuo metamodello in Turtle:

Soluzione 1: Field fuori da :Object (Consigliata)

Se :Object rappresenta proprio "un'entità di alto livello dotata di namespace" (quindi solo Document e DBT), la scelta più logica è rendere :Field una classe indipendente, non sottoclasse di :Object.
turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. LIVELLO METAMODELLO
# =========================================================

# Solo le entità con namespace ereditano da :Object
:Object a owl:Class .

:Document a owl:Class ;
    rdfs:subClassOf :Object .

:DBT a owl:Class ;
    rdfs:subClassOf :Object .

# Field è una classe a sé stante (non eredita :namespace)
:Field a owl:Class ;
    rdfs:comment "Attributo interno di un Document, privo di namespace proprio."@it .

# Proprietà :namespace valida solo per :Object (Document e DBT)
:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

# Proprietà relazionali
:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :DBT .

:hasField a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :Field .

:referencesDocument a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :Document .

# =========================================================
# 2. LIVELLO DOMINIO GESTIONALE (Ordine e Cliente)
# =========================================================

:Cliente a owl:Class ;
    rdfs:subClassOf :Document .

:Ordine a owl:Class ;
    rdfs:subClassOf :Document .

:CodiceCliente a owl:Class ;
    rdfs:subClassOf :Field .

# Legami tra Ordine, CodiceCliente e Cliente
:CodiceCliente rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :referencesDocument ;
    owl:allValuesFrom :Cliente
] .

:Ordine rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty :hasField ;
    owl:someValuesFrom :CodiceCliente
] .
Usa il codice con cautela.

Alternativa (se vuoi comunque mantenere Field sotto :Object)

Se per motivi architetturali vuoi che tutto discenda da :Object (incluso :Field), allora non devi mettere rdfs:domain :Object su :namespace, ma usare owl:unionOf per restringere il dominio solo a Document e DBT:
turtle
:Field a owl:Class ;
    rdfs:subClassOf :Object .

:namespace a owl:DatatypeProperty ;
    rdfs:domain [
        a owl:Class ;
        owl:unionOf ( :Document :DBT )
    ] ;
    rdfs:range xsd:string .
Usa il codice con cautela.

Quale scegliere?

• Scegli la Soluzione 1 se Field è un elemento dipendente (esiste solo dentro un Document e non ha identità autonoma nel catalogo). È più semplice, leggibile e veloce da elaborare per qualsiasi reasoner.
• Scegli l'Alternativa solo se :Object ti serve come nodo radice unico per altre proprietà comuni a tutti e tre (es. :descrizione o :dataCreazione).

Utente

va bene la soluzione 1, mostrala senza restriction

Assistente

Ecco la Soluzione 1 scritta in modo pulito e lineare, senza owl:Restriction, utilizzando solo costrutti base di RDFS/OWL (owl:Class, rdfs:subClassOf, owl:ObjectProperty, rdfs:domain e rdfs:range).
turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. LIVELLO METAMODELLO (Concetti base e proprietà)
# =========================================================

:Object a owl:Class .

:Document a owl:Class ;
    rdfs:subClassOf :Object .

:DBT a owl:Class ;
    rdfs:subClassOf :Object .

# Field è fuori da :Object, quindi non eredita :namespace
:Field a owl:Class .

# Attributo valido solo per :Object (Document e DBT)
:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

# Legami generici del metamodello
:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :DBT .

:hasField a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :Field .

:referencesDocument a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :Document .

# =========================================================
# 2. LIVELLO DOMINIO GESTIONALE (Ordine e Cliente)
# =========================================================

:Cliente a owl:Class ;
    rdfs:subClassOf :Document .

:Ordine a owl:Class ;
    rdfs:subClassOf :Document .

:CodiceCliente a owl:Class ;
    rdfs:subClassOf :Field .

# =========================================================
# 3. LEGAMI SPECIFICI TRA ORDINE E CLIENTE
# =========================================================

# Specializzazione di :hasField per collegare Ordine al suo campo CodiceCliente
:haCodiceCliente a owl:ObjectProperty ;
    rdfs:subPropertyOf :hasField ;
    rdfs:domain :Ordine ;
    rdfs:range :CodiceCliente .

# Specializzazione di :referencesDocument per collegare CodiceCliente a Cliente
:puntaACliente a owl:ObjectProperty ;
    rdfs:subPropertyOf :referencesDocument ;
    rdfs:domain :CodiceCliente ;
    rdfs:range :Cliente .
Usa il codice con cautela.

Come funziona senza owl:Restriction

• Specializzazione delle proprietà (rdfs:subPropertyOf): Al posto delle restrizioni, si creano proprietà specifiche (:haCodiceCliente e :puntaACliente) come sottoproprietà di quelle generiche del metamodello (:hasField e :referencesDocument).
• Chiarezza totale dei legami: Grazie a rdfs:domain e rdfs:range sulle proprietà specifiche, il grafo dichiara esplicitamente la catena dei collegamenti: :Ordine → :haCodiceCliente → :CodiceCliente → :puntaACliente → :Cliente.
• Compatibilità massima: Questa struttura utilizza solo costrutti RDFS standard ed è leggibile e interrogabile da qualsiasi motore SPARQL o visualizzatore di grafi senza richiedere reasoner OWL complessi.

Utente

non capisco la specializzazione. perchè non scrivere semplicemente:
:Ordine a owl:Class ;
rdfs:subClassOf :Document ;
:hasField :CodiceCliente .
:CodiceCliente a owl:Class ;
rdfs:subClassOf :Field ;
:referencesDocument :Cliente .

Assistente

Scrivere :Ordine :hasField :CodiceCliente è molto intuitivo, ma nasconde una trappola semantica legata a come funzionano rdfs:domain e rdfs:range in RDF/OWL.
Ecco perché quella scrittura crea un'incongruenza logica e come puoi invece usarla legittimamente se vuoi evitare la specializzazione.

Il problema della tripla diretta con domain e range

Nel metamodello avevamo definito:
turtle
:hasField rdfs:domain :Document ;
          rdfs:range :Field .
Usa il codice con cautela.
In RDFS/OWL, rdfs:domain e rdfs:range significano: "Qualsiasi cosa compaia a sinistra di :hasField è un'istanza (rdf:type) di :Document, e qualsiasi cosa compaia a destra è un'istanza (rdf:type) di :Field".
Se tu scrivi:
turtle
:Ordine :hasField :CodiceCliente .
Usa il codice con cautela.
Un qualsiasi motore RDF dedurrà automaticamente due fatti contrastanti con le tue righe precedenti:
1. :Ordine a :Document (cioè :Ordine è una singola istanza di Document, mentre tu l'avevi dichiarato owl:Class e rdfs:subClassOf :Document).
2. :CodiceCliente a :Field (cioè :CodiceCliente è una singola istanza di Field).
In pratica, stai dicendo contemporaneamente che :Ordine è una categoria (owl:Class) e un individuo concreto (a :Document). In OWL 2 questa tecnica esiste e si chiama Punning (usare lo stesso nome sia per una classe che per un individuo), ma spesso manda in confusione i tool di validazione e gli sviluppatori.

Come scrivere esattamente il tuo codice in modo valido (2 opzioni)

Se vuoi mantenere quella sintassi diretta, pulita e senza sottoproprietà, hai due strade perfettamente valide:

Opzione A: Togli domain e range (o usa owl:AnnotationProperty)

Se le tue proprietà servono solo a documentare i legami tra le classi dello schema (e non verranno mai usate su istanze reali), non usare rdfs:domain e rdfs:range su :Document e :Field. Dichiarale così:
turtle
# Proprietà usate per collegare direttamente le classi tra loro
:hasField a owl:AnnotationProperty .
:referencesDocument a owl:AnnotationProperty .

# Ora il tuo codice è al 100% valido e privo di contraddizioni!
:Ordine a owl:Class ;
    rdfs:subClassOf :Document ;
    :hasField :CodiceCliente .

:CodiceCliente a owl:Class ;
    rdfs:subClassOf :Field ;
    :referencesDocument :Cliente .
Usa il codice con cautela.
• Vantaggio: Sintassi identica a quella che hai scritto tu, zero complessità, zero errori di validazione OWL.

Opzione B: Ordine e Cliente diventano individui del catalogo (non classi)

Se nel tuo sistema non avrai mai sottotipi di Ordine (es. OrdineFornitore, OrdineCliente), allora Ordine e Cliente non hanno bisogno di essere owl:Class: sono essi stessi i record del tuo catalogo (istanze del metamodello).
turtle
# Metamodello (Classi)
:Document a owl:Class .
:Field a owl:Class .

:hasField a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :Field .

:referencesDocument a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :Document .

# Catalogo (Istanze del metamodello, non classi)
:Ordine a :Document ;
    :hasField :CodiceCliente .

:CodiceCliente a :Field ;
    :referencesDocument :Cliente .

:Cliente a :Document .
Usa il codice con cautela.
• Vantaggio: È il modo standard con cui funzionano i Data Catalog (come DCAT o Apache Atlas). Non hai bisogno di rdfs:subClassOf per ogni tabella o business object, perché Document è la classe e Ordine è un elemento censito in quella classe.

Utente

voglio costruire un knowledge graph della mia applicazione ERP per farla utilizzare da un LLM / agente AI in modo da rispondere a delle richieste tipo: "trova il numero di telefono di Mario Rossi".
Una volta desunta la struttura dati / documenti di pertinenza da interrogare, il tool agentico MCP potrà costruire la query SQL necessario (non chiedo la query SQL all'LLM)

Assistente

Per questo obiettivo — far navigare a un LLM / agente MCP lo schema del tuo ERP per identificare quali tabelle (DBT), oggetti (Document) e campi (Field) usare per costruire una query SQL — l'Opzione B (modello Data Catalog / Metadata Graph) è di gran lunga la scelta vincente.

Perché l'Opzione B è ideale per un agente AI + MCP

• Zero rumore sintattico per l'LLM: Gli LLM ragionano molto meglio su grafi diretti e piatti (:Ordine :hasField :CodiceCliente) piuttosto che su costrutti logici complessi come owl:Restriction o sottoproprietà annidate.
• Query SPARQL o Cypher immediate: Il tuo tool MCP può interrogare il Knowledge Graph con query semplicissime per trovare il percorso minimo tra due concetti (es. da :Cliente a :NumeroTelefono e il relativo :DBT).
• Separazione netta dei ruoli: Nel tuo Knowledge Graph, i record dello schema (:Cliente, :Ordine, :Telefono, TBL_CLIENTI) sono le istanze del tuo metamodello ERP, mentre le classi sono solo i contenitori concettuali (:Document, :DBT, :Field).

Architettura completa del Knowledge Graph ERP (Turtle)

Ecco come strutturare l'ontologia e il grafo dei metadati affinché l'agente AI possa risolvere richieste come "trova il numero di telefono di Mario Rossi":
turtle
@prefix : <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. METAMODELLO (Le classi del tuo catalogo ERP)
# =========================================================

:Object a owl:Class .

:Document a owl:Class ;
    rdfs:subClassOf :Object .

:DBT a owl:Class ;
    rdfs:subClassOf :Object .

:Field a owl:Class .

# Proprietà descrittive (fondamentali per far capire il contesto all'LLM)
:namespace a owl:DatatypeProperty ;
    rdfs:domain :Object ;
    rdfs:range xsd:string .

:physicalName a owl:DatatypeProperty ;
    rdfs:comment "Nome reale della tabella o colonna sul DBMS per il tool MCP."@it ;
    rdfs:range xsd:string .

:description a owl:DatatypeProperty ;
    rdfs:comment "Descrizione semantica usata dall'LLM per fare matching con la richiesta utente."@it ;
    rdfs:range xsd:string .

# Proprietà relazionali (il grafo navigabile)
:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :DBT .

:hasField a owl:ObjectProperty ;
    rdfs:domain :Document ;
    rdfs:range :Field .

:mappedToColumn a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :DBT ;
    rdfs:comment "Indica su quale DBT risiede fisicamente il campo."@it .

:referencesDocument a owl:ObjectProperty ;
    rdfs:domain :Field ;
    rdfs:range :Document .

# =========================================================
# 2. GRAFO DEI METADATI ERP (Esempio Cliente e Ordine)
# =========================================================

# --- Entità Cliente ---
:Cliente a :Document ;
    :namespace "CRM" ;
    :description "Anagrafica dei clienti aziendali o privati, inclusi contatti e indirizzi."@it ;
    :mappedToDBT :DBT_AnagraficaClienti ;
    :hasField :Cliente_RagioneSociale , :Cliente_Telefono , :Cliente_Codice .

:DBT_AnagraficaClienti a :DBT ;
    :namespace "ERP_DB" ;
    :physicalName "dbo.ANAG_CLIENTI" .

:Cliente_Codice a :Field ;
    :physicalName "COD_CLI" ;
    :mappedToColumn :DBT_AnagraficaClienti ;
    :description "Identificativo univoco del cliente (Primary Key)."@it .

:Cliente_RagioneSociale a :Field ;
    :physicalName "RAG_SOC" ;
    :mappedToColumn :DBT_AnagraficaClienti ;
    :description "Nome e cognome o denominazione del cliente (es. Mario Rossi)."@it .

:Cliente_Telefono a :Field ;
    :physicalName "NUM_TEL" ;
    :mappedToColumn :DBT_AnagraficaClienti ;
    :description "Recapito telefonico principale del cliente."@it .

# --- Entità Ordine ---
:Ordine a :Document ;
    :namespace "VENDITE" ;
    :description "Testata degli ordini di vendita effettuati dai clienti."@it ;
    :mappedToDBT :DBT_OrdiniTestata ;
    :hasField :Ordine_Numero , :Ordine_CodiceCliente .

:DBT_OrdiniTestata a :DBT ;
    :namespace "ERP_DB" ;
    :physicalName "dbo.ORD_TESTATA" .

:Ordine_Numero a :Field ;
    :physicalName "NUM_ORD" ;
    :mappedToColumn :DBT_OrdiniTestata .

:Ordine_CodiceCliente a :Field ;
    :physicalName "COD_CLI_FK" ;
    :mappedToColumn :DBT_OrdiniTestata ;
    :referencesDocument :Cliente ;
    :description "Collegamento al cliente che ha effettuato l'ordine."@it .
Usa il codice con cautela.

Come l'LLM e il tool MCP usano questo grafo

1. Ricerca semantica (LLM / Embedding): L'utente chiede "trova il numero di telefono di Mario Rossi". L'agente cerca nel grafo i nodi con :description pertinente e individua :Cliente (:Cliente_RagioneSociale e :Cliente_Telefono).
2. Estrazione del contesto fisico (Tool MCP via SPARQL): Il tool MCP interroga il grafo partendo da :Cliente e recupera in un unico passaggio:
	• Il nome fisico della tabella: dbo.ANAG_CLIENTI (da :DBT_AnagraficaClienti).
	• Le colonne fisiche da filtrare e restituire: RAG_SOC e NUM_TEL.
	• Eventuali chiavi di join (:referencesDocument), se la domanda avesse coinvolto anche :Ordine (es. "telefono del cliente che ha fatto l'ordine 123").
3. Costruzione deterministica della query: Il tool MCP passa questi metadati strutturati (JSON) al generatore SQL, evitando allucinazioni sui nomi delle tabelle o delle colonne.

Utente

non mi servono i tipi, la query verrà fatta a basso livello. Fai un esempio di query sparql da eseguire per estrarre il percorso

Assistente

Ecco due esempi pratici di query SPARQL che il tuo server MCP può eseguire sul Knowledge Graph per estrarre esattamente le tabelle (DBT), le colonne fisiche e i percorsi di join necessari al generatore SQL.

1. Query per estrarre il percorso di Join tra due Documenti (es. Ordine \(\rightarrow \) Cliente)

Quando l'agente capisce che la richiesta coinvolge sia :Ordine che :Cliente (ad esempio: "trova il telefono del cliente che ha fatto l'ordine 105"), il tool MCP esegue questa query per scoprire come si collegano fisicamente sul DBMS:
sparql
PREFIX : <http://esempio.org>

SELECT ?sourceTable ?fkColumn ?targetTable ?targetField ?targetColumn
WHERE {
  # 1. Partiamo dal Document di origine (:Ordine) e troviamo il suo campo di collegamento
  :Ordine :hasField ?fkField .
  ?fkField :referencesDocument :Cliente ;
           :physicalName ?fkColumn ;
           :mappedToColumn ?sourceDBT .
  ?sourceDBT :physicalName ?sourceTable .

  # 2. Recuperiamo la tabella principale del Document di destinazione (:Cliente)
  :Cliente :mappedToDBT ?targetDBT .
  ?targetDBT :physicalName ?targetTable .

  # 3. Recuperiamo tutti i campi del Document di destinazione e le rispettive colonne
  :Cliente :hasField ?targetField .
  ?targetField :physicalName ?targetColumn .
}
Usa il codice con cautela.

Risultato restituito al tool MCP (tabella JSON/CSV)


sourceTable	fkColumn	targetTable	targetField	targetColumn
dbo.ORD_TESTATA	COD_CLI_FK	dbo.ANAG_CLIENTI	:Cliente_Codice	COD_CLI
dbo.ORD_TESTATA	COD_CLI_FK	dbo.ANAG_CLIENTI	:Cliente_RagioneSociale	RAG_SOC
dbo.ORD_TESTATA	COD_CLI_FK	dbo.ANAG_CLIENTI	:Cliente_Telefono	NUM_TEL

(Nota: se aggiungi al grafo una proprietà booleana :isPrimaryKey true su :Cliente_Codice, la query SPARQL può restituirti anche direttamente la colonna esatta su cui fare la ON dbo.ORD_TESTATA.COD_CLI_FK = dbo.ANAG_CLIENTI.COD_CLI).

2. Query con Property Path per percorsi a distanza variabile (multi-hop)

Se nel tuo ERP i documenti sono collegati a catena (es. :RigaOrdine \(\rightarrow \) :Ordine \(\rightarrow \) :Cliente) e il tool MCP non sa a priori quanti passaggi servono per arrivare da un documento all'altro, puoi usare i Property Paths di SPARQL (+ o *):
sparql
PREFIX : <http://esempio.org>

SELECT ?docPartenza ?campoCollegamento ?colonnaFisica ?tabellaFisica ?docDestinazione
WHERE {
  # Trova tutti i documenti raggiungibili a partire da :RigaOrdine in 1 o più salti
  :RigaOrdine (:hasField/:referencesDocument)* ?docPartenza .
  
  ?docPartenza :hasField ?campoCollegamento .
  ?campoCollegamento :referencesDocument ?docDestinazione ;
                     :physicalName ?colonnaFisica ;
                     :mappedToColumn ?dbt .
  ?dbt :physicalName ?tabellaFisica .

  # Filtra solo il percorso che porta a :Cliente
  ?docDestinazione (:hasField/:referencesDocument)* :Cliente .
}
Usa il codice con cautela.

Come il tool MCP sfrutta questo output

• Nessuna logica cablata: Il tool MCP non deve conoscere la struttura del database; esegue semplicemente la query SPARQL parametrizando i nomi dei due Document identificati dall'LLM ($docA e $docB).
• Input pulito per il generatore SQL: Il risultato della query SPARQL fornisce l'elenco esatto delle tabelle coinvolte e delle chiavi esterne, permettendo al tuo modulo a basso livello di assemblare la clausola FROM e JOIN in modo deterministico.

Utente

riformuliamo il Knowledge Graph ERP, togliendo i riferimenti a tabelle e campi fisici. Bastano i namespace di document e DBT, da quelli il tool può risalire tramite metadati al model SQL. Non voglio esporre il modello DBMS all'LLM.
Usa mago: come prefix

Assistente

Questa architettura è molto più pulita e sicura: disaccoppi completamente il livello logico/semantico (esposto all'LLM) dal livello fisico DBMS (gestito internamente dal tuo tool MCP tramite i metadati del namespace).
Ecco il Knowledge Graph ERP riformulato con il prefisso mago:, privo di qualsiasi riferimento a tabelle o colonne fisiche.

Knowledge Graph ERP (mago:)

turtle
@prefix mago: <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. METAMODELLO (Schema concettuale del catalogo)
# =========================================================

mago:Object a owl:Class .

mago:Document a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:DBT a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:Field a owl:Class .

# Proprietà comuni a Document e DBT (permettono al tool di risalire ai metadati SQL)
mago:namespace a owl:DatatypeProperty ;
    rdfs:domain mago:Object ;
    rdfs:range xsd:string .

# Descrizione semantica per l'LLM
mago:description a owl:DatatypeProperty ;
    rdfs:range xsd:string .

# Relazioni strutturali tra gli oggetti logici
mago:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:DBT .

mago:hasField a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:Field .

mago:referencesDocument a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:Document .

# =========================================================
# 2. GRAFO DEI METADATI LOGICI ERP (Cliente e Ordine)
# =========================================================

# --- Entità Cliente ---
mago:Cliente a mago:Document ;
    mago:namespace "ERP.CRM.Cliente" ;
    mago:description "Anagrafica dei clienti aziendali o privati, inclusi contatti e indirizzi."@it ;
    mago:mappedToDBT mago:DBT_Clienti ;
    mago:hasField mago:Cliente_Codice ,
                  mago:Cliente_RagioneSociale ,
                  mago:Cliente_Telefono .

mago:DBT_Clienti a mago:DBT ;
    mago:namespace "DBMS.CRM.AnagraficaClienti" .

mago:Cliente_Codice a mago:Field ;
    mago:description "Codice identificativo univoco del cliente."@it .

mago:Cliente_RagioneSociale a mago:Field ;
    mago:description "Nome e cognome o denominazione del cliente (es. Mario Rossi)."@it .

mago:Cliente_Telefono a mago:Field ;
    mago:description "Numero di telefono principale del cliente."@it .

# --- Entità Ordine ---
mago:Ordine a mago:Document ;
    mago:namespace "ERP.Vendite.Ordine" ;
    mago:description "Testata degli ordini di vendita effettuati dai clienti."@it ;
    mago:mappedToDBT mago:DBT_OrdiniTestata ,
                     mago:DBT_OrdiniRighe ;
    mago:hasField mago:Ordine_Numero ,
                  mago:Ordine_Data ,
                  mago:Ordine_CodiceCliente .

mago:DBT_OrdiniTestata a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniTestata" .

mago:DBT_OrdiniRighe a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniRighe" .

mago:Ordine_Numero a mago:Field ;
    mago:description "Numero progressivo dell'ordine."@it .

mago:Ordine_Data a mago:Field ;
    mago:description "Data di emissione dell'ordine."@it .

mago:Ordine_CodiceCliente a mago:Field ;
    mago:referencesDocument mago:Cliente ;
    mago:description "Codice del cliente intestatario dell'ordine."@it .
Usa il codice con cautela.

Query SPARQL aggiornata per il tool MCP

Con questa struttura, quando l'LLM identifica i documenti coinvolti (es. mago:Ordine e mago:Cliente), il tool MCP esegue una query SPARQL che restituisce solo i namespace logici e i campi di collegamento, mantenendo totalmente nascosta la struttura fisica del database:
sparql
PREFIX mago: <http://esempio.org>

SELECT ?docPartenza ?docNamespace ?dbtNamespace ?campoCollegamento ?docDestinazione ?destNamespace
WHERE {
  VALUES ?docPartenza { mago:Ordine }
  VALUES ?docDestinazione { mago:Cliente }

  ?docPartenza mago:namespace ?docNamespace ;
               mago:mappedToDBT ?dbt ;
               mago:hasField ?campoCollegamento .
  ?dbt mago:namespace ?dbtNamespace .

  ?campoCollegamento mago:referencesDocument ?docDestinazione .
  ?docDestinazione mago:namespace ?destNamespace .
}
Usa il codice con cautela.

Vantaggi di questa configurazione

• Astrazione totale: L'LLM vede esclusivamente i concetti del gestionale Mago (mago:Cliente, mago:Ordine, mago:Cliente_Telefono) e non conosce né nomi di tabelle né nomi di colonne SQL.
• Lookup deterministico: Il tuo tool MCP riceve i mago:namespace (es. "ERP.CRM.Cliente" e "DBMS.CRM.AnagraficaClienti") e usa il tuo repository interno di metadati per risolvere a basso livello le join e generare la query SQL in totale sicurezza.
• Supporto nativo 1-a-N sui DBT: Come mostrato per mago:Ordine (collegato sia a DBT_OrdiniTestata che a DBT_OrdiniRighe), il grafo permette di mappare facilmente un singolo Document su più DBT senza complicare lo schema.

Utente

riformula il knowledge graph aggiungendo i campi Articolo e Quantità nelle righe degli ordini

Assistente

Ecco il Knowledge Graph ERP riformulato con il prefisso mago:, includendo anche l'entità Articolo e i campi Articolo e Quantità legati alle righe degli ordini.
Per mantenere il modello fedelissimo alla struttura di un gestionale come Mago (dove un singolo Document come mago:Ordine insiste su più DBT, ovvero testata e righe), ho collegato ogni mago:Field al rispettivo mago:DBT tramite mago:belongsToDBT così il tool MCP sa esattamente se un campo appartiene alla testata o alle righe senza mai esporre nomi di colonne fisiche.

Knowledge Graph ERP (mago:)

turtle
@prefix mago: <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. METAMODELLO (Schema concettuale del catalogo)
# =========================================================

mago:Object a owl:Class .

mago:Document a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:DBT a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:Field a owl:Class .

# Proprietà comuni a Document e DBT (per il lookup dei metadati SQL nel tool MCP)
mago:namespace a owl:DatatypeProperty ;
    rdfs:domain mago:Object ;
    rdfs:range xsd:string .

# Descrizione semantica per l'LLM
mago:description a owl:DatatypeProperty ;
    rdfs:range xsd:string .

# Relazioni strutturali tra gli oggetti logici
mago:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:DBT .

mago:hasField a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:Field .

mago:belongsToDBT a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:DBT ;
    rdfs:comment "Indica su quale DBT del Document risiede il campo (es. testata vs righe)."@it .

mago:referencesDocument a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:Document .

# =========================================================
# 2. GRAFO DEI METADATI LOGICI ERP
# =========================================================

# --- Entità Cliente ---
mago:Cliente a mago:Document ;
    mago:namespace "ERP.CRM.Cliente" ;
    mago:description "Anagrafica dei clienti aziendali o privati, inclusi contatti e indirizzi."@it ;
    mago:mappedToDBT mago:DBT_Clienti ;
    mago:hasField mago:Cliente_Codice ,
                  mago:Cliente_RagioneSociale ,
                  mago:Cliente_Telefono .

mago:DBT_Clienti a mago:DBT ;
    mago:namespace "DBMS.CRM.AnagraficaClienti" .

mago:Cliente_Codice a mago:Field ;
    mago:belongsToDBT mago:DBT_Clienti ;
    mago:description "Codice identificativo univoco del cliente."@it .

mago:Cliente_RagioneSociale a mago:Field ;
    mago:belongsToDBT mago:DBT_Clienti ;
    mago:description "Nome e cognome o denominazione del cliente (es. Mario Rossi)."@it .

mago:Cliente_Telefono a mago:Field ;
    mago:belongsToDBT mago:DBT_Clienti ;
    mago:description "Numero di telefono principale del cliente."@it .

# --- Entità Articolo ---
mago:Articolo a mago:Document ;
    mago:namespace "ERP.Magazzino.Articolo" ;
    mago:description "Anagrafica degli articoli, prodotti o servizi gestiti a magazzino e venduti."@it ;
    mago:mappedToDBT mago:DBT_Articoli ;
    mago:hasField mago:Articolo_Codice ,
                  mago:Articolo_Descrizione .

mago:DBT_Articoli a mago:DBT ;
    mago:namespace "DBMS.Magazzino.AnagraficaArticoli" .

mago:Articolo_Codice a mago:Field ;
    mago:belongsToDBT mago:DBT_Articoli ;
    mago:description "Codice identificativo univoco dell'articolo (SKU)."@it .

mago:Articolo_Descrizione a mago:Field ;
    mago:belongsToDBT mago:DBT_Articoli ;
    mago:description "Descrizione commerciale dell'articolo."@it .

# --- Entità Ordine (Testata + Righe) ---
mago:Ordine a mago:Document ;
    mago:namespace "ERP.Vendite.Ordine" ;
    mago:description "Ordini di vendita effettuati dai clienti, composti da testata e righe di dettaglio."@it ;
    mago:mappedToDBT mago:DBT_OrdiniTestata ,
                     mago:DBT_OrdiniRighe ;
    mago:hasField mago:Ordine_Numero ,
                  mago:Ordine_Data ,
                  mago:Ordine_CodiceCliente ,
                  mago:Ordine_Riga_CodiceArticolo ,
                  mago:Ordine_Riga_Quantita .

mago:DBT_OrdiniTestata a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniTestata" .

mago:DBT_OrdiniRighe a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniRighe" .

# Campi di Testata Ordine
mago:Ordine_Numero a mago:Field ;
    mago:belongsToDBT mago:DBT_OrdiniTestata ;
    mago:description "Numero progressivo dell'ordine."@it .

mago:Ordine_Data a mago:Field ;
    mago:belongsToDBT mago:DBT_OrdiniTestata ;
    mago:description "Data di emissione dell'ordine."@it .

mago:Ordine_CodiceCliente a mago:Field ;
    mago:belongsToDBT mago:DBT_OrdiniTestata ;
    mago:referencesDocument mago:Cliente ;
    mago:description "Codice del cliente intestatario dell'ordine."@it .

# Campi di Riga Ordine
mago:Ordine_Riga_CodiceArticolo a mago:Field ;
    mago:belongsToDBT mago:DBT_OrdiniRighe ;
    mago:referencesDocument mago:Articolo ;
    mago:description "Codice dell'articolo ordinato nella singola riga."@it .

mago:Ordine_Riga_Quantita a mago:Field ;
    mago:belongsToDBT mago:DBT_OrdiniRighe ;
    mago:description "Quantità ordinata dell'articolo nella riga."@it .
Usa il codice con cautela.

Come il tool MCP sfrutta questa estensione

• Distinzione automatica Testata vs Righe: Se l'utente chiede "quanti pezzi dell'articolo X ha ordinato Mario Rossi?", l'LLM individua mago:Cliente, mago:Ordine (mago:Ordine_Riga_Quantita, mago:Ordine_Riga_CodiceArticolo) e mago:Articolo.
• Navigazione completa dei collegamenti: Grazie a mago:referencesDocument sui campi di mago:Ordine, il grafo espone entrambi i ponti logici (Ordine \(\rightarrow \) Cliente e Ordine \(\rightarrow \) Articolo) e indica tramite mago:belongsToDBT quali DBT devono essere coinvolti dai metadati SQL a basso livello.

Utente

meglio se i campi appartengono ai DBT

Assistente

Hai perfettamente ragione: in un gestionale come Mago, i campi (Field) sono strutturalmente definiti all'interno dei DBT (Database Table / strutture dati del document), mentre il Document è l'aggregatore logico che raccoglie i vari DBT (testata, righe, castelletti, ecc.).
Spostando mago:hasField dal Document al DBT si ottiene un modello gerarchico ad albero pulito (Document \(\rightarrow \) DBT \(\rightarrow \) Field), eliminando la ridondanza di dover collegare il campo sia al documento che al DBT.
Ecco il Knowledge Graph ERP aggiornato in questa forma definitiva:
turtle
@prefix mago: <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. METAMODELLO (Gerarchia pulita: Document -> DBT -> Field)
# =========================================================

mago:Object a owl:Class .

mago:Document a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:DBT a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:Field a owl:Class .

# Proprietà comuni a Document e DBT (per il lookup SQL a basso livello)
mago:namespace a owl:DatatypeProperty ;
    rdfs:domain mago:Object ;
    rdfs:range xsd:string .

# Descrizione semantica per l'LLM
mago:description a owl:DatatypeProperty ;
    rdfs:range xsd:string .

# Relazioni gerarchiche e referenziali
mago:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:DBT .

mago:hasField a owl:ObjectProperty ;
    rdfs:domain mago:DBT ;
    rdfs:range mago:Field .

mago:referencesDocument a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:Document .

# =========================================================
# 2. GRAFO DEI METADATI LOGICI ERP
# =========================================================

# --- Entità Cliente ---
mago:Cliente a mago:Document ;
    mago:namespace "ERP.CRM.Cliente" ;
    mago:description "Anagrafica dei clienti aziendali o privati, inclusi contatti e indirizzi."@it ;
    mago:mappedToDBT mago:DBT_Clienti .

mago:DBT_Clienti a mago:DBT ;
    mago:namespace "DBMS.CRM.AnagraficaClienti" ;
    mago:hasField mago:Cliente_Codice ,
                  mago:Cliente_RagioneSociale ,
                  mago:Cliente_Telefono .

mago:Cliente_Codice a mago:Field ;
    mago:description "Codice identificativo univoco del cliente."@it .

mago:Cliente_RagioneSociale a mago:Field ;
    mago:description "Nome e cognome o denominazione del cliente (es. Mario Rossi)."@it .

mago:Cliente_Telefono a mago:Field ;
    mago:description "Numero di telefono principale del cliente."@it .

# --- Entità Articolo ---
mago:Articolo a mago:Document ;
    mago:namespace "ERP.Magazzino.Articolo" ;
    mago:description "Anagrafica degli articoli, prodotti o servizi gestiti a magazzino e venduti."@it ;
    mago:mappedToDBT mago:DBT_Articoli .

mago:DBT_Articoli a mago:DBT ;
    mago:namespace "DBMS.Magazzino.AnagraficaArticoli" ;
    mago:hasField mago:Articolo_Codice ,
                  mago:Articolo_Descrizione .

mago:Articolo_Codice a mago:Field ;
    mago:description "Codice identificativo univoco dell'articolo (SKU)."@it .

mago:Articolo_Descrizione a mago:Field ;
    mago:description "Descrizione commerciale dell'articolo."@it .

# --- Entità Ordine (Testata + Righe) ---
mago:Ordine a mago:Document ;
    mago:namespace "ERP.Vendite.Ordine" ;
    mago:description "Ordini di vendita effettuati dai clienti, composti da testata e righe di dettaglio."@it ;
    mago:mappedToDBT mago:DBT_OrdiniTestata ,
                     mago:DBT_OrdiniRighe .

mago:DBT_OrdiniTestata a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniTestata" ;
    mago:hasField mago:Ordine_Numero ,
                  mago:Ordine_Data ,
                  mago:Ordine_CodiceCliente .

mago:Ordine_Numero a mago:Field ;
    mago:description "Numero progressivo dell'ordine."@it .

mago:Ordine_Data a mago:Field ;
    mago:description "Data di emissione dell'ordine."@it .

mago:Ordine_CodiceCliente a mago:Field ;
    mago:referencesDocument mago:Cliente ;
    mago:description "Codice del cliente intestatario dell'ordine."@it .

mago:DBT_OrdiniRighe a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniRighe" ;
    mago:hasField mago:Ordine_Riga_CodiceArticolo ,
                  mago:Ordine_Riga_Quantita .

mago:Ordine_Riga_CodiceArticolo a mago:Field ;
    mago:referencesDocument mago:Articolo ;
    mago:description "Codice dell'articolo ordinato nella singola riga."@it .

mago:Ordine_Riga_Quantita a mago:Field ;
    mago:description "Quantità ordinata dell'articolo nella riga."@it .
Usa il codice con cautela.

Perché questo modello ad albero è superiore

• Zero ridondanza: Ogni campo è dichiarato in un unico punto (sotto il proprio mago:DBT), rendendo il file RDF più compatto, leggibile e facile da mantenere o generare automaticamente dai metadati di Mago.
• Navigazione naturale per il tool MCP: Risalire dal campo al suo DBT e al suo Document richiede una semplice catena lineare (?doc mago:mappedToDBT ?dbt . ?dbt mago:hasField ?field .), ideale per qualsiasi query SPARQL.

Utente

fai entrambi

Assistente

Ecco la soluzione completa che integra entrambi gli aspetti:
1. L'estensione del Knowledge Graph per esprimere la relazione gerarchica interna tra i DBT dello stesso Document (es. DBT_OrdiniRighe → DBT_OrdiniTestata), mantenendo sempre nascosti i nomi fisici delle chiavi SQL.
2. La query SPARQL completa che il tool MCP può eseguire per estrarre l'intero grafo di navigazione (namespace dei Document, namespace dei DBT, legami interni Master-Detail e legami esterni verso altri Document).

1. Knowledge Graph ERP con gerarchia interna tra DBT (mago:)

Per modellare il fatto che DBT_OrdiniRighe è una tabella figlia (detail) di DBT_OrdiniTestata (master) all'interno dello stesso mago:Ordine, aggiungiamo la proprietà mago:hasDetailDBT (o mago:childOfDBT). Il tool MCP, conoscendo questo legame e i rispettivi namespace, saprà usare i metadati interni di Mago per applicare automaticamente la join Master-Detail.
turtle
@prefix mago: <http://esempio.org> .
@prefix owl: <http://w3.org> .
@prefix rdfs: <http://w3.org> .
@prefix xsd: <http://w3.org> .

# =========================================================
# 1. METAMODELLO
# =========================================================

mago:Object a owl:Class .

mago:Document a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:DBT a owl:Class ;
    rdfs:subClassOf mago:Object .

mago:Field a owl:Class .

mago:namespace a owl:DatatypeProperty ;
    rdfs:domain mago:Object ;
    rdfs:range xsd:string .

mago:description a owl:DatatypeProperty ;
    rdfs:range xsd:string .

# Relazioni strutturali
mago:mappedToDBT a owl:ObjectProperty ;
    rdfs:domain mago:Document ;
    rdfs:range mago:DBT .

mago:hasDetailDBT a owl:ObjectProperty ;
    rdfs:domain mago:DBT ;
    rdfs:range mago:DBT ;
    rdfs:comment "Collega un DBT principale (Master/Testata) a un suo DBT dipendente (Detail/Righe)."@it .

mago:hasField a owl:ObjectProperty ;
    rdfs:domain mago:DBT ;
    rdfs:range mago:Field .

mago:referencesDocument a owl:ObjectProperty ;
    rdfs:domain mago:Field ;
    rdfs:range mago:Document .

# =========================================================
# 2. GRAFO DEI METADATI LOGICI ERP
# =========================================================

# --- Entità Cliente ---
mago:Cliente a mago:Document ;
    mago:namespace "ERP.CRM.Cliente" ;
    mago:description "Anagrafica dei clienti aziendali o privati, inclusi contatti e indirizzi."@it ;
    mago:mappedToDBT mago:DBT_Clienti .

mago:DBT_Clienti a mago:DBT ;
    mago:namespace "DBMS.CRM.AnagraficaClienti" ;
    mago:hasField mago:Cliente_Codice ,
                  mago:Cliente_RagioneSociale ,
                  mago:Cliente_Telefono .

mago:Cliente_Codice a mago:Field ;
    mago:description "Codice identificativo univoco del cliente."@it .

mago:Cliente_RagioneSociale a mago:Field ;
    mago:description "Nome e cognome o denominazione del cliente (es. Mario Rossi)."@it .

mago:Cliente_Telefono a mago:Field ;
    mago:description "Numero di telefono principale del cliente."@it .

# --- Entità Articolo ---
mago:Articolo a mago:Document ;
    mago:namespace "ERP.Magazzino.Articolo" ;
    mago:description "Anagrafica degli articoli, prodotti o servizi gestiti a magazzino e venduti."@it ;
    mago:mappedToDBT mago:DBT_Articoli .

mago:DBT_Articoli a mago:DBT ;
    mago:namespace "DBMS.Magazzino.AnagraficaArticoli" ;
    mago:hasField mago:Articolo_Codice ,
                  mago:Articolo_Descrizione .

mago:Articolo_Codice a mago:Field ;
    mago:description "Codice identificativo univoco dell'articolo (SKU)."@it .

mago:Articolo_Descrizione a mago:Field ;
    mago:description "Descrizione commerciale dell'articolo."@it .

# --- Entità Ordine (Master Testata -> Detail Righe) ---
mago:Ordine a mago:Document ;
    mago:namespace "ERP.Vendite.Ordine" ;
    mago:description "Ordini di vendita effettuati dai clienti, composti da testata e righe di dettaglio."@it ;
    mago:mappedToDBT mago:DBT_OrdiniTestata ,
                     mago:DBT_OrdiniRighe .

mago:DBT_OrdiniTestata a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniTestata" ;
    mago:hasDetailDBT mago:DBT_OrdiniRighe ;
    mago:hasField mago:Ordine_Numero ,
                  mago:Ordine_Data ,
                  mago:Ordine_CodiceCliente .

mago:Ordine_Numero a mago:Field ;
    mago:description "Numero progressivo dell'ordine."@it .

mago:Ordine_Data a mago:Field ;
    mago:description "Data di emissione dell'ordine."@it .

mago:Ordine_CodiceCliente a mago:Field ;
    mago:referencesDocument mago:Cliente ;
    mago:description "Codice del cliente intestatario dell'ordine."@it .

mago:DBT_OrdiniRighe a mago:DBT ;
    mago:namespace "DBMS.Vendite.OrdiniRighe" ;
    mago:hasField mago:Ordine_Riga_CodiceArticolo ,
                  mago:Ordine_Riga_Quantita .

mago:Ordine_Riga_CodiceArticolo a mago:Field ;
    mago:referencesDocument mago:Articolo ;
    mago:description "Codice dell'articolo ordinato nella singola riga."@it .

mago:Ordine_Riga_Quantita a mago:Field ;
    mago:description "Quantità ordinata dell'articolo nella riga."@it .
Usa il codice con cautela.

2. Query SPARQL per il tool MCP (Estrazione del contesto completo)

Supponiamo che l'utente chieda: "Quanti pezzi dell'articolo X ha ordinato Mario Rossi?".
L'LLM individua i campi di interesse (mago:Cliente_RagioneSociale, mago:Articolo_Descrizione, mago:Ordine_Riga_Quantita) e passa al tool MCP i documenti coinvolti (mago:Cliente, mago:Ordine, mago:Articolo).
Il tool MCP esegue questa unica query SPARQL per ottenere tutti i namespace dei DBT e la mappa completa dei collegamenti (sia Master-Detail interni che riferimenti tra Documenti):
sparql
PREFIX mago: <http://esempio.org>

SELECT DISTINCT ?doc ?docNs ?dbt ?dbtNs ?relazioneTipo ?targetNs ?campoPonte
WHERE {
  # I documenti individuati dall'LLM per la richiesta
  VALUES ?doc { mago:Cliente mago:Ordine mago:Articolo }

  ?doc mago:namespace ?docNs ;
       mago:mappedToDBT ?dbt .
  ?dbt mago:namespace ?dbtNs .

  OPTIONAL {
    # Caso A: Legame interno Master -> Detail tra DBT dello stesso Document
    {
      ?dbt mago:hasDetailDBT ?detailDbt .
      ?detailDbt mago:namespace ?targetNs .
      BIND("MASTER_TO_DETAIL_DBT" AS ?relazioneTipo)
      BIND("-" AS ?campoPonte)
    }
    UNION
    # Caso B: Legame esterno tramite Field verso un altro Document
    {
      ?dbt mago:hasField ?campoPonte .
      ?campoPonte mago:referencesDocument ?targetDoc .
      ?targetDoc mago:namespace ?targetNs .
      BIND("FIELD_TO_DOCUMENT" AS ?relazioneTipo)
    }
  }
}
ORDER BY ?doc ?dbt
Usa il codice con cautela.

Output restituito al tool MCP


doc	docNs	dbtNs	relazioneTipo	targetNs	campoPonte
mago:Articolo	ERP.Magazzino.Articolo	DBMS.Magazzino.AnagraficaArticoli	null	null	null
mago:Cliente	ERP.CRM.Cliente	DBMS.CRM.AnagraficaClienti	null	null	null
mago:Ordine	ERP.Vendite.Ordine	DBMS.Vendite.OrdiniTestata	MASTER_TO_DETAIL_DBT	DBMS.Vendite.OrdiniRighe	-
mago:Ordine	ERP.Vendite.Ordine	DBMS.Vendite.OrdiniTestata	FIELD_TO_DOCUMENT	ERP.CRM.Cliente	mago:Ordine_CodiceCliente
mago:Ordine	ERP.Vendite.Ordine	DBMS.Vendite.OrdiniRighe	FIELD_TO_DOCUMENT	ERP.Magazzino.Articolo	mago:Ordine_Riga_CodiceArticolo

Con questa tabella in mano, il tuo motore SQL a basso livello ha tutto ciò che gli serve senza che l'LLM abbia mai visto una sola riga di SQL o un nome fisico di tabella:
• Sa quali DBT caricare dai metadati (AnagraficaClienti, OrdiniTestata, OrdiniRighe, AnagraficaArticoli).
• Sa che OrdiniTestata e OrdiniRighe vanno uniti secondo la relazione nativa Master-Detail di Mago.
• Sa quali campi logici (Ordine_CodiceCliente e Ordine_Riga_CodiceArticolo) fungono da chiavi esterne verso ERP.CRM.Cliente ed ERP.Magazzino.Articolo.

Utente

altro esempio: "trova il numero di telefono di Mario Rossi"

Assistente

Per una richiesta diretta su una singola entità come "trova il numero di telefono di Mario Rossi", il flusso tra LLM e tool MCP è ancora più snello perché non servono join tra documenti diversi.
Ecco come si svolge l'intero processo sul Knowledge Graph mago: che abbiamo definito:

1. Identificazione semantica da parte dell'LLM

L'LLM legge le descrizioni (mago:description) dei nodi del grafo e individua:
• Documento target: mago:Cliente
• Campo per il filtro (WHERE): mago:Cliente_RagioneSociale (valore: "Mario Rossi")
• Campo da estrarre (SELECT): mago:Cliente_Telefono

2. Query SPARQL eseguita dal tool MCP

Il tool MCP riceve dall'LLM i campi richiesti (mago:Cliente_RagioneSociale e mago:Cliente_Telefono) e lancia questa query SPARQL per risolvere i namespace del Document e del DBT sottostante:
sparql
PREFIX mago: <http://esempio.org>

SELECT ?doc ?docNs ?dbt ?dbtNs ?field
WHERE {
  # I campi individuati dall'LLM per filtro e proiezione
  VALUES ?field { mago:Cliente_RagioneSociale mago:Cliente_Telefono }

  ?doc mago:namespace ?docNs ;
       mago:mappedToDBT ?dbt .
  ?dbt mago:namespace ?dbtNs ;
       mago:hasField ?field .
}
Usa il codice con cautela.

Output restituito al tool MCP


doc	docNs	dbt	dbtNs	field
mago:Cliente	ERP.CRM.Cliente	mago:DBT_Clienti	DBMS.CRM.AnagraficaClienti	mago:Cliente_RagioneSociale
mago:Cliente	ERP.CRM.Cliente	mago:DBT_Clienti	DBMS.CRM.AnagraficaClienti	mago:Cliente_Telefono


3. Costruzione deterministica della query SQL (a basso livello)

Il tuo motore a basso livello riceve dal tool MCP un payload pulito con i soli identificativi logici:
• Namespace DBT: "DBMS.CRM.AnagraficaClienti"
• Proiezione: ["mago:Cliente_Telefono"]
• Filtro: {"field": "mago:Cliente_RagioneSociale", "op": "LIKE", "value": "%Mario Rossi%"}
A questo punto il codice interno risolve i metadati fisici del namespace "DBMS.CRM.AnagraficaClienti" (senza alcun intervento dell'LLM) e genera ed esegue la query SQL reale sul DBMS.

Utente

mostra come potrebbe essere il server MCP

Assistente

Ecco un esempio completo, pulito e pronto all'uso di un server MCP in Python (usando la libreria ufficiale mcp con FastMCP e rdflib per interrogare il grafo RDF).

Prerequisiti

Installa le due librerie necessarie:
bash
pip install mcp rdflib
Usa il codice con cautela.

Struttura del progetto

• mago_kg.ttl: il file Turtle con il Knowledge Graph ERP che abbiamo costruito nei passaggi precedenti.
• server_mcp.py: il server MCP che espone i tool all'LLM e dialoga a basso livello con il tuo generatore SQL.

Codice del Server MCP (server_mcp.py)

Questo server espone due tool progettati appositamente per un agente AI:
1. explore_erp_schema: permette all'LLM di cercare i concetti rilevanti (Document e Field) tramite parole chiave senza caricare l'intero grafo nel prompt.
2. query_erp_data: riceve dall'LLM i campi da estrarre, i filtri e i documenti coinvolti; esegue le query SPARQL sul grafo per risolvere i namespace di Document e DBT e i legami di join; infine passa il piano logico al tuo motore SQL a basso livello.
python
from typing import Any
from mcp.server.fastmcp import FastMCP
from rdflib import Graph, Namespace

# 1. Inizializzazione del Server MCP e caricamento del Knowledge Graph
mcp = FastMCP("MagoERP-KnowledgeGraph-Server")

MAGO = Namespace("http://esempio.org")
kg = Graph()
kg.parse("mago_kg.ttl", format="turtle")


# ---------------------------------------------------------
# TOOL 1: Esplorazione semantica dello schema per l'LLM
# ---------------------------------------------------------
@mcp.tool()
def explore_erp_schema(keyword: str) -> list[dict[str, str]]:
    """
    Cerca nel Knowledge Graph dell'ERP i Documenti e i Campi pertinenti
    a una parola chiave (es. 'telefono', 'cliente', 'ordine', 'articolo').
    Restituisce solo concetti logici, senza dettagli fisici del database.
    """
    sparql_query = """
    PREFIX mago: <http://esempio.org>

    SELECT DISTINCT ?doc ?docDesc ?dbt ?field ?fieldDesc
    WHERE {
      ?doc a mago:Document ;
           mago:description ?docDesc ;
           mago:mappedToDBT ?dbt .
      ?dbt mago:hasField ?field .
      ?field mago:description ?fieldDesc .

      FILTER(
        CONTAINS(LCASE(STR(?doc)), LCASE($kw)) ||
        CONTAINS(LCASE(?docDesc), LCASE($kw)) ||
        CONTAINS(LCASE(STR(?field)), LCASE($kw)) ||
        CONTAINS(LCASE(?fieldDesc), LCASE($kw))
      )
    }
    """
    results = kg.query(sparql_query, initBindings={"kw": keyword})

    output = []
    for row in results:
        output.append({
            "document": row.doc.split("#")[-1],
            "document_description": str(row.docDesc),
            "field": row.field.split("#")[-1],
            "field_description": str(row.fieldDesc),
        })
    return output


# ---------------------------------------------------------
# TOOL 2: Risoluzione SPARQL + Esecuzione SQL a basso livello
# ---------------------------------------------------------
@mcp.tool()
def query_erp_data(
    documents: list[str],
    select_fields: list[str],
    filters: list[dict[str, str]]
) -> dict[str, Any]:
    """
    Risolve i namespace di Document e DBT e i percorsi di join tramite SPARQL,
    quindi invoca il motore SQL a basso livello per eseguire la query.

    Args:
        documents: Lista di nomi Document (es. ["Cliente"] oppure ["Ordine", "Cliente"])
        select_fields: Lista di Field da estrarre (es. ["Cliente_Telefono"])
        filters: Lista di filtri (es. [{"field": "Cliente_RagioneSociale", "op": "LIKE", "value": "Mario Rossi"}])
    """
    # A. Risolviamo i namespace dei DBT per tutti i campi richiesti (SELECT + WHERE)
    all_fields = set(select_fields + [f["field"] for f in filters])
    values_fields = " ".join(f"mago:{f}" for f in all_fields)

    sparql_fields = f"""
    PREFIX mago: <http://esempio.org>
    SELECT ?field ?dbtNs ?docNs
    WHERE {{
      VALUES ?field {{ {values_fields} }}
      ?doc mago:namespace ?docNs ;
           mago:mappedToDBT ?dbt .
      ?dbt mago:namespace ?dbtNs ;
           mago:hasField ?field .
    }}
    """
    field_mappings = {}
    for row in kg.query(sparql_fields):
        f_name = row.field.split("#")[-1]
        field_mappings[f_name] = {
            "document_namespace": str(row.docNs),
            "dbt_namespace": str(row.dbtNs)
        }

    # B. Se ci sono più documenti (es. Ordine + Cliente), estraiamo i ponti di join
    join_paths = []
    if len(documents) > 1:
        values_docs = " ".join(f"mago:{d}" for d in documents)
        sparql_joins = f"""
        PREFIX mago: <http://esempio.org>
        SELECT DISTINCT ?sourceDbtNs ?relType ?targetNs ?bridgeField
        WHERE {{
          VALUES ?doc {{ {values_docs} }}
          ?doc mago:mappedToDBT ?dbt .
          ?dbt mago:namespace ?sourceDbtNs .

          {{
            ?dbt mago:hasDetailDBT ?detailDbt .
            ?detailDbt mago:namespace ?targetNs .
            BIND("MASTER_TO_DETAIL_DBT" AS ?relType)
            BIND("" AS ?bridgeField)
          }}
          UNION
          {{
            ?dbt mago:hasField ?bf .
            ?bf mago:referencesDocument ?targetDoc .
            ?targetDoc mago:namespace ?targetNs .
            BIND("FIELD_TO_DOCUMENT" AS ?relType)
            BIND(STRAFTER(STR(?bf), "#") AS ?bridgeField)
          }}
        }}
        """
        for row in kg.query(sparql_joins):
            join_paths.append({
                "source_dbt_namespace": str(row.sourceDbtNs),
                "relation_type": str(row.relType),
                "target_namespace": str(row.targetNs),
                "bridge_field": str(row.bridgeField) or None
            })

    # C. Costruzione del piano logico per il tuo motore SQL interno
    logical_plan = {
        "field_mappings": field_mappings,
        "select": select_fields,
        "filters": filters,
        "joins": join_paths
    }

    # D. Invocazione del tuo motore SQL a basso livello (nascosto all'LLM)
    sql_result = execute_low_level_sql_engine(logical_plan)

    return {
        "status": "success",
        "data": sql_result
    }


def execute_low_level_sql_engine(logical_plan: dict[str, Any]) -> list[dict[str, Any]]:
    """
    QUI SI COLLEGA IL TUO MOTORE A BASSO LIVELO:
    1. Legge i 'dbt_namespace' (es. 'DBMS.CRM.AnagraficaClienti') dal tuo repository metadati Mago.
    2. Risolve nomi reali di tabelle, colonne e chiavi PK/FK.
    3. Genera ed esegue la query SQL parametrizzata sul DBMS.
    """
    # Simulazione di risposta per l'esempio "trova il numero di telefono di Mario Rossi"
    return [
        {"Cliente_RagioneSociale": "Mario Rossi", "Cliente_Telefono": "+39 010 1234567"}
    ]


if __name__ == "__main__":
    mcp.run()
Usa il codice con cautela.

Flusso operativo passo-passo (es. "Trova il numero di telefono di Mario Rossi")

1. Discovery: L'LLM chiama explore_erp_schema(keyword="telefono") e explore_erp_schema(keyword="cliente"). Il server restituisce i nodi logici Cliente, Cliente_RagioneSociale e Cliente_Telefono.
2. Esecuzione: L'LLM chiama query_erp_data:json
{
  "documents": ["Cliente"],
  "select_fields": ["Cliente_Telefono"],
  "filters": [
    {"field": "Cliente_RagioneSociale", "op": "LIKE", "value": "Mario Rossi"}
  ]
}
Usa il codice con cautela.
3. Risoluzione interna: Il server MCP lancia la query SPARQL su mago_kg.ttl, ottiene dbt_namespace = "DBMS.CRM.AnagraficaClienti", lo passa a execute_low_level_sql_engine() che traduce in SQL sicuro ed esegue la query.
4. Risposta: L'LLM riceve solo i dati risultanti e risponde all'utente finale in linguaggio naturale.

<FollowUp>
Se vuoi, posso preparare anche due file separati pronti all'uso (**`mago_kg.ttl`** e **`server_mcp.py`**) oppure aggiungere un file **`README.md`** con le istruzioni di avvio e configurazione per il tuo client MCP.
</FollowUp>

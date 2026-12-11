---
title: "High order engineering"
author:
  - "Federico Caprari (github.com/korsmakolnikov)"
  - "Filippo Minutella"
date: "dicembre 2026"
lang: it-IT
---

# Come ti odio, AI

## Storia di una fotografia

- Come faceva Eugene Smith? 
- Sul web una pletora di informazioni sbagliate e io lo chiedo all'AI
- Così ti supero un bias

::: notes
- Sono un fotografo: solo analogico e, per scelta, solo bianco e nero.
- Quest'anno è nato mio figlio. Durante la gravidanza capisco di avere un
  problema: la pellicola rende poco quando la luce manca davvero.
- Come avere foto "vere", materiche, nella luce fioca dell'ospedale?
- Come fotografare mio figlio che dorme nel suo primo giorno di vita?
- Come faceva W. Eugene Smith a fotografare con pochissima luce, senza luce
  artificiale?
- Decido di chiedere all'AI: comincia una delle collaborazioni più grandi della
  mia vita.
- Abbiamo discusso l'attrezzatura, la formulazione chimica degli sviluppi, la
  scelta delle pellicole: per tutta la mia fotografia.
- Non mi ha solo aiutato con le foto di mio figlio.
:::

## L'AI vs internet: 1 a 0

- L'ordine di chi impara
- Ma sceglie lei cosa includere

::: notes
- L'AI è un nuovo veicolo di diffusione della conoscenza.
- Batte internet 1 a 0: le informazioni arrivano nell'ordine in cui vanno
  consumate, non in quello deciso da chi le pubblica.
- Così i tempi di ricerca si azzerano, al netto della raccolta delle
  informazioni.
- Il limite: raccoglierle tutte. Quando cerca per te, decide lei cosa
  includere.
:::

## Elogio dell'ozio

:::::: columns
::: column
- 9 donne incinte non fanno un figlio in un mese
- Uncle Bob e l'ingiusta spartizione della ricchezza e del lavoro di Russell
- Efficienza
- Efficacia
:::
::: column
![](images/russell-1954.jpg)
:::
::::::

::: notes
- Bertrand Russell, "Elogio dell'ozio" (1932): già con la tecnica del suo tempo
  si sarebbe potuto lavorare quattro ore al giorno, e il tempo libero avrebbe
  dato spazio all'arte, alla scienza, alla vita.
- Il paradosso delle spille: una macchina raddoppia la produttività. Invece di
  lavorare tutti la metà, metà dei lavoratori resta senza lavoro e l'altra metà
  continua a lavorare troppo.
- Il tempo libero non lo regala la tecnologia: è una scelta su come
  distribuire il lavoro.
- Quell'epoca non si è mai realizzata: la produttività è cresciuta enormemente,
  l'orario di lavoro molto meno. Si passa quasi tutto il tempo a lavorare, non a
  vivere.
- Con gli LLM ne abbiamo di nuovo l'occasione. Un detto dei cristiani
  americani: "Siamo tutti pastori". Come verrà usata questa tecnologia dipende
  anche dal contributo degli ingegneri.
- Il costo non è trascurabile. Prima degli LLM l'impatto energetico del
  software era percepito come tale: poche tecnologie energeticamente intensive,
  usate da pochi (le big tech, qualche blockchain).
- È il classico "la mia macchina inquina poco": distrae dal problema vero, che
  la mia macchina è una, più le altre centomila del quartiere. Con gli LLM il
  problema è di massa.
:::

# Un problema di ingegneria

## "Un problema ingegneristico"

- Il mio Engineering Manager
- Un backender del legacy

::: notes
- Il mio Engineering Manager: un ML engineer, con la missione di
  portare gli LLM in produzione.
- La frase che lascia di stucco: "La programmazione agentica è un problema
  ingegneristico".
- E per farlo vuole backender, specializzato nella modernizzazione
  delle applicazioni legacy: il punto di vista di questo talk.
:::

## Disambiguiamo

- Agentic Workflow
- Agent
- Agentic SDLC
- SDLC Workflow ?

[Anthropic, "Building effective agents"](https://www.anthropic.com/research/building-effective-agents)

::: notes
- "Agentico" copre tre cose diverse.
- Workflow: un'applicazione deterministica, interrotta da interrogazioni a un
  LLM o a un altro modello computazionale. Applicazioni semi-deterministiche:
  una definizione più ampia.
- Applicazione agentica: scritta quasi tutta di prompt. Il deterministico è
  solo l'infrastruttura, per esempio i server MCP che espongono gli strumenti;
  sul layer deterministico c'è poca logica, o nessuna. Torna nell'ultima
  slide.
- SDLC agentico: non una categoria a sé. Un coding agent è la specializzazione
  di un agent o di un workflow (beck è un workflow), in locale o in CI, con il
  solo scopo di scrivere e mantenere il codice.
- Per Anthropic ("Building effective agents", Erik Schluntz e Barry Zhang, 19
  dicembre 2024) i workflow sono sistemi in cui LLM e strumenti sono
  orchestrati da percorsi di codice predefiniti; gli agenti, sistemi in cui
  gli LLM dirigono da sé i propri processi e l'uso degli strumenti. Entrambi
  sono "sistemi agentici".
:::

## Disambiguiamo

![](build/diagrams/three-kinds.png)

## Double loop learning sugli agenti

- Correggi la regola, non l'errore
- Il termostato

::: notes
- Chris Argyris: nel primo anello correggi l'errore; nel secondo ti chiedi se
  è giusta la regola che lo ha prodotto.
- L'esempio classico è il termostato: accendere il riscaldamento sotto i 20
  gradi è un anello solo; chiedersi se 20 gradi sono la temperatura giusta è il
  secondo.
- Applicato agli agenti: un agente controlla ogni turno degli altri e registra
  le violazioni delle loro regole.
- Un secondo agente ne ricava le modifiche ai file degli agenti; l'utente le
  approva, e il run successivo parte dalle regole nuove.
- Un errore che si ripete non si corregge a mano ogni volta: si corregge
  l'istruzione che lo produce.
:::

## Double loop learning sugli agenti

![](build/diagrams/double-loop.png)

## Un approccio deterministico

- Ridurre il più possibile a un problema deterministico
- L'LLM fa il resto

::: notes
- La prima intuizione: imporre al coding agent il TDD, le tre leggi di Uncle
  Bob.
- La seconda, dopo un hackathon interno: ridurre il problema il più possibile a
  un problema deterministico, e riempire i buchi con un LLM.
- Chi corregge i problemi modificando i prompt a mano ci passa il tempo.
- Con il double loop learning (slide precedente) i prompt migliorano da soli, con
  un intervento umano minimo: resta il tempo per ragionare.
:::

## Pattern base di code mode

![](build/diagrams/deterministic-first.png)

::: notes
- Il pattern di base: un evento lo gestisce prima il codice deterministico;
  quando non basta passa a un agente piccolo (Haiku), e solo per ultimo
  all'utente.
- È il "code mode": il codice legge tutto, all'LLM arriva solo ciò che serve.
- Un esempio: l'output dei test. L'agente non lo legge mai: beck legge il
  report XML (JUnit) con un parser deterministico e gli passa un summary JSON,
  `ALL_OK` o i soli test che falliscono.
- Se il report manca, un piccolo agente (Haiku) riassume l'output; nei pilot
  non è mai servito.
- Lo stesso pattern torna nella parte 3, con il code mode di Uber.
:::

## JSON in, JSON out, agenti puri

- Un LLM come funzione pura
- I/O validato da uno schema
- Contesti ridotti, più efficienza e più efficacia

::: notes
- La differenza più grande: dati strutturati al posto della prosa.
- In produzione ci sono già casi con input e output strutturati in JSON.
- Ogni messaggio si valida con un JSON Schema; se è sbagliato torna all'agente
  che l'ha prodotto.
- L'esperienza dice che gli LLM gestiscono meglio un input strutturato, e un
  output strutturato è più facile da gestire per chi lo riceve.
- Ogni agente riceve solo la fetta del problema che gli serve, e non tiene
  stato fra un turno e l'altro.
- La versione estrema: zero tool. Le azioni passano al layer applicativo, che
  interpreta l'output con più garanzie di sicurezza.
- Un LLM diventa una funzione pura: entra JSON, esce JSON, frutto di una
  decisione.
:::

## JSON in, JSON out, agenti puri

![](build/diagrams/json-in-out.png)

## L'architettura come dato

- Dall'ADL alla spec
- Le fitness function

::: notes
- Il primo DSL: l'ADL di Neal Ford e Mark Richards, come base dati per la
  struttura del codice.
- Un agente di front-end intervista l'utente per delimitare l'area d'impatto,
  poi ricava l'architettura dal brownfield, o aiuta a scriverla.
- L'architettura è una gerarchia di componenti, con le asserzioni sulle
  dipendenze.
- Un agente, ford, ne ricava lo scaffold e le fitness function di base, che
  consolidano l'architettura definita.
- Fondamentale nel brownfield: non si costruisce un bounded context nuovo, si
  lavora su bounded context esistenti, di altri team.
- Poi l'ADL è stato sostituito da una "spec" dell'architettura, con le stesse
  caratteristiche della domain spec: in particolare un id univoco per ogni
  nodo, che i test e gli agenti citano.
:::

## L'architettura come dato

![](build/listings/example-2-7.png)

## Il dominio come dato

- Invarianti e proprietà
- Dove e cosa testare

::: notes
- La domain spec: un dialetto YAML, inventato quasi da zero, che descrive un
  dominio. Non esiste un formato standard per questo; esistono solo formati
  di singoli progetti.
- L'agente hughes (da John Hughes, coautore di QuickCheck) aiuta a ricavare le
  invarianti e le proprietà del dominio.
- Di questi agenti solo ford scrive codice, e solo le fitness function: in una
  sola cartella, perché i test architetturali stanno in una cartella
  dedicata in ogni applicazione.
- Insieme, le due spec automatizzano il lavoro di chi scrive il codice: la
  struttura dice dove testare, invarianti e proprietà dicono cosa.
:::

## Il dominio come dato

![](build/diagrams/specs.png)

## Il dominio come dato

![](build/listings/example-2-8.png)

## Il TDD lo verifica il codice

- Le tre leggi del Test Driven Development di Uncle Bob
- Il rosso e il verde, il blu, verificati

::: notes
- Le tre leggi del TDD di Robert C. Martin: niente codice di produzione senza
  un test che fallisce; del test, solo quanto basta a fallire (non compilare è
  fallire); del codice, solo quanto basta a passare.
- Per un agente sono un recinto: a ogni passo un solo test rosso, e l'output
  si verifica contro quel test.
- Molti fanno scrivere i test agli agenti; pochi verificano il ciclo. Qui il
  rosso e il verde non li dichiara l'agente: li verifica il codice, su
  un'esecuzione dei test fresca.
- unclebob porta i test al verde; la review guarda una breve checklist:
  principi SOLID, time complexity, idiomaticità del codice.
:::

## Il TDD lo verifica il codice

![](build/diagrams/tdd.png)

## Minime

- PR in completa autonomia
- Ma lento e costoso

::: notes
- Il coding agent, raffinato nel tempo, diventa complesso.
- Apre e chiude una PR quasi da solo; in review i colleghi non distinguono il
  codice dell'agente da quello di una persona.
- Il prezzo: è lento, e fuori dal lavoro il costo in token si rivela molto
  alto.
- Si applica lo stesso pattern: cosa del problema si risolve in modo
  deterministico?
- La risposta: via la fase blu del TDD, una review per componente, e via
  l'orchestratore LLM.
- Resta un agente di front-end, l'interfaccia verso un server che accetta
  comandi deterministici: beck.
:::

## Minime

![](build/diagrams/minime-agents.png)

## Il grafo e l'event sourcing

- Le spec popolano un grafo
- Ogni evento si riesegue

::: notes
- Si passa a un vero database: le spec restano, ma come input iniziale.
- L'agente di front-end aiuta a ricavarle, e da lì si popola un database
  locale.
- Per analizzare i crash, e per i benchmark e gli A/B test, serve la
  rieseguibilità: event sourcing, un pattern ben noto nel lavoro di tutti i
  giorni.
- Tutto passa da beck, il sistema deterministico: gli eventi sono l'unica fonte
  di verità. Anche i crash diventano eventi.
- L'agente di front-end legge gli eventi per capire i problemi al volo.
- Ogni prompt si può rieseguire più volte, e misurarne il consumo nel
  dettaglio: benchmark e A/B test sugli agenti, non a sensazione.
- L'unica proiezione è un grafo, scomposto in tabelle, da cui nasce l'input
  strutturato degli agenti: sempre JSON validato.
:::

## Il grafo e l'event sourcing

![](build/diagrams/beck-flow.png)

## Il grafo e l'event sourcing

![](build/diagrams/event-sourcing.png)

## Meno contesto, più parallelismo

- Un nodo, un agente
- I nodi in parallelo

::: notes
- L'orchestratore deterministico tiene il grafo in sync con il codice.
- Ogni agente lavora su un nodo: il contesto di unclebob si riduce a un
  singolo test in un punto preciso del codice, e alla sua implementazione in
  un altro punto preciso.
- Il contesto più ampio resta quello del reviewer, martin, che però non tocca
  più il codice: scrive note per unclebob, che ci lavora con il contesto
  ridotto.
- Il grafo non riduce solo il contesto: il lavoro per nodo è parallelizzabile,
  e gli agenti partono in parallelo. Senza grafo non si può fare.
- Anche Uber ci è arrivata: un grafo dell'organizzazione e dell'operatività
  (servizi, dipendenze, proprietari, convenzioni) permette agli agenti la
  discovery, invece di leggere infrastruttura, database e codice.
- Uber non ha detto come tiene il grafo in sync con l'organizzazione; qui lo
  tiene in sync l'orchestratore, a ogni commit.
:::

## Meno contesto, più parallelismo

![](build/diagrams/architecture-units.png)

## Non un grande LLM: un grande sistema

- Token: dal 56 al 93 % in meno
- Meno, con la complessità

::: notes
- Le applicazioni di controllo, rifatte con beck e confrontate con il vecchio
  workflow: hello world costa il 7 % dei token, ping/pong fra il 31 e il 44 %.
  Un risparmio dal 56 al 93 %.
- Il risparmio cala con la complessità, ma resta significativo.
- I numeri sono onesti: contro il proprio workflow precedente, con i run
  falliti archiviati, corretti e rifatti da zero.
- L'obiettivo: far rendere allo stesso modo anche i modelli più piccoli.
  Alcuni run con unclebob e martin su Sonnet hanno prodotto programmi
  funzionanti; Sonnet al posto di unclebob è il prossimo passo da misurare.
:::

# Principi

## Strade diverse, stesse conclusioni

- Uber, Anthropic, beck
- Meno contesto, più codice o (Code Mode)

::: notes
- Chi lavora con gli stessi vincoli (costo dei token, finestra di contesto,
  affidabilità) arriva alle stesse soluzioni. Un ingegnere da solo e Uber,
  indipendentemente: è una conferma.
- Anthropic: la soluzione più semplice possibile, e più complessità solo quando
  migliora i risultati in modo dimostrabile.
- Uber ("Agentic SDLC at Uber", Uday Kiran Medisetty e Adam Huda, AI Engineer
  World's Fair 2026): i risultati degli strumenti si elaborano fuori dal
  contesto del modello, e al modello torna solo ciò che serve. "Python sees the
  full payload; the model receives the selected fields." Oltre 1.000 tool MCP,
  oltre il 40 % di risparmio su tutta la flotta.
- beck fa lo stesso con i test: l'agente non legge mai il loro output. beck
  legge il report XML (JUnit) e gli passa un summary JSON, `ALL_OK` o i soli
  test che falliscono; se il report manca, un piccolo agente (Haiku) fa il
  summary.
- Nei rerun dei pilot l'output dei test lanciati da unclebob sarebbe stato di
  circa 150.000 token (alien-attack); il summary ne pesa 5.000. Il risparmio
  diretto è fra l'1 e il 5 % dei token di unclebob: un minimo, perché l'output
  resterebbe nel contesto e verrebbe riletto a ogni messaggio successivo.
- Dal talk di Uber: oltre il 70 % delle pull request coinvolge agenti, locali o
  nel cloud; le righe di codice per ingegnere sono raddoppiate in un anno;
  oltre 250 migrazioni automatiche, su nove milioni di righe.
- I sei blocchi: Model Gateway, MCP Gateway, DevPods, Agent Skills, Context
  Graph, Cortana (l'assistente interno).
- Cautela: sono metriche di adozione e di volume, non di qualità del software.
:::

## Strade diverse, stesse conclusioni

![](build/diagrams/code-mode.png)

## Primo principio

- Test, di ogni tipo
- Misure misure misure: observability first!
- Approccio deterministico (code mode), l'artista precedentemente noto come KISS

::: notes
- Vincola l'agente con i test, e verifica il ciclo con il codice.
- Misura tutto (token, tempi, eventi): i benchmark e gli A/B test, non le
  sensazioni, dicono se un cambiamento migliora.
- Prima il deterministico: l'LLM riempie i buchi.
:::

## Secondo principio

- I/O strutturato
- Approccio no tools

::: notes
- Tratta gli agenti come funzioni: I/O strutturato, validato da uno schema.
- Zero tool: le azioni passano al codice, che interpreta l'output con più
  garanzie di sicurezza.
:::

## Terzo principio

- Double loop sui prompt
- Double loop sul codice

::: notes
- Double loop learning: correggi la regola, non solo l'errore.
- Non scrivere prompt: falli distillare da un agente di front-end, con cui si
  dialoga (in minime, kent).
- Sul codice vale lo stesso: un difetto che si ripete si corregge nella regola
  che lo produce.
- Il metodo conta più del modello: la domanda non è quale modello rende
  meglio, ma come far rendere tutti i modelli allo stesso modo.
:::

## Tutto prompt è un antipattern

- Applicazione più agentica possibile: un antipattern
- se l'applicazione è anemica: code smell

::: notes
- L'applicazione agentica, scritta quasi tutta di prompt, è un antipattern.
- La logica va il più possibile nel codice deterministico: lì si testa, si
  verifica, costa poco.
- L'LLM resta dove serve davvero: dove il codice non basta.
- È il consiglio di Anthropic letto da un ingegnere: la soluzione più semplice,
  e la complessità solo quando migliora i risultati.
:::

# Bonus track

## Fotografo, fabbro, falegname

- Claude e FreeCAD
- Dal progetto all'ordine

::: notes
- Non è l'inizio di una barzelletta.
- Claude, collegato a un server MCP che espone l'API di FreeCAD, ha progettato
  uno scaffale, dei supporti per le ringhiere e un'impugnatura su misura per
  una macchina fotografica pesante.
- Per lo scaffale, le developer API di eBay hanno trasformato la distinta dei
  pezzi in un preventivo, e poi in un ordine di legname secondo i tagli del
  fornitore scelto.
- Per i supporti delle ringhiere, il costo è sceso di mille euro rispetto al
  progetto iniziale di un geometra.
:::

# Chiusura

## Bibliografia

- [Russell, "In Praise of Idleness"](https://harpers.org/archive/1932/10/in-praise-of-idleness/)
- [Anthropic, "Building effective agents"](https://www.anthropic.com/research/building-effective-agents)
- [Argyris, "Double Loop Learning"](https://hbr.org/1977/09/double-loop-learning-in-organizations)
- [Uber, "Agentic SDLC at Uber"](https://www.youtube.com/watch?v=17-YSUHo6Lk)

::: notes
- Le risorse citate nel talk, nell'ordine in cui compaiono: prima le idee,
  poi (slide successiva) l'ingegneria.
- Le slide restano a disposizione: i link si aprono dal deck.
:::

## Bibliografia: l'ingegneria

- [Richards e Ford, ADL](https://www.developertoarchitect.com/downloads/adl-ref.pdf)
- [Uncle Bob, "The Three Rules of TDD"](http://butunclebob.com/ArticleS.UncleBob.TheThreeRulesOfTdd)
- [Fowler, "Refactoring"](https://martinfowler.com/books/refactoring.html)
- [Fowler, "Event Sourcing"](https://martinfowler.com/eaaDev/EventSourcing.html)
- [beck](https://github.com/korsmakolnikov/beck)

::: notes
- I mattoni di beck: l'ADL, il TDD, il refactoring, l'event sourcing.
- E beck stesso, pubblico su GitHub.
:::

## Grazie

- Domande?
- github.com/korsmakolnikov/beck

::: notes
- Grazie a tutti.
- Il codice di beck è pubblico: chi vuole provarlo parta dal README.
:::

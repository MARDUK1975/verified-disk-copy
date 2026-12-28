# Verified Disk Copy

[English](../README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Italiano** · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

![Animazione pixel: i file vengono copiati, ognuno viene controllato e quello danneggiato viene copiato di nuovo](demo.gif)

Hai copiato un disco pieno di foto e ricordi. È arrivato tutto intatto? Questo piccolo programma copia una cartella o un disco intero, poi rilegge la copia e controlla ogni file.

## Come si usa

1. Installa [Python](https://www.python.org/downloads/) 3.8 o successivo e scarica `verified_copy.py`.
2. Esegui questo e rispondi alle domande, che sono in inglese. Scegli 1 per copiare e scrivi `yes` per iniziare:

   ```
   python verified_copy.py
   ```

3. Alla fine, espelli il disco di destinazione e ricollegalo. Così il controllo legge il disco e non la memoria del computer.
4. Eseguilo di nuovo e scegli 2 per verificare.

### Se preferisci i comandi

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## Che cosa significa il risultato

- `VERIFIED`: tutti i file copiati sono intatti.
- `NOT VERIFIED`: qualcosa manca, è danneggiato o non è stato letto. Il rapporto dice quali file.
- `STOPPED`: non è riuscito a continuare. Il messaggio dice perché.

## Che cosa promette

- Legge soltanto l’originale. Non lo modifica e non lo cancella mai.
- Non sostituisce e non cancella mai file nella destinazione. Una copia danneggiata viene spostata in `_verified-copy/set-aside`.
- Puoi fermarlo, o può mancare la corrente: con lo stesso comando riprende da dove era.
- I registri e il rapporto restano in `_verified-copy`, dentro la copia. Contengono i nomi dei tuoi file.
- Non usa Internet.

## Prima di fidarti

- **Non cancellare l’originale perché hai una sola copia.** Conservane almeno due, in luoghi diversi.
- Se un disco fa rumori strani, si scollega o dà errori di lettura, non usare questo programma. Leggerlo può peggiorarlo: chiedi aiuto a un professionista.
- Non tiene sincronizzate due cartelle. Se un originale cambia in seguito, ti avvisa e non tocca la vecchia copia.
- Conserva contenuto, nomi e data di modifica. Non conserva permessi, data di creazione né collegamenti; quelli saltati compaiono nel rapporto.
- Centinaia di migliaia di file piccoli possono richiedere molte ore.
- Provato su Windows 11 e Linux con 18 test che danneggiano le copie di proposito. Non provato su macOS.

## Eseguire i test

```
python -m unittest -v
```

## Crediti

Codice e documentazione scritti da Claude, un modello di IA di Anthropic.

## Licenza

[MIT](../LICENSE)

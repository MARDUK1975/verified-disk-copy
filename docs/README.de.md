# Verified Disk Copy

[English](../README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · **Deutsch** · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

![Pixel-Animation: Dateien werden kopiert, jede wird geprüft und eine beschädigte erneut kopiert](demo.gif)

Du hast eine Festplatte voller Fotos und Erinnerungen kopiert. Ist alles unversehrt angekommen? Dieses kleine Programm kopiert einen Ordner oder eine ganze Festplatte, liest die Kopie danach erneut und prüft jede Datei.

## Verwendung

1. Installiere [Python](https://www.python.org/downloads/) 3.8 oder neuer und lade `verified_copy.py` herunter.
2. Starte dies und beantworte die Fragen auf Englisch. Wähle 1 zum Kopieren und tippe `yes`, um zu beginnen:

   ```
   python verified_copy.py
   ```

3. Wirf danach das Ziellaufwerk aus und schließe es wieder an. So liest die Prüfung das Laufwerk und nicht den Arbeitsspeicher.
4. Starte das Programm erneut und wähle 2 zum Prüfen.

### Falls du Befehle bevorzugst

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## Was das Ergebnis bedeutet

- `VERIFIED`: Alle kopierten Dateien sind unversehrt.
- `NOT VERIFIED`: Etwas fehlt, ist beschädigt oder war nicht lesbar. Der Bericht nennt die Dateien.
- `STOPPED`: Es ging nicht weiter. Die Meldung nennt den Grund.

## Was es verspricht

- Es liest das Original nur. Es ändert oder löscht es nie.
- Es überschreibt oder löscht nie Dateien am Ziel. Eine beschädigte Kopie wird nach `_verified-copy/set-aside` verschoben.
- Du kannst es anhalten, oder der Strom fällt aus: Derselbe Befehl macht dort weiter, wo es war.
- Aufzeichnungen und Bericht bleiben in `_verified-copy` innerhalb der Kopie. Sie enthalten deine Dateinamen.
- Es verwendet kein Internet.

## Bevor du dich darauf verlässt

- **Lösche das Original nicht, nur weil es eine Kopie gibt.** Bewahre mindestens zwei an verschiedenen Orten auf.
- Wenn ein Laufwerk klackert, sich trennt oder Lesefehler zeigt, verwende dies nicht. Lesen kann es verschlimmern: Hol dir professionelle Hilfe.
- Es hält zwei Ordner nicht synchron. Ändert sich ein Original später, meldet es das und lässt die alte Kopie in Ruhe.
- Es erhält Inhalte, Namen und Änderungsdatum. Rechte, Erstellungsdatum und Verknüpfungen bleiben nicht erhalten; übersprungene Links stehen im Bericht.
- Hunderttausende kleine Dateien können viele Stunden dauern.
- Getestet unter Windows 11 und Linux mit 18 Tests, die Kopien absichtlich beschädigen. Unter macOS nicht getestet.

## Tests ausführen

```
python -m unittest -v
```

## Mitwirkende

Code und Dokumentation wurden von Claude geschrieben, einem KI-Modell von Anthropic.

## Lizenz

[MIT](../LICENSE)

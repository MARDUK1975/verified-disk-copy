# Verified Disk Copy

[English](../README.md) · **Español** · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

![Animación pixel: los archivos se copian, se revisa cada uno y el dañado se copia de nuevo](demo.gif)

Copiaste un disco lleno de fotos y recuerdos. ¿Llegó todo bien? Este pequeño programa copia una carpeta o un disco completo, y después vuelve a leer la copia y revisa cada archivo.

## Cómo se usa

1. Instala [Python](https://www.python.org/downloads/) 3.8 o más nuevo y descarga `verified_copy.py`.
2. Ejecuta esto y responde las preguntas, que están en inglés. Elige 1 para copiar y escribe `yes` para empezar:

   ```
   python verified_copy.py
   ```

3. Al terminar, expulsa el disco de destino y vuelve a conectarlo. Así se revisa el disco y no la memoria del computador.
4. Ejecútalo de nuevo y elige 2 para verificar.

### Si prefieres comandos

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## Qué significa el resultado

- `VERIFIED`: todos los archivos copiados están intactos.
- `NOT VERIFIED`: algo falta, está dañado o no se pudo leer. El informe dice qué archivos.
- `STOPPED`: no pudo seguir. El mensaje dice por qué.

## Lo que promete

- Solo lee el original. Nunca lo cambia ni lo borra.
- Nunca reemplaza ni borra archivos en el destino. Una copia dañada se mueve a `_verified-copy/set-aside`.
- Puedes detenerlo, o puede cortarse la luz: con el mismo comando sigue donde iba.
- Los registros y el informe quedan en `_verified-copy`, dentro de la copia. Contienen los nombres de tus archivos.
- No usa internet.

## Antes de confiar

- **No borres el original por tener una sola copia.** Guarda al menos dos, en lugares distintos.
- Si un disco suena raro, se desconecta o da errores de lectura, no uses esto. Leerlo puede empeorarlo: pide ayuda profesional.
- No mantiene dos carpetas iguales. Si un original cambia después, te avisa y no toca la copia anterior.
- Conserva el contenido, los nombres y la fecha de modificación. No conserva permisos, fecha de creación ni enlaces; los enlaces omitidos aparecen en el informe.
- Cientos de miles de archivos pequeños pueden tardar muchas horas.
- Probado en Windows 11 y Linux con 18 pruebas que dañan copias a propósito. Sin probar en macOS.

## Ejecutar las pruebas

```
python -m unittest -v
```

## Créditos

Código y documentación escritos por Claude, un modelo de IA de Anthropic.

## Licencia

[MIT](../LICENSE)

# Verified Disk Copy

[English](../README.md) · [Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

![Animação em pixel art: os arquivos são copiados, cada um é verificado e o danificado é copiado de novo](demo.gif)

Você copiou um disco cheio de fotos e lembranças. Chegou tudo intacto? Este pequeno programa copia uma pasta ou um disco inteiro e depois relê a cópia e confere cada arquivo.

## Como usar

1. Instale o [Python](https://www.python.org/downloads/) 3.8 ou mais recente e baixe `verified_copy.py`.
2. Execute isto e responda às perguntas, que estão em inglês. Escolha 1 para copiar e digite `yes` para começar:

   ```
   python verified_copy.py
   ```

3. Ao terminar, ejete o disco de destino e conecte-o de novo. Assim a verificação lê o disco, e não a memória do computador.
4. Execute de novo e escolha 2 para verificar.

### Se preferir comandos

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## O que significa o resultado

- `VERIFIED`: todos os arquivos copiados estão intactos.
- `NOT VERIFIED`: algo falta, está danificado ou não pôde ser lido. O relatório diz quais arquivos.
- `STOPPED`: não pôde continuar. A mensagem diz por quê.

## O que ele promete

- Só lê o original. Nunca o altera nem apaga.
- Nunca substitui nem apaga arquivos no destino. Uma cópia danificada é movida para `_verified-copy/set-aside`.
- Você pode pará-lo, ou a energia pode cair: com o mesmo comando ele continua de onde estava.
- Os registros e o relatório ficam em `_verified-copy`, dentro da cópia. Eles contêm os nomes dos seus arquivos.
- Não usa a internet.

## Antes de confiar

- **Não apague o original por ter uma única cópia.** Guarde pelo menos duas, em lugares diferentes.
- Se um disco faz ruídos estranhos, desconecta ou dá erros de leitura, não use isto. Ler pode piorar: procure ajuda profissional.
- Não mantém duas pastas sincronizadas. Se um original mudar depois, ele avisa e não toca na cópia antiga.
- Preserva conteúdo, nomes e data de modificação. Não preserva permissões, data de criação nem links; os links ignorados aparecem no relatório.
- Centenas de milhares de arquivos pequenos podem levar muitas horas.
- Testado no Windows 11 e no Linux com 18 testes que danificam cópias de propósito. Não testado no macOS.

## Executar os testes

```
python -m unittest -v
```

## Créditos

Código e documentação escritos por Claude, um modelo de IA da Anthropic.

## Licença

[MIT](../LICENSE)

# Portfólio de Luan Carvalho

Site pessoal publicado em https://carvalhoo3.github.io/. HTML, CSS e JavaScript sem etapa de build.

## Como adicionar ou mostrar um projeto

A lista de projetos vem do arquivo `projetos.json`. Cada projeto tem estes campos:

| Campo | O que é |
|---|---|
| `slug` | nome do repositório no GitHub |
| `titulo` | título do projeto |
| `frase` | uma ou duas frases sobre os dados e a pergunta |
| `destaques` | 2 ou 3 números, cada um com `numero` e `texto` (o primeiro ganha o grifo amarelo) |
| `tecnologias` | lista de ferramentas usadas |
| `github` | link do repositório |
| `painel` | link do painel; se ficar vazio, o botão não aparece |
| `categoria` | `Para empresas`, `Para uso pessoal` ou `Análise` |
| `em_breve` | `true` esconde o projeto do site |

Para publicar um projeto: preencha `titulo`, `frase`, `destaques` e `tecnologias` e troque `em_breve` para `false`. Projetos sem título também ficam escondidos. Os botões de filtro por categoria aparecem sozinhos quando houver projetos de mais de uma categoria.

## Rodar no computador

O navegador bloqueia a leitura do `projetos.json` quando o arquivo é aberto direto (file://). Sirva a pasta:

```
python -m http.server 8000
```

e abra http://localhost:8000.

## Arquivos

- `index.html`: a página
- `css/estilo.css`: cores, fontes e layout
- `js/cena.js`: gráfico de barras 3D do topo (three.js 0.180.0 pelo jsDelivr)
- `js/projetos.js`: monta a lista a partir do `projetos.json`
- `img/hero-reserva.png`: imagem mostrada quando o 3D não carrega
- `og.png`: imagem de prévia para LinkedIn e WhatsApp

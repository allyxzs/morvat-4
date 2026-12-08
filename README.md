<div align="center">
  <img src="assets/morvat-logo.png" alt="Ícone do Morvat 4: corvo com brilho violeta" width="150" />
  <h1>Morvat 4</h1>
  <p><strong>Uma autópsia local para código Python legado.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/release-4.0.0-c2a1ff?style=for-the-badge" alt="Versão 4.0.0" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-75cba0?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10 ou superior" />
    <img src="https://img.shields.io/badge/depend%C3%AAncias-zero-f078c5?style=for-the-badge" alt="Sem dependências externas" />
    <img src="https://img.shields.io/badge/licen%C3%A7a-MIT-9090a5?style=for-the-badge" alt="Licença MIT" />
  </p>
</div>

<p align="center">
  <img src="assets/morvat-preview.png" alt="Painel local do Morvat com editor Python, índice de entropia e relatório de achados de segurança" width="100%" />
</p>

## Código legado à luz

**Morvat 4** é um auditor estático para projetos Python. A versão reúne o diagnóstico em um painel local: cole uma amostra ou selecione um arquivo .py, inicie a autópsia e examine cada sinal com linha, categoria e gravidade.

<p align="center">
  <img src="assets/morvat-demo.gif" alt="Animação do painel Morvat 4 durante uma análise estática de código" width="900" />
</p>

## O que mudou nesta versão

- **Dashboard local:** editor de amostras, leitura de arquivos, relatório filtrável e cripta de auditorias.
- **Diagnóstico pela AST:** aponta sintaxe inválida, funções extensas, anotações ausentes, exceções amplas ou silenciosas, estado global e padrões mutáveis como argumentos padrão.
- **Sinais de segurança:** heurísticas para credenciais embutidas, eval(), exec(), os.system(), shell=True e desserialização potencialmente insegura.
- **Valores sensíveis ocultos:** o achado guarda um trecho mascarado, nunca a string identificada como credencial.
- **Memória SQLite:** conserva horário, alvo, pontuação e achados para consulta local.
- **CLI sem erro de sintaxe:** auditoria individual, histórico e guia rápido continuam disponíveis no terminal.
- **Sem bibliotecas de runtime externas:** servidor web, AST, armazenamento e interface usam recursos padrão do Python e do navegador.

## Experiência visual

O painel **Morvat 4** foi pensado como uma sala de perícia digital: carvão, violeta e magenta, hierarquia de risco e sinais organizados para revisão rápida. Na área de autópsia, o código permanece no editor; no relatório, cada achado pode ser filtrado por gravidade.

## Iniciar o painel

Requer Python 3.10 ou superior. Na pasta do projeto, execute:

<pre><code>python main.py web</code></pre>

Abra http://127.0.0.1:8765 no navegador. O servidor fica limitado à interface local por padrão.

Para escolher outra porta:

<pre><code>python main.py web --port 9000</code></pre>

## Usar pelo terminal

Analisar um arquivo Python:

<pre><code>python main.py audit examples/sample_legacy.py</code></pre>

Consultar as análises recentes:

<pre><code>python main.py history</code></pre>

Abrir o guia local de comandos:

<pre><code>python main.py chat</code></pre>

## Método e limites

A pontuação de entropia soma pesos heurísticos por gravidade e limita o resultado a 100. Ela serve para priorizar a revisão, não para classificar definitivamente a qualidade do projeto. As regras procuram padrões estáticos conhecidos e podem produzir falsos positivos ou deixar passar problemas.

O Morvat 4 analisa **arquivos Python de até 1 MB**. Não executa o código, não instala dependências analisadas, não consulta bases de CVEs e não tenta refatorar o projeto automaticamente. O painel não precisa de chave de API nem envia o fonte para um modelo externo.

## Privacidade e histórico

A análise acontece no processo local. O histórico SQLite é criado em **data/morvat_memory.db** por padrão e guarda metadados, achados e trechos sanitizados. Remova esse arquivo para apagar a memória de auditorias. Configurações opcionais podem ser definidas em .env:

<pre><code>MORVAT_HOST=127.0.0.1
MORVAT_PORT=8765
MORVAT_MEMORY_PATH=./data/morvat_memory.db</code></pre>

## Estrutura

<pre><code>morvat-4/
├── assets/                 # Marca, captura de tela e GIF do painel
├── examples/               # Amostra fictícia para a demonstração
├── morvat/
│   ├── tools/              # Regras AST e heurísticas de segurança
│   ├── web/                # Dashboard e interações do navegador
│   ├── agent.py            # Coordenação da autópsia e pontuação
│   ├── memory.py           # Histórico SQLite local
│   └── web.py              # Servidor HTTP local
├── main.py                 # Interface CLI
└── requirements.txt        # Sem dependências externas</code></pre>

## Licença

Distribuído sob a licença [MIT](LICENSE).

<div align="center"><sub>Para sistemas que merecem uma segunda vida. 🐦‍⬛</sub></div>
<div align="center">
  <img src="assets/morvat-logo.png" alt="Ícone do Morvat 4: corvo com brilho violeta" width="150" />
  <h1>Morvat 4</h1>
  <p><strong>Uma autópsia local para código Python legado.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/release-4.0.0-c2a1ff?style=for-the-badge" alt="Versão 4.0.0" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-75cba0?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10 ou superior" />
    <img src="https://img.shields.io/badge/depend%C3%AAncias-zero-f078c5?style=for-the-badge" alt="Sem dependências externas" />
    <img src="https://img.shields.io/badge/licen%C3%A7a-MIT-9090a5?style=for-the-badge" alt="Licença MIT" />
  </p>
</div>

<p align="center">
  <img src="assets/morvat-preview.png" alt="Painel local do Morvat com editor Python, índice de entropia e relatório de achados de segurança" width="100%" />
</p>

## Código legado à luz

**Morvat 4** é um auditor estático para projetos Python. A versão reúne o diagnóstico em um painel local: cole uma amostra ou selecione um arquivo .py, inicie a autópsia e examine cada sinal com linha, categoria e gravidade.

<p align="center">
  <img src="assets/morvat-demo.gif" alt="Animação do painel Morvat 4 durante uma análise estática de código" width="900" />
</p>

## O que mudou nesta versão

- **Dashboard local:** editor de amostras, leitura de arquivos, relatório filtrável e cripta de auditorias.
- **Diagnóstico pela AST:** aponta sintaxe inválida, funções extensas, anotações ausentes, exceções amplas ou silenciosas, estado global e padrões mutáveis como argumentos padrão.
- **Sinais de segurança:** heurísticas para credenciais embutidas, eval(), exec(), os.system(), shell=True e desserialização potencialmente insegura.
- **Valores sensíveis ocultos:** o achado guarda um trecho mascarado, nunca a string identificada como credencial.
- **Memória SQLite:** conserva horário, alvo, pontuação e achados para consulta local.
- **CLI sem erro de sintaxe:** auditoria individual, histórico e guia rápido continuam disponíveis no terminal.
- **Sem bibliotecas de runtime externas:** servidor web, AST, armazenamento e interface usam recursos padrão do Python e do navegador.

## Experiência visual

O painel **Morvat 4** foi pensado como uma sala de perícia digital: carvão, violeta e magenta, hierarquia de risco e sinais organizados para revisão rápida. Na área de autópsia, o código permanece no editor; no relatório, cada achado pode ser filtrado por gravidade.

## Iniciar o painel

Requer Python 3.10 ou superior. Na pasta do projeto, execute:

<pre><code>python main.py web</code></pre>

Abra http://127.0.0.1:8765 no navegador. O servidor fica limitado à interface local por padrão.

Para escolher outra porta:

<pre><code>python main.py web --port 9000</code></pre>

## Usar pelo terminal

Analisar um arquivo Python:

<pre><code>python main.py audit examples/sample_legacy.py</code></pre>

Consultar as análises recentes:

<pre><code>python main.py history</code></pre>

Abrir o guia local de comandos:

<pre><code>python main.py chat</code></pre>

## Método e limites

A pontuação de entropia soma pesos heurísticos por gravidade e limita o resultado a 100. Ela serve para priorizar a revisão, não para classificar definitivamente a qualidade do projeto. As regras procuram padrões estáticos conhecidos e podem produzir falsos positivos ou deixar passar problemas.

O Morvat 4 analisa **arquivos Python de até 1 MB**. Não executa o código, não instala dependências analisadas, não consulta bases de CVEs e não tenta refatorar o projeto automaticamente. O painel não precisa de chave de API nem envia o fonte para um modelo externo.

## Privacidade e histórico

A análise acontece no processo local. O histórico SQLite é criado em **data/morvat_memory.db** por padrão e guarda metadados, achados e trechos sanitizados. Remova esse arquivo para apagar a memória de auditorias. Configurações opcionais podem ser definidas em .env:

<pre><code>MORVAT_HOST=127.0.0.1
MORVAT_PORT=8765
MORVAT_MEMORY_PATH=./data/morvat_memory.db</code></pre>

## Estrutura

<pre><code>morvat-4/
├── assets/                 # Marca, captura de tela e GIF do painel
├── examples/               # Amostra fictícia para a demonstração
├── morvat/
│   ├── tools/              # Regras AST e heurísticas de segurança
│   ├── web/                # Dashboard e interações do navegador
│   ├── agent.py            # Coordenação da autópsia e pontuação
│   ├── memory.py           # Histórico SQLite local
│   └── web.py              # Servidor HTTP local
├── main.py                 # Interface CLI
└── requirements.txt        # Sem dependências externas</code></pre>

## Licença

Distribuído sob a licença [MIT](LICENSE).

<div align="center"><sub>Para sistemas que merecem uma segunda vida. 🐦‍⬛</sub></div>

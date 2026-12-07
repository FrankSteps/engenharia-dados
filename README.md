# Engenharia de dados

Projeto acadêmico de Engenharia de Dados desenvolvido em Python, com integração entre bancos de dados relacionais e não relacionais. A aplicação utiliza **PostgreSQL** e **MongoDB** para trabalhar com informações relacionadas à estrutura acadêmica de uma universidade.

## Sobre o projeto

O projeto reúne operações de manipulação e consulta de dados em dois paradigmas de bancos de dados:

- **PostgreSQL:** banco de dados relacional, utilizado para armazenar e consultar informações estruturadas.
- **MongoDB:** banco de dados orientado a documentos, utilizado para armazenar e manipular coleções de documentos BSON.

A aplicação possui módulos responsáveis pelas conexões com os bancos, pela lógica das operações e pela preparação de dados em uma camada de staging no PostgreSQL.

## Tecnologias utilizadas

| Tecnologia    | Finalidade                                    |
|---            |---                                            |
| Python        | Linguagem principal                           |
| PostgreSQL    | Banco de dados relacional                     |
| MongoDB       | Banco de dados NoSQL                          |
| psycopg2      | Conexão com PostgreSQL                        |
| PyMongo       | Conexão com MongoDB                           |
| python-dotenv | Gerenciamento de variáveis de ambiente        |
| JSON / JSONB  | Representação e armazenamento de documentos   |

## Estrutura do projeto

```text
engenharia-dados/
├── assets/
│   └── images/
├── data/
│   └── DW_UFS.zip
├── src/
│   ├── carga_stg_mongo.py
│   ├── conecta_dbs.py
│   ├── logic.py
│   └── main.py
├── .env
├── .env-example
├── .gitignore
├── LICENSE
└── README.md
```

### Organização dos módulos

- **`src/main.py`**: ponto de entrada da aplicação.
- **`src/conecta_dbs.py`**: implementa as classes responsáveis pelas conexões com PostgreSQL e MongoDB.
- **`src/logic.py`**: concentra a lógica de manipulação e consulta dos dados nos bancos.
- **`src/carga_stg_mongo.py`**: realiza a transferência dos documentos das coleções MongoDB para tabelas de staging no PostgreSQL.
- **`assets/images/`**: armazena os recursos visuais utilizados pela aplicação.
- **`data/`**: contém os arquivos de dados utilizados no projeto.

## Configuração do ambiente

### 1. Pré-requisitos

Antes de executar o projeto, é necessário possuir:

- Python 3.10 ou superior;
- acesso a uma instância PostgreSQL;
- acesso a uma instância MongoDB;
- credenciais válidas para os dois bancos de dados.

### 2. Clonar o repositório

```bash
git clone https://github.com/FrankSteps/engenharia-dados.git
cd engenharia-dados
```

### 3. Criar um ambiente virtual

```bash
python -m venv .venv
```

Ative o ambiente virtual:

**Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```powershell
.venv\Scripts\activate
```

### 4. Instalar as dependências

```bash
pip install psycopg2-binary pymongo python-dotenv
```

### 5. Configurar as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# PostgreSQL
HOST=seu_host
PORT=5432
DATABASE=seu_banco
DB_USER=seu_usuario
DB_PASSWORD=sua_senha

# MongoDB
MONGO_URI=mongodb+srv://usuario:senha@cluster.mongodb.net/
MONGO_DATABASE=Universidade
```

Substitua os valores de exemplo pelas credenciais correspondentes às instâncias utilizadas.

**Importante:** o arquivo `.env` contém informações sensíveis e não deve ser versionado no Git. Utilize o `.gitignore` para impedir seu envio ao repositório.

## Execução

Com as dependências instaladas e as variáveis de ambiente configuradas, execute a aplicação a partir da raiz do projeto:

```bash
python -m src.main
```

A execução a partir da raiz permite que os módulos sejam encontrados corretamente pelo Python.

## Carga de dados para staging

O módulo `carga_stg_mongo.py` é responsável por copiar documentos das coleções do MongoDB para tabelas PostgreSQL no schema `stg_mongo`.

As coleções contempladas pelo script são:

- `departamento`
- `semestre`
- `disciplina`
- `professor`
- `turma`
- `estudante`
- `curso`
- `plano`
- `alocacao`

Os documentos são serializados em JSON e armazenados em colunas do tipo `JSONB`, permitindo que os dados sejam consultados posteriormente no PostgreSQL.

O script também concede permissões de leitura ao usuário `hop_etl` sobre as tabelas criadas, permitindo seu consumo em processos de integração de dados.

**Atenção:** a rotina atual remove e recria as tabelas de staging antes de inserir os documentos. Portanto, sua execução substitui os dados anteriormente carregados nesse schema.

## Segurança

- Não compartilhe credenciais de acesso aos bancos de dados.
- Não envie o arquivo `.env` para o GitHub.
- Utilize variáveis de ambiente para armazenar informações sensíveis.
- Restrinja as permissões de acesso aos bancos conforme a necessidade de cada usuário.

## Licença

Este projeto está distribuído sob a licença definida no arquivo [LICENSE](LICENSE).

## Autores

| [<img src="https://avatars.githubusercontent.com/u/177877856?v=4" width="115"><br><sub>@franksteps</sub>](https://github.com/franksteps) | [<img src="https://avatars.githubusercontent.com/u/242309158?v=4" width="115"><br><sub>@TheDevPedro</sub>](https://github.com/thedevpedro) | [<img src="https://avatars.githubusercontent.com/u/228128987?v=4" width="115"><br><sub>@lonlyz</sub>](https://github.com/lonlyz) |
| :---: | :---: | :---: |
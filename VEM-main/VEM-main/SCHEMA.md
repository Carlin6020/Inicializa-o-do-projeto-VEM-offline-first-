# 📊 SCHEMA.md: Constituição dos Dados e Contratos de API (FileKeep)

## 📑 1. Identificação do Modelo

**Projeto:** FileKeep - Sistema de Organização e Catalogação de Arquivos Offline-First  
**Arquiteta de Dados:** Ana (Backend)  
**Revisora:** Maria (Conformidade/LGPD)  
**Versão:** 1.0  

---

## 🏛️ 2. Entidades e Atributos (The Law)

*Esta tabela define os campos que serão persistidos no banco de dados SQLite local. Nenhuma implementação de persistência ou formulário pode divergir desta constituição.*

### 📂 Tabela: `arquivos`

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Primary Key | Identificador único autoincremento. |
| `nome_original` | String | Not Null | Nome original do arquivo capturado automaticamente. |
| `nome_customizado` | String | Not Null | Apelido ou nome customizado (usa o original se vazio). |
| `tamanho_kb` | Integer | Not Null | Tamanho do arquivo em Kilobytes (KB) arredondado. |
| `extensao` | String | Not Null | Extensão original do arquivo (ex: `.pdf`, `.png`, `.xlsx`). |
| `categoria` | String | Not Null | Tag de segmentação (`Trabalho`, `Estudos`, `Finanças`, `Pessoal`). |
| `descricao` | String | Nullable | Breve resumo ou descrição inserida pelo Lucas. |
| `caminho_salvo` | String | Not Null | Nome do arquivo físico persistido de forma segura na pasta local. |
| `data_indexacao` | DateTime | Default: NOW | Data e hora em que a indexação ocorreu. |

---

## 📜 3. Contratos de API (JSON is Law)

*Estes são os formatos exatos de entrada e saída esperados pela aplicação.*

### 📥 Entrada: Upload e Indexação (POST /api/arquivos)
Enviado via `multipart/form-data` para receber o arquivo físico junto com os metadados:

- `file`: Arquivo binário (obrigatório).
- `nome_customizado`: String (opcional, assume o nome do arquivo se vazio).
- `categoria`: String (`Trabalho`, `Estudos`, `Finanças` ou `Pessoal`, obrigatório).
- `descricao`: String (opcional).

### 📤 Saída: Detalhe do Arquivo / Confirmação de Indexação
Retorno de sucesso após upload ou ao listar itens:

```json
{
  "id": 1,
  "nome_original": "cronograma.xlsx",
  "nome_customizado": "Cronograma de Aulas",
  "tamanho_kb": 45,
  "extensao": ".xlsx",
  "categoria": "Estudos",
  "descricao": "Cronograma oficial do semestre",
  "data_indexacao": "2026-06-22T20:00:00Z"
}
```

### 📤 Saída: Listagem do Repositório (GET /api/arquivos)
Retorna uma lista de todos os metadados indexados:

```json
[
  {
    "id": 1,
    "nome_original": "cronograma.xlsx",
    "nome_customizado": "Cronograma de Aulas",
    "tamanho_kb": 45,
    "extensao": ".xlsx",
    "categoria": "Estudos",
    "descricao": "Cronograma oficial do semestre",
    "data_indexacao": "2026-06-22T20:00:00Z"
  }
]
```

### 📤 Saída: Remoção (DELETE /api/arquivos/<id>)
Confirmação de exclusão:

```json
{
  "status": "success",
  "message": "Registro e arquivo físico removidos com sucesso."
}
```

---

## 🛡️ 4. Regras de Integridade e Validação

1. **Validação de Categoria**: A categoria fornecida deve pertencer estritamente ao grupo: `Trabalho`, `Estudos`, `Finanças` ou `Pessoal`.
2. **Nome Customizado Padrão**: Se `nome_customizado` for enviado em branco, o backend deve preenchê-lo com o `nome_original` (sem a extensão, para visualização limpa).
3. **Limpeza de Arquivos**: Ao apagar um registro no SQLite via rota `DELETE`, o backend deve obrigatoriamente deletar o arquivo físico correspondente do diretório `uploads/` para evitar acúmulo de lixo.
4. **Offline-First & Local Path Security**: O caminho do arquivo salvo (`caminho_salvo`) deve ser isolado contra Path Traversal, usando apenas nomes seguros e gerados pelo sistema.

---

## 🛂 5. Protocolo de Governança para Agentes

- **Ana (Backend)**: Use SQLite e garanta que nenhuma coluna ou campo do banco difira deste arquivo. Lide com transações de arquivos físicos de forma atômica (salve o arquivo apenas se a gravação no banco for bem-sucedida).
- **José (Frontend)**: Respeite a nomenclatura dos metadados e envie os dados em conformidade com o formato `multipart/form-data`.
- **Maria (Auditora)**: Reprove código que use APIs ou serviços de terceiros, garantindo o princípio Local-First.

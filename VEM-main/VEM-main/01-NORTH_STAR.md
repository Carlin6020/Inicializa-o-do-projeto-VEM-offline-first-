# 01-NORTH_STAR.md: Intenção e Limites do Projeto

## 🎯 1. Intenção Central (The North Star)
Uma única frase que define o sucesso absoluto do projeto.
R: Organização, armazenamento e categorização autônoma e imediata de arquivos digitais locais com indexação inteligente para recuperação em segundos.

## 😫 2. O Problema Real (A Dor)
Qual é a dor do mundo real que estamos resolvendo?
R: Profissionais e estudantes acumulam centenas de arquivos (PDFs, imagens, planilhas) em pastas bagunçadas, perdendo tempo precioso tentando lembrar onde salvaram um documento importante ou dependendo de buscas lentas e ineficazes do sistema operacional.

## 👥 3. Público-Alvo (As Personas)
O sistema é desenhado para atender às necessidades específicas destes dois perfis:
- **Lucas (O Usuário Frequente):** Quer arrastar um arquivo para o sistema, categorizá-lo com tags em menos de 10 segundos e encontrá-lo instantaneamente depois por palavra-chave ou filtro.
- **Beatriz (A Gestora de Conteúdo):** Precisa visualizar a distribuição dos arquivos por tipo, tamanho ou data, mantendo o repositório local limpo, limítrofe e perfeitamente catalogado sem depender de nuvens complexas.

## 🔍 4. Checklist de Descoberta (5 Questões)
Critérios fundamentais que a IA deve respeitar ao propor soluções:
- **Fonte do Dado:** Upload direto de arquivos locais via navegador (drag and drop ou seletor).
- **Entrega:** Persistência local imediata dos metadados e armazenamento estruturado dos arquivos com visibilidade total em um dashboard unificado.
- **Regra de Ouro:** O sistema deve categorizar de forma fluida e não depender de estruturas rígidas de pastas aninhadas do sistema operacional.
- **Resiliência:** Deve funcionar 100% em ambiente local (localhost) sem qualquer dependência de conexões externas com a internet ou APIs de nuvem.
- **Interface:** Design Glassmorphism moderno, minimalista, premium e focado em alta usabilidade (desktop e mobile responsive).

## 🚫 5. Limites e Fora de Escopo
Para evitar o "scope creep" e manter a simplicidade Karpathy-style:
- **NÃO** faremos integração com serviços de nuvem (Google Drive, Dropbox, AWS S3) neste MVP.
- **NÃO** criaremos contas de usuário com senhas ou autenticação complexa multi-tenant.
- **NÃO** faremos compactação automática de arquivos (.zip/.rar) ou conversão de formatos.
- **NÃO** utilizaremos frameworks pesados (React/Vue/Angular); o HTML Vanilla, CSS customizado e JavaScript Puro resolvem tudo.

## ⚖️ 6. Mindset de Simplicidade (Karpathy Style)
Este projeto segue a Regra 80/20: 80% do valor operacional será entregue com 20% do código.
- **Foco:** Uma tela única (Single Page Application conceitual) contendo uma zona de Dropzone para upload, um formulário ultrarápido de metadados (Nome, Categoria/Tag, Descrição Breve) e uma tabela de busca instantânea filtrável por digitação.

### 🛂 Instrução para a IA
"Antes de iniciar o desenvolvimento ou expansão de requisitos, leia este arquivo. Qualquer funcionalidade sugerida que fira os limites do Item 5 ou o Mindset do Item 6 deve ser descartada imediatamente".
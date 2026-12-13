# Instruções para produção do banco de questões

Você vai criar questões de múltipla escolha para UMA disciplina do projeto CESEC Estudos.

## Arquivos

- Leia a especificação da sua disciplina em `data/bank/_specs/<subject_slug>.json`.
- Grave o resultado em `data/bank/<subject_slug>.json`.
- Não altere nenhum outro arquivo do projeto.

## Formato do arquivo

O arquivo deve conter **somente** um array JSON válido, em UTF-8, no formato:

```json
[
  {
    "subject_slug": "slug-da-disciplina",
    "topic_slug": "slug-do-topico",
    "prompt": "Enunciado completo da questão?",
    "options": ["Alternativa A", "Alternativa B", "Alternativa C", "Alternativa D"],
    "answer": 0,
    "explanation": "Comentário curto explicando por que a alternativa correta está certa.",
    "source": "Banco SESEC 2026"
  }
]
```

- `answer` é o índice da alternativa correta: 0 = A, 1 = B, 2 = C, 3 = D.
- Cada questão deve ter exatamente 4 alternativas preenchidas.
- Use os `topic_slug` exatamente como aparecem na especificação.
- Cubra **todos** os tópicos da especificação, com pelo menos 1 questão por tópico.
- Gere **52 questões** por disciplina (mínimo aceito: 50).

## Qualidade obrigatória

1. Português do Brasil, acentuação correta, UTF-8 limpo. Nunca use `?` no lugar de acento nem caracteres corrompidos.
2. Cada questão deve cobrar um fato, conceito ou habilidade diferente. Não repita a mesma pergunta mudando uma palavra.
3. Enunciados autossuficientes, sem depender de imagem, tabela externa ou link.
4. Alternativas erradas plausíveis e claramente incorretas para quem domina o conteúdo. Não use "todas as anteriores" ou "nenhuma das anteriores".
5. Explique o gabarito em 1 ou 2 frases.
6. Distribua as respostas corretas entre A, B, C e D de forma equilibrada.
7. Para cálculos, confira o resultado antes de escrever as alternativas.
8. Não invente fatos, datas ou fórmulas. Em caso de dúvida, escolha um conteúdo seguro e central do tópico.
9. Nível adequado ao Ensino Fundamental ou Médio indicado na especificação.
10. Evite questões polêmicas, opinativas ou que dependam de atualidades mutáveis.

## Validação obrigatória

Depois de gravar o arquivo, execute no diretório `cesec-estudos`:

```powershell
.\.venv\Scripts\python.exe scripts\validate_questions.py data\bank\<subject_slug>.json
```

Corrija todos os erros. Se aparecerem avisos de questões parecidas, reescreva ou substitua uma das questões para que cada uma tenha enunciado e foco distintos. Repita até o validador mostrar `OK` e nenhum aviso de duplicidade.

## Resposta final

Responda apenas com: disciplina, quantidade de questões, quantidade de tópicos cobertos e resultado da validação.

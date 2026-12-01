# Карта знаний

Предметная область -- автоматическое упрощение текста. База знаний содержит научные публикации, методы, датасеты и утверждения о них.

```mermaid
flowchart LR
    Statement -->|sourcePublication| Publication
    Statement -->|dependsOn| Statement
    Publication -->|describes| Method
    Method -->|usesDataset| Dataset
    Finding -.->|subClassOf| Statement
```

Язык, тип упрощения, подход, алгоритм и параметры контроля генераций описываются свойствами.

`dependsOn` транзитивная связь контекстной зависимости утверждений.
# Онтология

## Классы

- `Entity` -- корневой класс.
  - `Publication` -- публикация.
  - `Method` -- метод упрощения.
  - `Dataset` -- данные.
  - `Statement` -- научное утверждение.
    - `Finding` -- результат исследования.

Классы `Publication`, `Method`, `Dataset` и `Statement` попарно непересекающиеся.

## Свойства

| Объектное свойство | Домен --> диапазон | Значение |
|---|---|---|
| `sourcePublication` | Statement --> Publication | Источник утверждения |
| `dependsOn` | Statement --> Statement | Контекстная зависимость (транзитивная) |
| `describes` | Publication --> Method | Метод, описанный в публикации |
| `usesDataset` | Method --> Dataset | Данные для обучения или оценки |

| Свойства данных | Домен | Тип |
|---|---|---|
| `language` | Entity (заполняется у Method и Dataset) | string, код языка |
| `mode`, `approach`, `algorithm`, `control` | Method | string |
| `statementText`, `sourceLocator` | Statement | string |
| `year` | Publication | integer |
| `url` | Publication | anyURI |

`mode`: General или Controlled (общее или контролируемое упрощение, например, по уровням CEFR).

`approach`: общий подход к упрощению текста; 

`algorithm`: конкретный алгоритм; 

`control`: управляемая характеристика (например, длина/лексическая сложность/уровень и пр.).

## Высказывания и ограничения

- каждое научное утверждение должно иметь хотя бы одну публикацию в качестве источника `Statement SubClassOf sourcePublication some Publication`.
- каждый научный результат должен зависеть хотя бы от одного научного утверждения `Finding SubClassOf dependsOn some Statement`.
- `dependsOn` зависимость транзитивна.

Примеры экземпляров: `P08` (Li et al.), `m_li_ppo` (метод PPO), `d_cefr_sp` (датасет CEFR_SP), `F020` (утверждение), `F024` (результат).

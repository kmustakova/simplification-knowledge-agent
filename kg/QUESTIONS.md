# Компетентностные вопросы

| № | Вопрос | Ожидаемый ответ | Источник | Средство |
|---|---|---|---|---|
| 1 | Какие методы в базе относятся к русскому языку? | Dmitrieva: control tokens; Mustakova и Sorokin: DPO. | P05, P09; F013-F015, F025 | language |
| 2 | Какие методы относятся к общему упрощению? | MUSST, DRESS. | P01, P06; F001, F016 | mode |
| 3 | Какие методы поддерживают контролируемое упрощение? | ACCESS, MUSS, Dmitrieva, Yanamoto, Li, Mustakova и Sorokin. | P02, P03, P05, P07-P09; F004, F007-F009, F013-F014, F018, F020, F025 | mode |
| 4 | Как можно обучать упрощение без размеченных параллельных упрощений? | MUSS использует автоматически извлечённые пары парафразов; Li et al. используют RL без обязательного параллельного корпуса. | P03, P08; F007–F008, F020 | Поиск по тексту |
| 5 | От каких утверждений транзитивно зависит описание выбора пар предпочтений DPO (F026)? | F025, F028, F029, F030. | P09; F025-F026, F028-F030 | dependsOn+ |
| 6 | Какие методы относятся к RL? | DRESS, Yanamoto, Li (PPO), Mustakova и Sorokin (DPO). | P06-P09; F016-F020, F025 | approach |
| 7 | Какие методы используют PPO и DPO? | PPO -- Li et al. (английский); DPO -- Mustakova и Sorokin (русский). | P08-P09; F020, F025 | algorithm, language |
| 8 | Какие методы поддерживают контроль уровня владения языком по шкале CEFR? | Dmitrieva, Li, Mustakova и Sorokin. | P05, P08-P09; F014, F020-F021, F025 | control |
| 9 | Какие датасеты и ресурсы использует метод Li et al.? | CEFR-SP, English Vocabulary Profile, TurkCorpus. | P08; F022-F023 | usesDataset |
| 10 | Какой корпус объединяет 27 ресурсов на 12 языках? | MultiSim. | P04; F010 | Поиск по тексту |

## Вопрос — класс — свойство

| Вопросы | Класс | Свойство |
|---|---|---|
| 1-3, 6-8 | Method | language, mode, approach, algorithm, control |
| 4, 10 | Statement | statementText |
| 5 | Statement | dependsOn |
| 9 | Method, Dataset | usesDataset |
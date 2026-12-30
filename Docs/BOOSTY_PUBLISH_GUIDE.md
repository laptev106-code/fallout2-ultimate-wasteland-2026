# Публикация постов на Boosty (рабочая инструкция)

Инструмент: [boosty_publish.py](../tools/boosty_publish.py)  
Профиль браузера: `laptev106` (instance `a8eb6921`, `bsk`).

## 1. Подготовка перед запуском
1. Проверить, что демон `bsk` запущен. В среде с ограничениями Job Object запускать его фоновой задачей:
   `bsk daemon start --foreground`
   Для клиентских команд использовать `BSK_AUTO_START=0`.
2. Подготовить файл текста в UTF-8 без длинных (`—`) и средних (`–`) тире и без ИИ-связок (скрипт сам проверяет текст по чёрному списку перед открытием редактора).
3. Если нужна картинка, сохранить JPEG/PNG (оптимально 16:9).

## 2. Команда публикации
Черновик (заполнить и остановиться перед публикацией):
```powershell
$env:BSK_AUTO_START = "0"
py "E:\FALLOUT Ult pjt\tools\boosty_publish.py" `
  --title "Заголовок поста" `
  --body-file "path\to\post.txt" `
  --image "path\to\poster.jpg" `
  --tags "fallout 2,моды,патчи"
```

Сразу опубликовать (открытый бесплатный пост, комментарии включены, проверка анонимным API, оставить окно открытым):
```powershell
$env:BSK_AUTO_START = "0"
py "E:\FALLOUT Ult pjt\tools\boosty_publish.py" `
  --title "Заголовок поста" `
  --body-file "path\to\post.txt" `
  --image "path\to\poster.jpg" `
  --tags "fallout 2,моды,патчи" `
  --ai-content `
  --publish `
  --verify-public `
  --keep-open
```

## 3. Критические грабли, которые закрывает скрипт
- **Доступ по умолчанию на Boosty платный (`onlyPrice`, `100 ₽`)!** На странице две дублирующиеся группы radio (мобильная и десктопная). Скрипт переключает **обе** на `Открыт для всех` (`value="open"`) и делает `SAFETY STOP`, если хотя бы одна осталась платной.
- **Локальный черновик Editor.js:** Boosty сам восстанавливает несохранённый черновик при открытии `/new-post`. Скрипт перед вставкой очищает его через внутренний `editor.blocks.clear()` (а при удалении отдельного блока нужно вызывать `editor.blocks.delete(i)`, а не DOM `.remove()`).
- **Диалог `beforeunload`:** Boosty вешает `beforeunload` на `/new-post`; скрипт сам принимает его через `bsk dialog accept` и `bsk operation await`.
- **Кнопка `ФОТО` vs обложка тизера:** на странице есть статический `<input type="file">` от обложки платного тизера (`TeaserPhotoButton`). Картинку в тело поста нужно загружать именно через видимую кнопку `ФОТО`.
- **`bsk` 0.6.0:** каждое действие в общей вкладке требует свежей пары `--context` и `--observation` из `bsk cooperate sync`. Скрипт получает их сам перед каждым шагом.
- **Комментарии:** скрипт проверяет, что свитч `Выключить комментарии` снят.
- **Проверка публикации:** с `--verify-public` выполняется анонимный GET к `https://api.boosty.to/v1/blog/<blog>/post/<id>` (`hasAccess=true`, `price=0`, `isCommentsDenied=false`).

NORTHFOX — сборка автономного установщика для Windows 10/11

ВАЖНО: этот архив — проект сборки, а не готовый NORTHFOX_Setup.exe.
Готовый EXE собирается на Windows-сервере GitHub Actions, поэтому на компьютере,
где будет устанавливаться браузер, Python не нужен.

Как получить установщик:
1. Создай аккаунт на github.com и войди.
2. Нажми New repository, назови его NORTHFOX и создай Public repository.
3. Распакуй этот архив. Загрузи ВСЕ файлы и папку .github в репозиторий
   (удобнее: Add file -> Upload files; папку .github тоже нужно загрузить).
4. Открой вкладку Actions в репозитории. Если GitHub попросит разрешить Actions,
   подтверди.
5. Открой workflow “Build NORTHFOX installer” и нажми Run workflow.
6. Дождись зелёной галочки. Внизу страницы запуска найди Artifacts и скачай
   NORTHFOX-Setup. Внутри будет NORTHFOX_Setup.exe.
7. Перенеси этот EXE на нужный компьютер и запусти. Python там не требуется.

После установки появятся ярлыки в меню Пуск и на рабочем столе.
Для сборки GitHub использует Windows runner. Сам браузер использует Qt WebEngine.

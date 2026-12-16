@echo off
rem Starts the Studio: Claude Code in this folder, listening to the Telegram review chat.
rem It starts the shift by itself (Prompt 8 in PROMPTS.md): catch-up, 15-minute checks until 12 AM, 9 PM summary.
rem Only this launcher switches the Telegram bot on (.claude\studio-settings.json), so other Claude windows can stay open.
rem Keep this window open while the Studio works (1 PM to 12 AM). Close it to stop the Studio.
cd /d "%~dp0"
claude --settings ".claude\studio-settings.json" "Start the Studio shift: follow Prompt 8 in PROMPTS.md." --channels plugin:telegram@claude-plugins-official
pause

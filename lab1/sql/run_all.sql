-- =============================================================
-- run_all.sql — последовательно запускает все скрипты.
-- Выполнять в SQLCMD-режиме SSMS (Query → SQLCMD Mode).
-- =============================================================
:setvar SqlScriptsDir ""

:r $(SqlScriptsDir)01_create_database.sql
:r $(SqlScriptsDir)02_tables.sql
:r $(SqlScriptsDir)03_views.sql
:r $(SqlScriptsDir)04_functions.sql
:r $(SqlScriptsDir)05_procedures.sql
:r $(SqlScriptsDir)06_triggers.sql
:r $(SqlScriptsDir)07_seed.sql
GO
PRINT N'HotelDB готова к работе.';
GO

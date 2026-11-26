/* =====================================================================
   HUB COMERCIAL - Script 05: usuários do banco, backup e restore
   Execute depois do 04_procedures_triggers.sql.

   PARTE A  logins e permissões (o sistema Java entra como hub_app)
   PARTE B  backup completo com verificação
   PARTE C  restore (fica comentado: execute só quando quiser demonstrar)

   O login por usuário e senha exige o modo misto de autenticação:
   SSMS > botão direito no servidor > Propriedades > Segurança >
   "Modo de Autenticação do SQL Server e do Windows", depois reinicie o
   serviço do SQL Server.
   ===================================================================== */

/* ---------------- PARTE A: segurança ---------------- */
USE master;
GO
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'hub_app')
    CREATE LOGIN hub_app WITH PASSWORD = N'Hub@Fatec2026', CHECK_POLICY = OFF,
                              DEFAULT_DATABASE = HubComercial;
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'hub_leitura')
    CREATE LOGIN hub_leitura WITH PASSWORD = N'Leitura@Fatec2026', CHECK_POLICY = OFF,
                                  DEFAULT_DATABASE = HubComercial;
GO

USE HubComercial;
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'hub_app')
    CREATE USER hub_app FOR LOGIN hub_app;
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'hub_leitura')
    CREATE USER hub_leitura FOR LOGIN hub_leitura;
GO

-- hub_app: o sistema. Lê, grava e executa procedures e funções; não altera a estrutura.
ALTER ROLE db_datareader ADD MEMBER hub_app;
ALTER ROLE db_datawriter ADD MEMBER hub_app;
GRANT EXECUTE ON SCHEMA::dbo TO hub_app;
DENY ALTER ON SCHEMA::dbo TO hub_app;

-- hub_leitura: só consulta (relatórios, planilha de Estatística). Não vê as senhas.
ALTER ROLE db_datareader ADD MEMBER hub_leitura;
DENY SELECT ON dbo.usuario (senha_hash, lembrete_senha) TO hub_leitura;
GO

/* ---------------- PARTE B: backup ---------------- */
DECLARE @pasta NVARCHAR(400) = CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS NVARCHAR(400));
IF @pasta IS NULL SET @pasta = N'C:\Backup';          -- versões antigas: crie a pasta antes
DECLARE @arquivo NVARCHAR(500) = @pasta + IIF(RIGHT(@pasta, 1) = N'\', N'', N'\') + N'HubComercial.bak';

BACKUP DATABASE HubComercial
    TO DISK = @arquivo
  WITH INIT, FORMAT, CHECKSUM,
       NAME = N'HubComercial - backup completo',
       DESCRIPTION = N'Backup completo do projeto de extensão';

RESTORE VERIFYONLY FROM DISK = @arquivo WITH CHECKSUM;   -- confere se o arquivo está íntegro

SELECT @arquivo AS arquivo_gerado;

-- histórico dos backups feitos
SELECT TOP (5) bs.database_name, bs.backup_start_date, bs.backup_finish_date,
       CAST(bs.backup_size / 1024.0 / 1024.0 AS DECIMAL(10,2)) AS tamanho_mb,
       bmf.physical_device_name
  FROM msdb.dbo.backupset bs
  JOIN msdb.dbo.backupmediafamily bmf ON bmf.media_set_id = bs.media_set_id
 WHERE bs.database_name = N'HubComercial'
 ORDER BY bs.backup_finish_date DESC;
GO

/* ---------------- PARTE C: restore (demonstração) ----------------
   Roteiro para o vídeo:
     1. anote um número:   SELECT COUNT(*) FROM HubComercial.dbo.cliente;
     2. estrague algo:     DELETE FROM HubComercial.dbo.acao_contato;
     3. feche o sistema Java e execute o bloco abaixo (tire os comentários);
     4. confira que os contatos voltaram.
   Ajuste o caminho para o que apareceu em "arquivo_gerado".

USE master;
GO
ALTER DATABASE HubComercial SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
RESTORE DATABASE HubComercial
   FROM DISK = N'C:\Program Files\Microsoft SQL Server\MSSQL16.SQLEXPRESS\MSSQL\Backup\HubComercial.bak'
   WITH REPLACE, RECOVERY, CHECKSUM;
ALTER DATABASE HubComercial SET MULTI_USER;
GO
-- o usuário do banco volta "órfão" se o restore for em outro servidor:
USE HubComercial;
ALTER USER hub_app WITH LOGIN = hub_app;
ALTER USER hub_leitura WITH LOGIN = hub_leitura;
GO
------------------------------------------------------------------- */

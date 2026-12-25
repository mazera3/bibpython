from services.backup_service import BackupService

backup = BackupService()

arquivo = backup.criar_backup("backup_teste.db")

print("Backup realizado com sucesso!")
print(f"Arquivo: {arquivo.resolve()}")

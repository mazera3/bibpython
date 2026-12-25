from services.backup_service import BackupService

backup = BackupService()

try:
    seguranca = backup.restaurar_backup("backup_teste.db")

    print("Restauração realizada com sucesso!")
    print(f"Backup de segurança: {seguranca}")

except Exception as erro:
    print(f"Erro na restauração: {erro}")

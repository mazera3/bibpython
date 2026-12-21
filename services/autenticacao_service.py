import hashlib
import hmac
import secrets
import re

from repositories.configuracao_repository import ConfiguracaoRepository


class AutenticacaoService:

    ITERACOES = 600_000

    def __init__(self):
        self.configuracoes = ConfiguracaoRepository()

    # VERIFICAR SE JÁ EXISTE PIN CADASTRADO
    def pin_configurado(self):

        salt = self.configuracoes.obter("pin_salt")
        hash_pin = self.configuracoes.obter("pin_hash")

        if bool(salt) != bool(hash_pin):
            raise RuntimeError("As configurações do PIN estão incompletas.")

        return bool(salt and hash_pin)

    # VALIDAR FORMATO DO PIN
    def validar_formato(self, pin):

        if not isinstance(pin, str) or not re.fullmatch(r"\d{6}", pin):
            raise ValueError("O PIN deve conter exatamente 6 números.")

    # GERAR HASH DO PIN
    def gerar_hash(self, pin, salt):

        return hashlib.pbkdf2_hmac(
            "sha256",
            pin.encode("utf-8"),
            salt,
            self.ITERACOES,
        )

    # CADASTRAR PIN
    def cadastrar_pin(self, pin, confirmacao):

        self.validar_formato(pin)

        if pin != confirmacao:
            raise ValueError("Os PINs informados não coincidem.")

        if self.pin_configurado():
            raise ValueError("Já existe um PIN cadastrado.")

        salt = secrets.token_bytes(16)

        hash_pin = self.gerar_hash(pin, salt)

        self.configuracoes.atualizar_varias(
            {
                "pin_salt": salt.hex(),
                "pin_hash": hash_pin.hex(),
            }
        )

    # VERIFICAR PIN
    def verificar_pin(self, pin):

        self.validar_formato(pin)

        if not self.pin_configurado():
            return False

        salt_hex = self.configuracoes.obter("pin_salt")
        hash_armazenado = self.configuracoes.obter("pin_hash")

        salt = bytes.fromhex(salt_hex)

        hash_calculado = self.gerar_hash(pin, salt)

        return hmac.compare_digest(
            hash_calculado.hex(),
            hash_armazenado,
        )

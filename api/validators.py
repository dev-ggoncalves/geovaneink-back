import re

from django.core.exceptions import ValidationError


class StrongPasswordValidator:
    SPECIAL_CHARS = r"!@#$%^&*()-_=+\[\]{}|;:,.<>?"

    def validate(self, password, user=None):
        errors = []
        if len(password) < 8:
            errors.append("A senha deve ter no mínimo 8 caracteres.")
        if not re.search(r"[A-Z]", password):
            errors.append("A senha deve conter ao menos uma letra maiúscula.")
        if not re.search(r"[a-z]", password):
            errors.append("A senha deve conter ao menos uma letra minúscula.")
        if not re.search(r"\d", password):
            errors.append("A senha deve conter ao menos um número.")
        if not re.search(rf"[{self.SPECIAL_CHARS}]", password):
            errors.append("A senha deve conter letra, número e ao menos 1 caractere especial.")
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return (
            "A senha deve ter no mínimo 8 caracteres, incluindo letra maiúscula, "
            "letra minúscula, número e um caractere especial (!@#$%^&*()-_=+[]{}|;:,.<>?)."
        )

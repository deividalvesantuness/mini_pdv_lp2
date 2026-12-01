from django.apps import AppConfig


class WebConfig(AppConfig):
    name = "web"

    def ready(self) -> None:
        from aplicacao import criar_dados_iniciais

        criar_dados_iniciais()

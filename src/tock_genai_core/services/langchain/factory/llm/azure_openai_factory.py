from langchain.base_language import BaseLanguageModel
from langchain_openai.chat_models import AzureChatOpenAI

from tock_genai_core.models.llm import AzureOpenAILLMSetting
from tock_genai_core.services.langchain.factory.factories import LLMFactory
from tock_genai_core.services.security.security_service import fetch_secret_key_value


class AzureOpenAILLMFactory(LLMFactory):
    """
    Factory class for creating OpenAI language models.
    This class is responsible for instantiating an `AzureChatOpenAI` object using the settings defined in the
    `OpenAILLMSetting` class.

    Attributes
    ----------
    settings : OpenAILLMSetting
        The settings used to configure the `AzureChatOpenAI` model.
    """

    settings: AzureOpenAILLMSetting

    def get_model(self) -> BaseLanguageModel:
        """
        Returns an AzureChatOpenAI model instance configured with the provided settings.
        """
        kwargs = {
            "model": self.settings.model,
            "deployment_name": self.settings.deployment,
            "azure_endpoint": self.settings.api_base,
            "api_key": fetch_secret_key_value(self.settings.api_key),
            "api_version": self.settings.api_version,
        }
        if self.settings.reasoning_effort:
            # Reasoning models (o-series, gpt-5, gpt-6 Sol/Luna/Astra, ...) reject a non-default
            # temperature. langchain_openai only special-cases this itself for models literally named
            # "o1*" or "gpt-5*", so relying on that would silently break for o3, o4-mini, gpt-6 and any
            # other reasoning model name: omit temperature ourselves instead whenever reasoning_effort
            # is requested.
            kwargs["reasoning_effort"] = self.settings.reasoning_effort
        else:
            kwargs["temperature"] = self.settings.temperature
        return AzureChatOpenAI(**kwargs)

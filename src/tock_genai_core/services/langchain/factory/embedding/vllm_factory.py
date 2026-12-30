from langchain_openai import OpenAIEmbeddings
from langchain.embeddings.base import Embeddings

from tock_genai_core.services.langchain.factory.factories import EMFactory
from tock_genai_core.models.embedding.vllm.vllm_em_setting import VLLMEMSetting
from tock_genai_core.services.security.security_service import fetch_secret_key_value


class VLLMEMFactory(EMFactory):
    settings: VLLMEMSetting

    def get_model(self) -> Embeddings:
        return OpenAIEmbeddings(
            model=self.settings.model,
            openai_api_base=self.settings.api_base,
            openai_api_key=fetch_secret_key_value(self.settings.api_key) if self.settings.api_key else "EMPTY",
            # Sends the text itself: the token ids of OpenAI mean something else to the model.
            check_embedding_ctx_length=False,
        )

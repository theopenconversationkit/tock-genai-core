import json

import pytest

from tock_genai_core.models.embedding import EMProvider
from tock_genai_core.services.langchain.factory import get_em_factory
from tock_genai_core.services.langchain.factory.embedding import BloomzFactory, AzureOpenAIEMFactory, VLLMEMFactory
from tock_genai_core.models.embedding import BloomZEMSetting, AzureOpenAIEMSetting, VLLMEMSetting
from tock_genai_core.models.security.raw_secret_key import RawSecretKey


@pytest.mark.parametrize(
    "settings,  expected_output",
    [
        (BloomZEMSetting(provider=EMProvider.BloomZ, api_base="http://api.com"), BloomzFactory),
        (
            AzureOpenAIEMSetting(
                provider=EMProvider.AzureOpenAI, api_base="http://api.com", api_version="1.0.0", deployment="deployment"
            ),
            AzureOpenAIEMFactory,
        ),
        (VLLMEMSetting(provider=EMProvider.Vllm, api_base="http://api.com", model="model"), VLLMEMFactory),
    ],
)
def test_get_em_factory(settings, expected_output):
    """Test for get_em_factory function"""

    factory = get_em_factory(settings)

    assert expected_output == type(factory)


@pytest.mark.parametrize("api_key, sent_key", [(None, "EMPTY"), (RawSecretKey(value="test-key"), "test-key")])
def test_vllm_factory_get_model_calls_the_embeddings_route_of_the_server(httpx_mock, api_key, sent_key):
    """A vLLM server has the OpenAI routes, not the Azure ones, and its model reads the text itself, not the
    token ids of OpenAI."""

    httpx_mock.add_response(
        json={
            "object": "list",
            "model": "bge-m3",
            "data": [{"object": "embedding", "index": 0, "embedding": [0.25, 0.5]}],
            "usage": {"prompt_tokens": 8, "total_tokens": 8},
        }
    )
    settings = VLLMEMSetting(model="bge-m3", api_base="http://vllm.example.com/v1", api_key=api_key)

    vectors = get_em_factory(settings).get_model().embed_documents(["Où se trouve la gare ?"])

    request = httpx_mock.get_request()
    assert str(request.url) == "http://vllm.example.com/v1/embeddings"
    assert request.headers["Authorization"] == f"Bearer {sent_key}"
    body = json.loads(request.content)
    assert body["model"] == "bge-m3"
    assert body["input"] == ["Où se trouve la gare ?"]
    assert vectors == [[0.25, 0.5]]

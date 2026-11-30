from unittest.mock import patch

import pytest

from tock_genai_core.services.langchain.factory import get_llm_factory
from tock_genai_core.models.llm import (
    LLMProvider,
    AzureOpenAILLMSetting,
    HuggingFaceTextGenInferenceLLMSetting,
    VllmSetting,
)
from tock_genai_core.models.security.raw_secret_key import RawSecretKey
from tock_genai_core.services.langchain.factory.llm import TGIFactory, VllmFactory, AzureOpenAILLMFactory


@pytest.mark.parametrize(
    "settings,  expected_output",
    [
        (
            HuggingFaceTextGenInferenceLLMSetting(
                provider=LLMProvider.TGI,
                model="model",
                temperature=0.5,
                repetition_penalty=1.0,
                max_new_tokens=256,
                api_base="http://api.com",
                streaming=False,
            ),
            TGIFactory,
        ),
        (
            AzureOpenAILLMSetting(
                provider=LLMProvider.AzureOpenAI,
                model="model",
                temperature=0.5,
                api_base="http://api.com",
                api_version="1.0.0",
                deployment="deployment",
            ),
            AzureOpenAILLMFactory,
        ),
        (
            VllmSetting(
                provider=LLMProvider.Vllm, model="model", temperature=0.5, api_base="http://api.com", max_new_tokens=256
            ),
            VllmFactory,
        ),
    ],
)
def test_get_llm_factory(settings, expected_output):
    """Test for get_llm_factory function"""

    factory = get_llm_factory(settings)

    assert expected_output == type(factory)


@patch("tock_genai_core.services.langchain.factory.llm.azure_openai_factory.AzureChatOpenAI")
def test_azure_openai_factory_get_model_passes_temperature_without_reasoning_effort(mocked_azure_chat_openai):
    """Without reasoning_effort, get_model() keeps passing temperature and no reasoning_effort kwarg."""

    settings = AzureOpenAILLMSetting(
        model="gpt-4o",
        temperature=0.5,
        api_base="http://api.com",
        api_version="1.0.0",
        deployment="deployment",
        api_key=RawSecretKey(value="test-key"),
    )

    AzureOpenAILLMFactory(settings=settings).get_model()

    _, kwargs = mocked_azure_chat_openai.call_args
    assert kwargs["temperature"] == 0.5
    assert "reasoning_effort" not in kwargs


@pytest.mark.parametrize("model, reasoning_effort", [("o3", "high"), ("gpt-6-luna", "xhigh"), ("gpt-6-sol", "max")])
@patch("tock_genai_core.services.langchain.factory.llm.azure_openai_factory.AzureChatOpenAI")
def test_azure_openai_factory_get_model_passes_reasoning_effort_and_omits_temperature(
    mocked_azure_chat_openai, model, reasoning_effort
):
    """With reasoning_effort set, get_model() passes it through and omits temperature entirely, since
    reasoning models (o-series, gpt-5, gpt-6 Sol/Luna/Astra) reject a non-default temperature."""

    settings = AzureOpenAILLMSetting(
        model=model,
        temperature=0.5,
        api_base="http://api.com",
        api_version="1.0.0",
        deployment="deployment",
        api_key=RawSecretKey(value="test-key"),
        reasoning_effort=reasoning_effort,
    )

    AzureOpenAILLMFactory(settings=settings).get_model()

    _, kwargs = mocked_azure_chat_openai.call_args
    assert kwargs["reasoning_effort"] == reasoning_effort
    assert "temperature" not in kwargs

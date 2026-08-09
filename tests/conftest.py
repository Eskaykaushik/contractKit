from contractKit.llm.base import LLMResponse


class FakeProvider:
    """Stand-in for any LLMProvider; each call returns the next scripted response."""

    name = "fake"
    default_model = "fake-model"
    default_max_tokens = 2048

    def __init__(self, contents=(), errors=()):
        self._contents = list(contents)
        self._errors = list(errors)
        self.calls = []

    def generate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        self.calls.append(
            {
                "messages": messages,
                "model": model,
                "temperature": temperature,
                "json_mode": json_mode,
            }
        )
        if self._errors:
            raise self._errors.pop(0)
        return LLMResponse(content=self._contents.pop(0), model=model or self.default_model)

    async def agenerate(self, messages, model=None, temperature=0.3, json_mode=False, max_tokens=None):
        self.calls.append(
            {
                "messages": messages,
                "model": model,
                "temperature": temperature,
                "json_mode": json_mode,
            }
        )
        if self._errors:
            raise self._errors.pop(0)
        return LLMResponse(content=self._contents.pop(0), model=model or self.default_model)


class _FakeMessage:
    def __init__(self, content):
        self.content = content


class _FakeChoice:
    def __init__(self, content):
        self.message = _FakeMessage(content)


class _FakeChatCompletion:
    def __init__(self, content):
        self.choices = [_FakeChoice(content)]


class _FakeCompletions:
    def __init__(self, content=None, error=None, async_=False):
        self._content = content
        self._error = error
        self._async_ = async_

    def create(self, **kwargs):
        if self._error:
            raise self._error
        return _FakeChatCompletion(self._content)

    async def acreate(self, **kwargs):
        if self._error:
            raise self._error
        return _FakeChatCompletion(self._content)


class _FakeAsyncCompletions(_FakeCompletions):
    async def create(self, **kwargs):
        if self._error:
            raise self._error
        return _FakeChatCompletion(self._content)


class _FakeChat:
    def __init__(self, content=None, error=None, async_=False):
        completions_cls = _FakeAsyncCompletions if async_ else _FakeCompletions
        self.completions = completions_cls(content=content, error=error, async_=async_)


class FakeOpenAICompatClient:
    """Matches the openai/groq client surface used by OpenAIProvider/GroqProvider.

    Use ``async_=True`` for the fake handed to ``_async_client()`` since the
    modern SDKs expose ``.create`` as a coroutine on async clients.
    """

    def __init__(self, content=None, error=None, async_=False):
        self.chat = _FakeChat(content=content, error=error, async_=async_)

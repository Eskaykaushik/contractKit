class _Message:
    def __init__(self, content):
        self.content = content


class _Choice:
    def __init__(self, content):
        self.message = _Message(content)


class _Response:
    def __init__(self, content):
        self.choices = [_Choice(content)]


class _FakeCompletions:
    def __init__(self, contents):
        self._contents = list(contents)
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        content = self._contents.pop(0)
        return _Response(content)


class FakeChat:
    def __init__(self, contents):
        self.completions = _FakeCompletions(contents)


class FakeClient:
    """Stands in for an openai client; each call returns the next scripted response."""

    def __init__(self, contents):
        self.chat = FakeChat(contents)

    @property
    def last_kwargs(self):
        return self.chat.completions.last_kwargs
